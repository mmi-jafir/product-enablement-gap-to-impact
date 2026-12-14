=== article ===
---
content_id: C027
language: de
title: "Freigeben-Button fehlt bei einer blockierten Rechnung?"
module: Invoice Matching
status: draft
brief: EB-1 v1.1
---

# Freigeben-Button fehlt bei einer blockierten Rechnung?

Nur Benutzer mit der Berechtigung *Blockierte Rechnungen freigeben*, meist die Kreditorenbuchhaltung, können eine blockierte Rechnung freigeben. Wenn Sie den Button **Freigeben** nicht sehen, fehlt Ihnen meist diese Berechtigung. Sie können sie bekommen, aber prüfen Sie zuerst, ob Sie überhaupt eine Freigabe brauchen.

## Wenn Sie in der Kreditorenbuchhaltung arbeiten

1. Prüfen Sie den Sperrgrund. Die meisten Sperren lösen sich durch einen Wareneingang, eine Gutschrift oder eine Freigabe. Der Artikel „Warum eine Rechnung im Abgleich blockiert ist: Toleranzregeln erklärt“ zeigt, was bei jedem Grund zu tun ist.
2. Wenn die Rechnung wirklich freigegeben werden muss, bitten Sie Ihren Finanzadministrator um die Berechtigung *Blockierte Rechnungen freigeben*, oder bitten Sie eine Kollegin oder einen Kollegen mit dieser Berechtigung.

Wenn Sie eine Rechnung freigeben, geben Sie eine Begründung ein. Die Begründung wird für die Revision gespeichert.

## Wenn Sie Finanzadministrator sind

Die Rollen und den Zuständigkeitsbereich jedes Benutzers verwalten Sie unter **Einstellungen > Benutzer**: Öffnen Sie den Benutzer und dann **Rollen und Zuständigkeit**. Dort können Sie die Berechtigung *Blockierte Rechnungen freigeben* einzeln vergeben, ohne die Rolle Kreditorenbuchhaltung.

Prüfen Sie auch den Zuständigkeitsbereich: Jede Rolle gilt nur für ausgewählte juristische Einheiten und Kostenstellen, und fehlender Zugriff liegt meist an einem fehlenden Zuständigkeitsbereich.

## Gut zu wissen

- Ein fehlender Wareneingang braucht keine Freigabe. Die Rechnung wird automatisch neu geprüft, sobald der Wareneingang gebucht ist.
- Wenn die Toleranzen für Ihr Geschäft zu streng wirken, kann Ihr Finanzadministrator sie unter **Einstellungen > Abgleich > Toleranzen** überprüfen.

=== bot_answer ===
Nur Benutzer mit der Berechtigung *Blockierte Rechnungen freigeben*, meist die Kreditorenbuchhaltung, können eine blockierte Rechnung mit **Freigeben** freigeben. Fehlt der Button, bitten Sie Ihren Finanzadministrator um Zugriff, oder bitten Sie eine Kollegin oder einen Kollegen mit dieser Berechtigung. Prüfen Sie aber zuerst den Sperrgrund: Viele Sperren lösen sich stattdessen durch einen Wareneingang oder eine Gutschrift. Ein fehlender Wareneingang braucht keine Freigabe, denn die Rechnung wird automatisch neu geprüft, sobald der Wareneingang gebucht ist. Ausführliche Anleitung: „Freigeben-Button fehlt bei einer blockierten Rechnung?“.

=== agent_quiz ===
---
content_id: C028
language: de
title: "Quiz: Blockierte Rechnungen und wann eskaliert wird"
type: quiz
audience: support agents
module: Invoice Matching
status: draft
brief: EB-1 v1.1
---

# Quiz: Blockierte Rechnungen und wann eskaliert wird

## Frage 1

Eine Mitarbeiterin der Kreditorenbuchhaltung schreibt: „Diese Rechnung ist mit dem Grund *Wareneingang fehlt* blockiert. Niemand hat die Lieferung bisher bestätigt.“ Was raten Sie?

- A. An die Entwicklung eskalieren.
- B. Den Anforderer bitten, den Eingang zu bestätigen. Die Rechnung wird danach automatisch neu geprüft.
- C. Die Rechnung mit Begründung freigeben.
- D. Den Finanzadministrator bitten, die Toleranzen zu erhöhen.

## Frage 2

Der Rechnungspreis liegt über dem Bestellpreis plus der Toleranz des Kunden, der Sperrgrund ist *Preisabweichung*. Was raten Sie?

- A. An die Entwicklung eskalieren: Die Prüfung ist zu streng.
- B. Die Rechnung löschen und neu hochladen.
- C. Eine Gutschrift beim Lieferanten anfordern oder die Rechnung mit Begründung freigeben.
- D. Die Bestellnummer in der Rechnung ergänzen.

## Frage 3

Ein Mitarbeiter der Kreditorenbuchhaltung meldet, dass bei einer blockierten Rechnung der Button **Freigeben** fehlt. Was ist die wahrscheinlichste Ursache?

- A. Ein Fehler im Rechnungsabgleich.
- B. Dem Benutzer fehlt die Berechtigung *Blockierte Rechnungen freigeben*.
- C. Die Rechnung ist ein mögliches Duplikat.
- D. Die Toleranzen sind zu streng eingestellt.

## Frage 4

Welches dieser Tickets gehört an die Entwicklung?

- A. Die Preisabweichung liegt über der Toleranz des Kunden.
- B. Der Sperrgrund ist *Wareneingang fehlt*, und es wurde kein Wareneingang gebucht.
- C. Die Abweichung liegt innerhalb der Toleranzen des Kunden, aber die Rechnung ist trotzdem blockiert.
- D. Der Sperrgrund ist *Keine Bestellung gefunden*.

## Frage 5

Sie wollen ein Abgleich-Ticket eskalieren. Was müssen Sie vorher im Ticket festhalten?

- A. Den Sperrgrund, die Toleranzen des Kunden und die Rechnungs-ID.
- B. Nur die Rechnungs-ID.
- C. Name und Adresse des Lieferanten.
- D. Nichts: Die Entwicklung sieht ohnehin alles.

## Lösungen

1. B: Ein fehlender Wareneingang wird durch die Bestätigung des Eingangs gelöst; die Rechnung wird automatisch neu geprüft. Quelle: C003.
2. C: Eine Preisabweichung über der Toleranz bedeutet, dass die Prüfung wie vorgesehen funktioniert. Quelle: C003.
3. B: Nur Benutzer mit dieser Berechtigung können freigeben. Eskalieren Sie nur, wenn der Benutzer die Berechtigung hat und der Button trotzdem fehlt. Quellen: C003, Support-Richtlinie.
4. C: Eine Sperre innerhalb der Toleranz heißt, dass sich das Produkt nicht wie vorgesehen verhält. Quelle: Support-Richtlinie.
5. A: Die Support-Richtlinie verlangt diese drei Angaben vor jeder Eskalation. Quelle: Support-Richtlinie.

=== training ===
---
content_id: C029
language: de
title: "Abgleich: Wann eine Sperre kein Fehler ist"
type: training
audience: support agents
module: Invoice Matching
status: draft
brief: EB-1 v1.1
---

# Abgleich: Wann eine Sperre kein Fehler ist

## Was Sie lernen

Der Rechnungsabgleich blockiert eine Rechnung, wenn sie stärker von der Bestellung (und beim Drei-Wege-Abgleich vom Wareneingang) abweicht, als der Kunde erlaubt. Eine blockierte Rechnung ist kein Fehler: Sie zeigt, dass die Prüfung funktioniert. Nach diesem Training können Sie die vier Sperrgründe unterscheiden, für jeden den richtigen nächsten Schritt nennen und die seltenen Fälle erkennen, die an die Entwicklung gehören.

## Die vier Sperrgründe

| Angezeigter Grund | Bedeutung | Was Sie raten |
|---|---|---|
| Preisabweichung | Der Rechnungspreis liegt über dem Bestellpreis plus Toleranz | Eine Gutschrift vom Lieferanten oder eine Freigabe mit Begründung |
| Mengenabweichung | Es wurde mehr berechnet als bestellt oder geliefert | Lieferung prüfen; korrigierte Rechnung anfordern |
| Wareneingang fehlt | Die Lieferung wurde noch nicht bestätigt | Der Anforderer bestätigt den Eingang; die Rechnung wird automatisch neu geprüft |
| Keine Bestellung gefunden | Die Bestellnummer fehlt oder ist unbekannt | Die richtige Bestellnummer in der Rechnung ergänzen |

Die Standardtoleranzen sind bis zu 2 % pro Position beim Preis (höchstens 100 € pro Position), eine genaue Übereinstimmung bei der Menge und bis zu 5 € auf den Rechnungsbetrag bei der Rundung. Jeder Kunde kann sie unter **Einstellungen > Abgleich > Toleranzen** ändern, prüfen Sie also immer die Werte des Kunden.

## Wann Sie eskalieren

Eskalieren Sie nur in diesen drei Fällen an die Entwicklung:

1. Die Abweichung liegt innerhalb der Toleranzen des Kunden, aber die Rechnung ist trotzdem blockiert.
2. Der Grund ist *Wareneingang fehlt*, ein Wareneingang wurde gebucht, und die Rechnung ist nach der automatischen Prüfung immer noch blockiert.
3. Der Benutzer hat die Berechtigung *Blockierte Rechnungen freigeben*, aber **Freigeben** schlägt fehl oder fehlt.

Halten Sie vor der Eskalation den Sperrgrund, die Toleranzen des Kunden und die Rechnungs-ID fest.

## Beispiel

Eine Mitarbeiterin der Kreditorenbuchhaltung schreibt, dass eine Rechnung blockiert ist und der Button **Freigeben** fehlt. Fragen Sie zuerst nach dem Sperrgrund. Er lautet *Preisabweichung*, und die Abweichung liegt über der Toleranz des Kunden: Die Prüfung funktioniert also. Dann der fehlende Button: Der Mitarbeiterin fehlt die Berechtigung *Blockierte Rechnungen freigeben*. Sie raten, beim Lieferanten eine Gutschrift anzufordern oder den Finanzadministrator um die Berechtigung zu bitten. Eine Eskalation ist nicht nötig.

## Prüfen Sie sich selbst

Machen Sie das Quiz „Quiz: Blockierte Rechnungen und wann eskaliert wird“. Ziel: fünf von fünf richtig.
