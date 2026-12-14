"""
Redaction: remove personal details from ticket text BEFORE any AI call.

Why: support tickets contain names, email addresses, phone numbers and bank
details. Under GDPR these shouldn't be sent to an external AI service when
they aren't needed, and they never are for classification.

How it works, in three layers (each catches what the previous one can't):
  1. Fixed patterns: email addresses, IBANs, phone numbers.
  2. Name cues: a sign-off ("Best regards, Anna Becker", "Viele Grüße, ...")
     or a title ("Frau Huber", "Mr Wagner") is followed by a name.
  3. Common first names: names that appear without any cue, from a list of
     common first names in German-speaking countries and English.

Each detail is replaced by a tag such as [EMAIL] or [NAME], so the text stays
readable for the AI ("call me on [PHONE]") without the personal detail.

Limitation (stated in the README): pattern rules miss unusual names and
formats. A production system would add a trained name recogniser such as
Microsoft Presidio or spaCy; this module shows the method and is measured
against a known record of inserted details.
"""
import re

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Layer 1: fixed patterns
# ---------------------------------------------------------------------------
EMAIL = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"
# Two letters, two check digits, then 11-30 more letters/digits (spaces every 4 allowed)
IBAN = r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){2,7}(?: ?[A-Z0-9]{1,4})?\b"
# International (+49 ...) or national (0171 ..., 089/...) numbers; never invoice
# numbers like 2024-1187, which don't start with + or 0
PHONE = (r"(?<![\w+])\+\d{1,3}[ /-]?(?:\(0\))?[ /-]?\d{1,4}(?:[ /-]?\d{2,}){1,4}"
         r"|\b0\d{2,4}[ /-]\d{3,}(?:[ -]\d{2,})*\b")

# ---------------------------------------------------------------------------
# Layers 2 and 3: names
# ---------------------------------------------------------------------------
CAP = r"[A-ZÄÖÜ][a-zäöüßéè]+(?:-[A-ZÄÖÜ][a-zäöüßéè]+)?"     # a capitalised word, e.g. Müller-Lüdenscheidt
NAME = rf"{CAP}(?: {CAP})?"                                # one or two of them
SIGN_OFFS = [
    "Best regards", "Kind regards", "Best wishes", "Many thanks", "Thank you", "Regards",
    "Thanks", "Cheers", "Best", "Mit freundlichen Grüßen", "Freundliche Grüße", "Viele Grüße",
    "Beste Grüße", "Liebe Grüße", "Schöne Grüße", "Grüße", "Gruß", "Danke", "LG", "VG", "MfG",
]
# A sign-off only counts at the END of a message ("Thanks. Could you..." is not a sign-off)
SIGN_OFF = (rf"\b(?:{'|'.join(re.escape(s) for s in SIGN_OFFS)})[,!.]?[ \t]*(?:\n[ \t]*)?(?P<name>{NAME})"
            r"(?=[ \t.!]*$)")
TITLE = rf"\b(?:Herr|Frau|Hr\.|Fr\.|Mr\.?|Mrs\.?|Ms\.?|Dr\.)[ ](?P<name>{NAME})"

# Common first names in Germany, Austria, Switzerland and English-speaking
# countries. Names that are also everyday words (Mark, Frank, May, Will, ...)
# are left out on purpose, to avoid redacting ordinary text. So are Max
# ("Max. 20 MB") and Beat (Swiss name, English word).
FIRST_NAMES = set("""
Alexander Alexandra Ali Alina Amelie Andrea Andreas Angelika Anja Anna Anne Antonia Armin
Barbara Bastian Benedikt Benjamin Bernd Birgit Brigitte Carina Carla Carolin Caroline
Christian Christina Christine Christoph Claudia Clara Cornelia Corinna Daniel Daniela David
Denise Dennis Dominik Doris Edith Elena Elias Elif Elisabeth Emily Emir Emma Erik Eva Fabian
Felix Finn Florian Franziska Gabriele Georg Gerhard Hannah Hans Heike Helga Helmut Ines Isabel
Jakob James Jan Jana Jennifer Jessica Johanna Johannes Jonas Julia Julian Jürgen Karin
Katharina Katrin Kerstin Kevin Laura Lea Lena Leon Leonie Lisa Lukas Luca Manuel Manuela
Marco Maria Marie Marina Markus Martin Martina Matthias Maximilian Mehmet Melanie Michael
Michaela Miriam Monika Moritz Nadine Natalie Niklas Nicole Nina Noah Oliver Patrick Paul
Peter Petra Philipp Ralf Reto Robert Sabine Sandra Sarah Sebastian Silvia Simon Simone Sophie
Stefan Stefanie Susanne Sven Tanja Thomas Tim Tobias Ulrike Ursula Ute Valentina Verena
Viktoria Werner Wolfgang Yusuf Zeynep
""".split())
# Not right after a number, so dates like "7 Jan" or "7. Jan" stay untouched
FIRST_NAME = rf"(?<!\d )(?<!\d\. )\b(?P<name>(?:{'|'.join(sorted(FIRST_NAMES))})(?: {CAP})?)\b"

# Words that look like names after a sign-off but aren't
NOT_NAMES = {"Spendstone", "Support", "Team", "Your", "Ihr", "Ihre", "Euer", "The", "Das", "Die",
             "Der", "Accounts", "Finance", "Buchhaltung", "Einkauf", "Purchasing", "In", "Im"}


def redact(text: str):
    """Return (redacted text, list of (kind, original) found)."""
    found = []

    def replace(kind):
        def _sub(m):
            found.append((kind, m.group(0).strip()))
            return f"[{kind}]"
        return _sub

    text = re.sub(EMAIL, replace("EMAIL"), text)
    text = re.sub(IBAN, replace("IBAN"), text)
    text = re.sub(PHONE, replace("PHONE"), text)

    def replace_name(m):
        name = m.group("name")
        first_word = name.split()[0]
        if first_word in NOT_NAMES:
            return m.group(0)
        found.append(("NAME", name))
        return m.group(0)[: m.start("name") - m.start(0)] + "[NAME]"

    text = re.sub(SIGN_OFF, replace_name, text)
    text = re.sub(TITLE, replace_name, text)
    text = re.sub(FIRST_NAME, replace_name, text)
    return text, found


def redact_messages(messages):
    """Redact the text column of a standard messages table. Returns a copy with
    the redacted text, plus how many details were removed from each message."""
    out = messages.copy()
    results = [redact(t) for t in out.text]
    out["text"] = [r[0] for r in results]
    out["n_redacted"] = [len(r[1]) for r in results]
    return out


def score(redacted_messages, original_messages, pii_truth):
    """Compare redaction with the record of inserted personal details.

    caught:  the inserted detail no longer appears in the redacted message
    extra:   messages where something was redacted although nothing was inserted
             (over-redaction; harmless for privacy, but it hides information)
    """
    red = redacted_messages.set_index(["ticket_id", "sequence"]).text
    rows = []
    for r in pii_truth.itertuples():
        text = red.get((r.ticket_id, r.message_sequence), "")
        rows.append({"ticket_id": r.ticket_id, "pii_type": r.pii_type, "value": r.value,
                     "caught": r.value not in text})
    caught = pd.DataFrame(rows)
    planted = set(zip(pii_truth.ticket_id, pii_truth.message_sequence))
    not_planted = np.array([(t, s) not in planted for t, s in
                            zip(redacted_messages.ticket_id, redacted_messages.sequence)])
    extra = redacted_messages[(redacted_messages.n_redacted > 0).to_numpy() & not_planted]
    examples = []
    orig = original_messages.set_index("message_id").text
    for m in extra.head(10).itertuples():
        examples.append({"message_id": m.message_id, "before": orig[m.message_id], "after": m.text})
    return caught, extra, examples
