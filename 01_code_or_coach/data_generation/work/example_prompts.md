# Example ticket cards (no API call made)

System prompt: about 2,092 tokens, sent once per ticket and cached.

---
# Ticket card T00062

**Language:** German
**When:** February 2025
**Who writes:** The finance admin who manages Spendstone's settings for their company. Fairly technical. Their company (packaging) is based in Germany.

## What really happened
The DATEV export writes the wrong tax key for reverse-charge invoices from EU suppliers.

## Make it tricky
The customer's description points the wrong way (for example, they call it a bug when it isn't, or blame the wrong part of the product). The real situation stays as described.

## How the conversation goes
In-app chat between the customer and the bot only. No support agent is involved.
The problem is handled well: whoever answers gives a correct, complete answer without unnecessary steps. If the bot hands over, it's because the case needs a person (for example, checking the customer's settings), not because it lacks knowledge.
The bot can't fix the underlying product problem. It offers the best workaround its article allows, and the customer accepts it for now.

## What the bot knows
The bot uses this help article (and nothing else): "DATEV-Export: Kontenzuordnung und häufige Fehler"

# DATEV-Export: Kontenzuordnung und häufige Fehler

Spendstone übergibt fertige Rechnungen als Buchungsstapel an DATEV. Damit DATEV sie annimmt, braucht jede Buchung die richtigen Konten und Schlüssel. Diese werden in der **Zuordnung** festgelegt.

## Wo Sie die Zuordnung finden

**Einstellungen > Integrationen > DATEV > Zuordnung** (nur für Finanzadministratoren).

## Was die Zuordnung enthält

| Spendstone | DATEV |
|---|---|
| Ausgabenkategorie | Sachkonto (Kontenrahmen SKR03 oder SKR04) |
| Umsatzsteuersatz | Steuerschlüssel |
| Kostenstelle | Kostenstelle (KOST1) |
| Lieferant | Kreditorenkonto |

## Häufige Exportfehler

| Fehlermeldung | Bedeutung | Lösung |
|---|---|---|
| Sachkontenlänge stimmt nicht überein | Ihre DATEV-Einrichtung nutzt eine andere Kontenlänge (zum Beispiel 4 oder 5 Stellen) als die Zuordnung | Stellen Sie die Kontenlänge unter **DATEV > Allgemein** passend zu Ihrem DATEV-Mandanten ein |
| Kein Konto für Kategorie zugeordnet | Einer Ausgabenkategorie fehlt ein Sachkonto | Ergänzen Sie das Konto in der Zuordnung |
| Ungültiger Steuerschlüssel | Der Steuerschlüssel existiert in Ihrem Kontenrahmen nicht | Wählen Sie einen gültigen Steuerschlüssel für diesen Steuersatz |
| Kreditorenkonto fehlt | Der Lieferant hat noch keine Kreditorennummer | Ergänzen Sie die Kreditorennummer oder lassen Sie Spendstone eine in Ihrem Nummernkreis anlegen |

## Nach der Korrektur

Gehen Sie zu **Rechnungen**, filtern Sie nach dem Status *Export fehlgeschlagen*, markieren Sie die Rechnungen und klicken Sie auf **Erneut exportieren**.

## Gut zu wissen

Fragen Sie Ihre Steuerberatung, wenn Sie unsicher sind, welche Konten oder Steuerschlüssel richtig sind. Spendstone kann das nicht für Sie entscheiden.

## Messages to write
Exactly 3 messages, in this order: 1. customer, 2. bot, 3. customer.

---
# Ticket card T00004

**Language:** English
**When:** January 2025
**Who writes:** An employee who buys things for their team; not a finance person. Uses Spendstone a few times a month. Their company (electrical engineering) is based in Germany.

## What really happened
The approver is away and nobody at the client knows that each user can set a substitute under Profile > Out of office.

## How the conversation goes
In-app chat. The bot answers first; in its last message it hands over to a support agent, who then continues the chat.
This is a general how-to question that help content should cover, but the bot can't answer it: it gives a vague, general reply or says it can't help with this, then hands over. The support agent then gives the correct answer.

## What the bot knows
The bot uses this help article (and nothing else): "How approvals work: an overview"

# How approvals work: an overview

Before anything is ordered, the right people need to agree. Spendstone sends each purchase request to its approvers automatically.

## Who approves

1. The **owner of the request's cost centre** always approves first.
2. Depending on your company's rules, further steps may follow, for example a head of department for larger amounts or IT for hardware.

The approvers are fixed when the request is submitted. See *How requests are routed to approvers (cost centres)* for details.

## For approvers

- New approvals appear under **Tasks** and arrive by email.
- Open the request, check it and click **Approve** or **Reject**. When you reject, add a short reason.
- Need more information? Click **Ask a question**. The requester gets a message and the request waits for the answer.

## For requesters

- The request's **timeline** shows each approval step and who is currently approving.
- If nothing has happened for **2 working days**, you can click **Send reminder**.
- If your request is rejected, you'll see the reason. Change the request and submit it again.

## Multi-step approvals

With several steps, approvers are asked one after another, in a fixed order. A rejection at any step ends the approval.

## Placeholder
Include the placeholder [[NAME]] exactly once, in one of the customer's messages, where a real customer would naturally write it (for example in a sign-off with their name). Write it exactly like that, with the square brackets.

## Messages to write
Exactly 5 messages, in this order: 1. customer, 2. bot, 3. agent, 4. customer, 5. agent.

---
# Ticket card T00006

**Language:** English
**When:** January 2025
**Who writes:** An accounts payable clerk who processes invoices every day. Knows accounting terms; wants invoices paid on time. Their company (logistics) is based in Austria.

## What really happened
The price difference is real but agreed with the supplier; the clerk doesn't know they can release the invoice with a reason.

## How the conversation goes
In-app chat. The bot answers first; in its last message it hands over to a support agent, who then continues the chat.
The support agent's first answer is wrong or incomplete in a way an inexperienced agent might get it wrong: it contradicts how the product really works. The customer tries it, it doesn't help, and they come back. Then the correct answer is given.
After the problem seems solved, the customer comes back because it isn't really solved or happens again.

## What the bot knows
The bot uses this help article (and nothing else): "Why an invoice is blocked in matching: tolerance rules explained"

# Why an invoice is blocked in matching: tolerance rules explained

Spendstone compares each invoice with its order, and with the goods receipt if your company uses three-way matching. If the numbers differ by more than your company allows, the invoice is **blocked**. A blocked invoice is not an error: it means the check is working.

## Two-way and three-way matching

- **Two-way:** invoice compared with the order.
- **Three-way:** invoice compared with the order and the goods receipt (the confirmation that the goods arrived).

Your company decides which one applies.

## Tolerances

Small differences are accepted automatically. The default tolerances are:

| Check | Default |
|---|---|
| Price | Up to 2% per line, at most €100 per line |
| Quantity | Must match exactly |
| Rounding | Up to €5 on the invoice total |

Finance admins can change these under **Settings > Matching > Tolerances**.

## Block reasons and what to do

| Reason shown | What it means | What to do |
|---|---|---|
| Price difference | The invoice price is higher than the order price plus tolerance | Ask the supplier for a credit note, or release the invoice with a reason |
| Quantity difference | More was invoiced than ordered or received | Check the delivery; ask for a corrected invoice |
| Missing goods receipt | Nobody has confirmed the delivery yet | Ask the requester to confirm receipt. The invoice is checked again automatically |
| No order found | The order number on the invoice is missing or unknown | Add the correct order number in the invoice |

## Releasing a blocked invoice

Users with the permission *Release blocked invoices* (usually AP clerks) can click **Release** and enter a reason. The reason is saved for audit purposes.

## Good to know

- Before contacting support, check the block reason. Most blocks are solved by a goods receipt, a credit note or a release.
- If tolerances seem too strict for your business, ask your finance admin to review them.

## Messages to write
Exactly 8 messages, in this order: 1. customer, 2. bot, 3. customer, 4. bot, 5. agent, 6. customer, 7. agent, 8. customer.

---
# Ticket card T00013

**Language:** English
**When:** January 2025
**Who writes:** An accounts payable clerk who processes invoices every day. Knows accounting terms; wants invoices paid on time. Their company (electrical engineering) is based in Austria.

## What really happened
The clerk doesn't understand what the tolerance rules are and thinks the block is an error.

## How the conversation goes
In-app chat. The bot answers first; in its last message it hands over to a support agent, who then continues the chat.
The support agent believes this is a product bug and escalates it to engineering via Jira. Later the agent relays engineering's answer: the product works as designed. The agent then explains what the customer needs to do.

## What the bot knows
The bot uses this help article (and nothing else): "Why an invoice is blocked in matching: tolerance rules explained"

# Why an invoice is blocked in matching: tolerance rules explained

Spendstone compares each invoice with its order, and with the goods receipt if your company uses three-way matching. If the numbers differ by more than your company allows, the invoice is **blocked**. A blocked invoice is not an error: it means the check is working.

## Two-way and three-way matching

- **Two-way:** invoice compared with the order.
- **Three-way:** invoice compared with the order and the goods receipt (the confirmation that the goods arrived).

Your company decides which one applies.

## Tolerances

Small differences are accepted automatically. The default tolerances are:

| Check | Default |
|---|---|
| Price | Up to 2% per line, at most €100 per line |
| Quantity | Must match exactly |
| Rounding | Up to €5 on the invoice total |

Finance admins can change these under **Settings > Matching > Tolerances**.

## Block reasons and what to do

| Reason shown | What it means | What to do |
|---|---|---|
| Price difference | The invoice price is higher than the order price plus tolerance | Ask the supplier for a credit note, or release the invoice with a reason |
| Quantity difference | More was invoiced than ordered or received | Check the delivery; ask for a corrected invoice |
| Missing goods receipt | Nobody has confirmed the delivery yet | Ask the requester to confirm receipt. The invoice is checked again automatically |
| No order found | The order number on the invoice is missing or unknown | Add the correct order number in the invoice |

## Releasing a blocked invoice

Users with the permission *Release blocked invoices* (usually AP clerks) can click **Release** and enter a reason. The reason is saved for audit purposes.

## Good to know

- Before contacting support, check the block reason. Most blocks are solved by a goods receipt, a credit note or a release.
- If tolerances seem too strict for your business, ask your finance admin to review them.

## Messages to write
Exactly 10 messages, in this order: 1. customer, 2. bot, 3. customer, 4. bot, 5. agent, 6. customer, 7. agent, 8. customer, 9. agent, 10. customer.

---
# Ticket card T00028

**Language:** German
Austrian customer: Austrian German is fine (for example 'Jänner').
**When:** January 2025
**Who writes:** An accounts payable clerk who processes invoices every day. Knows accounting terms; wants invoices paid on time. Their company (automotive supply) is based in Austria.

## What really happened
Two genuine invoices from different suppliers that share an invoice number are wrongly flagged as duplicates.

The customer gives far too little information to tell what is going on (for example "It doesn't work!!" with no details). The real situation below must only be guessable, not clear. If someone asks for details, the customer doesn't answer the question or adds nothing useful.

## How the conversation goes
In-app chat. The bot answers first; in its last message it hands over to a support agent, who then continues the chat.
The problem is handled well: whoever answers gives a correct, complete answer without unnecessary steps. If the bot hands over, it's because the case needs a person (for example, checking the customer's settings), not because it lacks knowledge.

## What the bot knows
The bot finds no help article on this topic.

## Messages to write
Exactly 6 messages, in this order: 1. customer, 2. bot, 3. agent, 4. customer, 5. agent, 6. customer.
