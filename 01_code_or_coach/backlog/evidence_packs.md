# Evidence packs

Data: Answer key: the 'perfect classifier' view. Produced by `step9_evidence_packs.py`.

People data is shown by experience group only, never by individual.

## Invoice blocked in matching

| Fact | Value |
|---|---|
| Tickets 2025 | 130 (first in Jan, peak in Dec) |
| Causes | coach_users 83, coach_team 24, code 10, other 8, unclear 5 |
| Who asks | ap_clerk 130 · German 16% |
| Satisfaction | 3.27 (-0.23 vs all tickets) |
| Bot | resolution rate 27% · couldn't answer 21 · wrong answers 5 |
| Support agents | wrong answers 23 of 104 · escalations 36 (bugs confirmed 6, unnecessary 30) |
| Business value | cost of the problem €33,877 · Product €2,710 · Enablement €28,999 · rank 1  |
| Baseline Apr–Jun 2025 | {'tickets': 33, 'bot_resolution_rate': np.float64(0.25), 'bot_couldnt_answer': 5, 'wrong_answers_agent': 5, 'avg_satisfaction': np.float64(3.39)} |

## E-invoice (XRechnung/ZUGFeRD) is rejected

| Fact | Value |
|---|---|
| Tickets 2025 | 120 (first in Mar, peak in Mar) |
| Causes | code 80, coach_users 20, other 12, coach_team 4, unclear 4 |
| Who asks | supplier 84, ap_clerk 36 · German 35% |
| Satisfaction | 3.67 (+0.17 vs all tickets) |
| Bot | resolution rate 41% · couldn't answer 1 · wrong answers 6 |
| Support agents | wrong answers 10 of 83 · escalations 51 (bugs confirmed 51, unnecessary 0) |
| Business value | cost of the problem €23,910 · Product €16,490 · Enablement €4,947 · rank 2  |
| Baseline Apr–Jun 2025 | {'tickets': 50, 'bot_resolution_rate': np.float64(0.41), 'bot_couldnt_answer': 1, 'wrong_answers_agent': 3, 'avg_satisfaction': np.float64(3.62)} |

## New approval rules editor is confusing

| Fact | Value |
|---|---|
| Tickets 2025 | 90 (first in Jun, peak in Jun) |
| Causes | coach_users 70, code 14, unclear 4, other 2 |
| Who asks | finance_admin 90 · German 16% |
| Satisfaction | 3.11 (-0.39 vs all tickets) |
| Bot | resolution rate 64% · couldn't answer 4 · wrong answers 8 |
| Support agents | wrong answers 2 of 36 · escalations 14 (bugs confirmed 13, unnecessary 1) |
| Business value | cost of the problem €23,307 · Product €3,794 · Enablement €18,971 · rank 3 · Coach now, Code later |
| Baseline Apr–Jun 2025 | {'tickets': 18, 'bot_resolution_rate': np.float64(0.72), 'bot_couldnt_answer': 0, 'wrong_answers_agent': 1, 'avg_satisfaction': np.float64(3.09)} |

## Approval stuck, approver is away

| Fact | Value |
|---|---|
| Tickets 2025 | 80 (first in Jan, peak in Jul) |
| Causes | coach_users 64, code 6, other 4, coach_team 4, unclear 2 |
| Who asks | requester 80 · German 16% |
| Satisfaction | 3.24 (-0.26 vs all tickets) |
| Bot | resolution rate 6% · couldn't answer 49 · wrong answers 2 |
| Support agents | wrong answers 3 of 76 · escalations 4 (bugs confirmed 3, unnecessary 1) |
| Business value | cost of the problem €21,155 · Product €1,627 · Enablement €18,443 · rank 4  |
| Baseline Apr–Jun 2025 | {'tickets': 16, 'bot_resolution_rate': np.float64(0.2), 'bot_couldnt_answer': 7, 'wrong_answers_agent': 0, 'avg_satisfaction': np.float64(3.11)} |

## SAP connector sync errors

| Fact | Value |
|---|---|
| Tickets 2025 | 60 (first in Sep, peak in Sep) |
| Causes | code 32, coach_team 18, other 6, unclear 4 |
| Who asks | finance_admin 60 · German 15% |
| Satisfaction | 3.1 (-0.4 vs all tickets) |
| Bot | resolution rate 39% · couldn't answer 0 · wrong answers 2 |
| Support agents | wrong answers 8 of 42 · escalations 17 (bugs confirmed 17, unnecessary 0) |
| Business value | cost of the problem €18,906 · Product €10,803 · Enablement €6,077 · rank 5  |
| Baseline Apr–Jun 2025 | {'tickets': 0, 'bot_resolution_rate': None, 'bot_couldnt_answer': 0, 'wrong_answers_agent': 0, 'avg_satisfaction': None} |

## Invoice data read wrongly (amount, VAT, date)

| Fact | Value |
|---|---|
| Tickets 2025 | 70 (first in Jan, peak in May) |
| Causes | code 55, coach_users 8, other 4, unclear 3 |
| Who asks | ap_clerk 70 · German 16% |
| Satisfaction | 3.56 (+0.06 vs all tickets) |
| Bot | resolution rate 52% · couldn't answer 0 · wrong answers 5 |
| Support agents | wrong answers 4 of 41 · escalations 27 (bugs confirmed 27, unnecessary 0) |
| Business value | cost of the problem €16,965 · Product €13,926 · Enablement €2,026 · rank 6  |
| Baseline Apr–Jun 2025 | {'tickets': 23, 'bot_resolution_rate': np.float64(0.72), 'bot_couldnt_answer': 0, 'wrong_answers_agent': 0, 'avg_satisfaction': np.float64(3.45)} |

## Duplicate invoice not detected, or wrongly flagged

| Fact | Value |
|---|---|
| Tickets 2025 | 40 (first in Jan, peak in Jul) |
| Causes | code 28, coach_users 8, unclear 2, other 2 |
| Who asks | ap_clerk 40 · German 15% |
| Satisfaction | 3.5 (+0.0 vs all tickets) |
| Bot | resolution rate 58% · couldn't answer 0 · wrong answers 6 |
| Support agents | wrong answers 4 of 22 · escalations 15 (bugs confirmed 15, unnecessary 0) |
| Business value | cost of the problem €11,978 · Product €8,826 · Enablement €2,522 · rank 7  |
| Baseline Apr–Jun 2025 | {'tickets': 11, 'bot_resolution_rate': np.float64(0.25), 'bot_couldnt_answer': 0, 'wrong_answers_agent': 2, 'avg_satisfaction': np.float64(3.14)} |

## How to create a request for something not in the catalogue

| Fact | Value |
|---|---|
| Tickets 2025 | 50 (first in Feb, peak in Feb) |
| Causes | coach_users 32, code 8, other 4, coach_team 4, unclear 2 |
| Who asks | requester 50 · German 16% |
| Satisfaction | 3.8 (+0.3 vs all tickets) |
| Bot | resolution rate 69% · couldn't answer 5 · wrong answers 5 |
| Support agents | wrong answers 2 of 19 · escalations 4 (bugs confirmed 2, unnecessary 2) |
| Business value | cost of the problem €11,501 · Product €1,917 · Enablement €8,626 · rank 8  |
| Baseline Apr–Jun 2025 | {'tickets': 10, 'bot_resolution_rate': np.float64(0.71), 'bot_couldnt_answer': 1, 'wrong_answers_agent': 0, 'avg_satisfaction': np.float64(4.25)} |

## Supplier asks when they will be paid

| Fact | Value |
|---|---|
| Tickets 2025 | 40 (first in Jan, peak in Dec) |
| Causes | coach_users 22, other 14, unclear 2, code 2 |
| Who asks | supplier 40 · German 15% |
| Satisfaction | 2.92 (-0.58 vs all tickets) |
| Bot | resolution rate 6% · couldn't answer 13 · wrong answers 1 |
| Support agents | wrong answers 3 of 38 · escalations 5 (bugs confirmed 2, unnecessary 3) |
| Business value | cost of the problem €10,699 · Product €563 · Enablement €6,194 · rank 9  |
| Baseline Apr–Jun 2025 | {'tickets': 12, 'bot_resolution_rate': np.float64(0.1), 'bot_couldnt_answer': 5, 'wrong_answers_agent': 1, 'avg_satisfaction': np.float64(2.75)} |

## User can't see or approve invoices they should have access to

| Fact | Value |
|---|---|
| Tickets 2025 | 50 (first in Jan, peak in Dec) |
| Causes | coach_team 28, coach_users 9, code 6, other 4, unclear 3 |
| Who asks | approver 39, finance_admin 11 · German 16% |
| Satisfaction | 3.64 (+0.14 vs all tickets) |
| Bot | resolution rate 43% · couldn't answer 0 · wrong answers 3 |
| Support agents | wrong answers 2 of 32 · escalations 6 (bugs confirmed 4, unnecessary 2) |
| Business value | cost of the problem €9,312 · Product €1,189 · Enablement €7,331 · rank 10  |
| Baseline Apr–Jun 2025 | {'tickets': 11, 'bot_resolution_rate': np.float64(0.5), 'bot_couldnt_answer': 0, 'wrong_answers_agent': 1, 'avg_satisfaction': np.float64(3.67)} |

## Request goes to the wrong approver

| Fact | Value |
|---|---|
| Tickets 2025 | 45 (first in Jan, peak in Nov) |
| Causes | coach_team 30, coach_users 7, code 4, unclear 2, other 2 |
| Who asks | requester 34, finance_admin 11 · German 16% |
| Satisfaction | 3.72 (+0.22 vs all tickets) |
| Bot | resolution rate 67% · couldn't answer 0 · wrong answers 1 |
| Support agents | wrong answers 4 of 21 · escalations 5 (bugs confirmed 2, unnecessary 3) |
| Business value | cost of the problem €8,379 · Product €779 · Enablement €7,210 · rank 11  |
| Baseline Apr–Jun 2025 | {'tickets': 9, 'bot_resolution_rate': np.float64(0.62), 'bot_couldnt_answer': 0, 'wrong_answers_agent': 1, 'avg_satisfaction': np.float64(3.67)} |

## Booking export to DATEV is rejected

| Fact | Value |
|---|---|
| Tickets 2025 | 55 (first in Feb, peak in Feb) |
| Causes | coach_team 30, code 14, other 8, unclear 3 |
| Who asks | finance_admin 55 · German 51% |
| Satisfaction | 3.84 (+0.34 vs all tickets) |
| Bot | resolution rate 35% · couldn't answer 0 · wrong answers 3 |
| Support agents | wrong answers 3 of 41 · escalations 10 (bugs confirmed 6, unnecessary 4) |
| Business value | cost of the problem €7,088 · Product €1,908 · Enablement €4,089 · rank 12  |
| Baseline Apr–Jun 2025 | {'tickets': 16, 'bot_resolution_rate': np.float64(0.18), 'bot_couldnt_answer': 0, 'wrong_answers_agent': 1, 'avg_satisfaction': np.float64(3.5)} |

## Licence, user seat or billing questions

| Fact | Value |
|---|---|
| Tickets 2025 | 60 (first in Jan, peak in Jan) |
| Causes | other 58, coach_users 2 |
| Who asks | finance_admin 60 · German 15% |
| Satisfaction | 3.83 (+0.33 vs all tickets) |
| Bot | resolution rate 10% · couldn't answer 0 · wrong answers 2 |
| Support agents | wrong answers 10 of 57 · escalations 3 (bugs confirmed 0, unnecessary 3) |
| Business value | cost of the problem €4,850 · Product €0 · Enablement €162 · rank 13  |
| Baseline Apr–Jun 2025 | {'tickets': 17, 'bot_resolution_rate': np.float64(0.1), 'bot_couldnt_answer': 0, 'wrong_answers_agent': 3, 'avg_satisfaction': np.float64(3.67)} |

## Supplier's bank details change is on hold

| Fact | Value |
|---|---|
| Tickets 2025 | 35 (first in Jan, peak in Feb) |
| Causes | coach_users 23, other 4, coach_team 4, code 3, unclear 1 |
| Who asks | supplier 26, ap_clerk 9 · German 17% |
| Satisfaction | 3.61 (+0.11 vs all tickets) |
| Bot | resolution rate 76% · couldn't answer 1 · wrong answers 4 |
| Support agents | wrong answers 2 of 13 · escalations 1 (bugs confirmed 1, unnecessary 0) |
| Business value | cost of the problem €4,388 · Product €387 · Enablement €3,485 · rank 14  |
| Baseline Apr–Jun 2025 | {'tickets': 10, 'bot_resolution_rate': np.float64(0.75), 'bot_couldnt_answer': 1, 'wrong_answers_agent': 0, 'avg_satisfaction': np.float64(2.83)} |

## Supplier can't log in to the portal

| Fact | Value |
|---|---|
| Tickets 2025 | 75 (first in Jan, peak in Jun) |
| Causes | coach_users 52, other 8, code 8, coach_team 4, unclear 3 |
| Who asks | supplier 75 · German 16% |
| Satisfaction | 3.87 (+0.37 vs all tickets) |
| Bot | resolution rate 75% · couldn't answer 6 · wrong answers 7 |
| Support agents | wrong answers 0 of 25 · escalations 6 (bugs confirmed 5, unnecessary 1) |
| Business value | cost of the problem €2,757 · Product €306 · Enablement €2,144 · rank 15  |
| Baseline Apr–Jun 2025 | {'tickets': 22, 'bot_resolution_rate': np.float64(0.75), 'bot_couldnt_answer': 2, 'wrong_answers_agent': 0, 'avg_satisfaction': np.float64(4.09)} |

## Across themes

```json
{
 "coach_team_tickets": 150,
 "coach_team_in_first_90_days": 0.7,
 "other_tickets_in_first_90_days": 0.04,
 "early_coach_team_from_junior_onboardings": 0.86,
 "coach_team_by_theme": {
  "Request goes to the wrong approver": 30,
  "Booking export to DATEV is rejected": 30,
  "User can't see or approve invoices they should have access to": 28,
  "Invoice blocked in matching": 24,
  "SAP connector sync errors": 18,
  "Approval stuck, approver is away": 4,
  "Supplier's bank details change is on hold": 4,
  "How to create a request for something not in the catalogue": 4,
  "E-invoice (XRechnung/ZUGFeRD) is rejected": 4,
  "Supplier can't log in to the portal": 4
 },
 "wrong_answers_by_experience_group": [
  {
   "group": "0-3 months",
   "tickets": 53,
   "wrong_answer_rate": 0.34
  },
  {
   "group": "3-12 months",
   "tickets": 205,
   "wrong_answer_rate": 0.13
  },
  {
   "group": "12+ months",
   "tickets": 392,
   "wrong_answer_rate": 0.09
  }
 ],
 "new_agent_wrong_answers_by_theme": {
  "Invoice blocked in matching": 11,
  "E-invoice (XRechnung/ZUGFeRD) is rejected": 4,
  "Booking export to DATEV is rejected": 1,
  "Licence, user seat or billing questions": 1,
  "SAP connector sync errors": 1
 },
 "unnecessary_escalations_by_theme": {
  "Invoice blocked in matching": 30,
  "Booking export to DATEV is rejected": 4,
  "Supplier asks when they will be paid": 3,
  "Licence, user seat or billing questions": 3,
  "Request goes to the wrong approver": 3,
  "User can't see or approve invoices they should have access to": 2,
  "How to create a request for something not in the catalogue": 2,
  "New approval rules editor is confusing": 1,
  "Approval stuck, approver is away": 1,
  "Supplier can't log in to the portal": 1
 },
 "bot_couldnt_answer_by_theme": {
  "Approval stuck, approver is away": 49,
  "Invoice blocked in matching": 21,
  "Supplier asks when they will be paid": 13,
  "Supplier can't log in to the portal": 6,
  "How to create a request for something not in the catalogue": 5,
  "New approval rules editor is confusing": 4,
  "Supplier's bank details change is on hold": 1,
  "E-invoice (XRechnung/ZUGFeRD) is rejected": 1
 }
}
```
