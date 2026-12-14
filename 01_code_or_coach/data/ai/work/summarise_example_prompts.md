# summarise: example prompts (no API call made)

## System prompt (the same for every item, cached)

You summarise customer support conversations for a support analysis team at Spendstone, a company that sells spend and invoice management software (purchase requests, approvals, invoice capture and matching, a supplier portal, and accounting integrations such as DATEV and SAP).

For each conversation, record three short facts in English, whatever language the conversation is in:

- **customer_wanted:** what the customer was trying to do or what went wrong for them, in their terms (one sentence).
- **what_happened:** what the bot and/or support agent did (one or two sentences).
- **outcome:** how it ended: solved, workaround, escalated, unresolved, or the customer stopped replying (one sentence).

Describe what you see; don't judge whose fault it was. Personal details have been replaced by tags such as [NAME]; keep them as tags. Use plain, specific language: "invoice blocked because of a price difference" is better than "invoice issue".


## Answer schema

```json
{
 "type": "object",
 "properties": {
  "customer_wanted": {
   "type": "string",
   "description": "One sentence."
  },
  "what_happened": {
   "type": "string",
   "description": "One or two sentences."
  },
  "outcome": {
   "type": "string",
   "description": "One sentence."
  }
 },
 "required": [
  "customer_wanted",
  "what_happened",
  "outcome"
 ]
}
```

## Item T00001

Ticket T00001 | channel: in-app chat | language: en | escalated to engineering: yes (engineering's verdict: bug confirmed) | reopened: no

[1] Customer: Hi, we just noticed we paid an invoice from our cable supplier twice last month. Shouldn't Spendstone have caught that?
[2] Bot (answered from help article C011): I'm sorry to hear that. Spendstone flags a new invoice as a possible duplicate when the supplier, invoice number, invoice date and gross amount all match an existing invoice. The file name and the way the invoice arrived don't matter. Did both invoices have the same invoice number and amount?
[3] Customer: yes exactly the same. one came by email and one the supplier uploaded in the portal. neither got flagged
[4] Bot: Thanks for checking. Since the details match, this needs a closer look, so a colleague from support will take over.
[5] Support agent: Hello, thanks for reaching out. Could you tell me which supplier this is? Spendstone Support
[6] Customer: It's our cable supplier, supplier no. 40213 in Spendstone
[7] Support agent: Thanks. Could you also tell me which browser you used when you released the invoices? Spendstone Support
[8] Customer: Chrome I think? not sure why that matters, both invoices were released normally
[9] Support agent: Understood. And could you send me both invoice numbers as shown in Spendstone, plus the date each one arrived? Spendstone Support
[10] Customer: Both show invoice number 25-00318, invoice date 7 Jan. One arrived on 8 Jan by email, the other on 9 Jan through the portal. The file names were different.
[11] Support agent: Thank you, that's everything I need. It looks like the duplicate check didn't recognise the match, so I've escalated it to our engineering team in Jira. Spendstone Support
[12] Customer: ok, and what do we do in the meantime? we have to get the money back from the supplier anyway
[13] Support agent: Engineering has confirmed a bug: the duplicate check can miss an invoice that arrives through a different channel with a different file name. A fix is in progress. Until then, please compare new invoices from suppliers who use both email and the portal before releasing them, for example by sorting the invoice list by supplier and invoice number. For the double payment, please ask the supplier for a refund or a credit note. Spendstone Support

## Item T00004

Ticket T00004 | channel: in-app chat | language: en | escalated to engineering: no | reopened: no

[1] Customer: hi, my request for new laptops has been sitting in approval for over a week. my manager is on holiday until end of january and nothing moves. what can I do?
[2] Bot (answered from help article C015): I'm sorry for the wait. Requests go to the approvers set for them, and you can see who is currently approving in the request's timeline. If nothing has happened for 2 working days, you can click Send reminder. I can't help further with an approver who is away, so a colleague from support will take over.
[3] Support agent: Hello, thanks for waiting! When an approver is away, there are two options. Approvers can set a substitute under Profile > Out of office, and pending approvals then go to that person. As your manager is already on holiday, the quicker route is your finance admin: they can open your request and click Reassign to send it to another approver. Spendstone Support
[4] Customer: Ah great, didn't know that. I'll ask our finance team to reassign it. Thanks, [NAME]
[5] Support agent: You're welcome! It may be worth suggesting to your team that approvers set a substitute before their holidays, so this doesn't happen again. Spendstone Support

## Item T00006

Ticket T00006 | channel: in-app chat | language: en | escalated to engineering: no | reopened: yes

[1] Customer: Hello, an invoice from our freight forwarder is blocked with 'Price difference'. The price is higher than the PO but we agreed the diesel surcharge with them by phone. How do I get it paid?
[2] Bot (answered from help article C003): Hello! An invoice is blocked when the invoice price is higher than the order price plus your tolerance. By default, up to 2% per line (at most €100 per line) is accepted. For a price difference, you can ask the supplier for a credit note, or release the invoice with a reason.
[3] Customer: Release where? I only see 'Correct data', no release button
[4] Bot: Thanks for checking. Whether you can release blocked invoices depends on your permissions, so a colleague from support will take over to look at this with you.
[5] Support agent: Hello, I've had a look. Blocked invoices can't be released manually in Spendstone. The way to clear a price difference is a credit note from the supplier for the surcharge; once it's uploaded, matching runs again. Spendstone Support
[6] Customer: We asked the forwarder, they refuse a credit note because the surcharge was agreed. The invoice is due on Friday. And your chat assistant said it CAN be released??
[7] Support agent: Apologies, my earlier answer was wrong. Blocked invoices can be released with a reason by anyone with the permission 'Release blocked invoices', usually AP clerks. As you don't see the Release button, that permission is missing for you. Your finance admin can add it under Settings > Users > [user] > Roles and scope. Then open the invoice, click Release and enter the reason, for example the agreed diesel surcharge. Spendstone Support
[8] Customer: ok our admin added it and I could release it. would have been nice to know that two days ago. thanks
