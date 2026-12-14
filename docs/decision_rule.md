# Decision rule: how every ticket is labelled

*Used by the AI classifier and by the human reviewer. Both follow exactly the same rules.*

Every ticket gets **two labels**, answering two questions.

## Question 1: Why did this ticket happen?

| Label | Use when | Spendstone example |
|---|---|---|
| **Code** | The product doesn't work as designed (a bug), or a needed capability is missing | SAP sync fails because of a connector bug |
| **Coach team** | Spendstone's own people caused the problem earlier: a setup mistake at onboarding, or wrong advice in a previous ticket | Requests go to the wrong approver because the consultant mapped cost centres wrongly |
| **Coach users** | The product works as designed, but the customer didn't know how to use it, or the help content was missing or unclear | Approval is stuck because the requester doesn't know about the substitute feature |
| **Other** | The question isn't about how the product works: billing, contracts, or the client's own processes | "How many user seats are in our contract?" |
| **Unclear** | The ticket lacks the information needed to decide, even for a human | "Doesn't work!!" with no details, and no reply to the bot's follow-up |

**The prevention test:** ask *"What single change would have prevented this ticket?"* If several changes would, pick the first that fits in this order:

```mermaid
flowchart TD
    S[Read the ticket] --> I{Enough information<br/>to decide?}
    I -->|No| U[Unclear + best guess]
    I -->|Yes| C{Would a product fix<br/>have prevented it?}
    C -->|Yes| Code[Code]
    C -->|No| T{Did our own people<br/>cause it earlier?}
    T -->|Yes| Team[Coach team]
    T -->|No| Us{Would the customer<br/>knowing how have prevented it?}
    Us -->|Yes| Users[Coach users]
    Us -->|No| O[Other]
```

**One important boundary:** a feature that works but is *confusing* is **Coach users** at ticket level, not Code. If many customers struggle with it even though good help articles exist, the whole theme is flagged as **"Coach now, Code later"** in the analysis. That way, individual labels stay consistent, and the design problem still shows up.

### Rules for "Unclear"

1. **Only for missing information:** use it when even a human couldn't decide from the ticket, never just because a case is tricky.
2. **Always with a best guess:** the most likely cause is recorded in a separate field, so nothing is lost.
3. **Measured:** the share of Unclear tickets is reported, with a target under 5%. Many vague tickets are a finding in themselves: the support form may need to ask better questions.

### Tricky cases

| Situation | Label | Why |
|---|---|---|
| Invoice blocked; the consultant set the price tolerance to 0% at onboarding | Coach team | A correct setup would have prevented it, and Coach team comes before Coach users |
| Finance admin can't find where to add a rule in the new editor; a help article exists | Coach users | The product works; the theme may later be flagged "Coach now, Code later" |
| SAP sync fails because the client entered the wrong login details | Coach users | Had a consultant entered them, it would be Coach team; a connector bug would be Code |
| "Can you add bulk approval?" | Code | A needed capability is missing |
| Supplier asks when they'll be paid; the portal shows "payment scheduled for the 15th" | Coach users | The answer was available in the product |
| Supplier asks when they'll be paid; the client hasn't approved the invoice yet | Other | It depends on the client's process, not on Spendstone |

## Question 2: Was it handled well?

One main label per ticket. If several apply, take the first in this list (most serious first):

| Order | Label | Use when |
|---|---|---|
| 1 | **Wrong answer: support agent** | The agent's answer contradicts the help center or the product, or was incomplete so the customer had to come back |
| 2 | **Wrong answer: bot** | The bot's answer was wrong or incomplete |
| 3 | **Unnecessary escalation** | Sent to engineering, then closed as "works as designed" |
| 4 | **Bot couldn't answer** | The bot handed over a *general* question that a help article should cover (a knowledge base gap) |
| 5 | **Too many back-and-forths** | Four or more replies for a question one correct answer would solve |
| 6 | **Handled well** | Correct answer, no unnecessary steps |

If the bot hands over because the case *needs* a human (for example, changing a client's settings), that's **Handled well**, not "Bot couldn't answer." Only gaps in general knowledge count against the knowledge base.

## What the AI returns for each ticket

```json
{
  "theme_key": "<a key from the curated codebook>",
  "cause": "coach_users",
  "best_guess_if_unclear": null,
  "confidence": "high",
  "handling": "bot_couldnt_answer",
  "reason": "Substitute feature exists; bot had no article on it",
  "evidence": "my manager is on holiday, who approves now?"
}
```

Allowed values:
- `theme_key`: a key from the curated codebook (Module 1, step 5), or `none_of_these`. The codebook is built from the AI's own theme discovery, never from the hidden `themes` table
- `cause`: `code`, `coach_team`, `coach_users`, `other`, `unclear`
- `best_guess_if_unclear`: one of the first four causes when `cause` is `unclear`, otherwise `null`
- `confidence`: `high`, `medium`, `low` (low-confidence tickets go to a human review list)
- `handling`: `wrong_answer_agent`, `wrong_answer_bot`, `unnecessary_escalation`, `bot_couldnt_answer`, `too_many_back_and_forths`, `handled_well`
