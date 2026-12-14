# Redaction report

Data: sample (10 tickets, 69 messages). Produced by `notebooks/01_prepare_data.ipynb`.

## Inserted personal details

| pii_type   |   caught |   inserted | share   |
|:-----------|---------:|-----------:|:--------|
| iban       |        1 |          1 | 100%    |
| name       |        1 |          1 | 100%    |
| total      |        2 |          2 | 100%    |

Over-redaction: 0 of 69 messages had something removed although nothing was inserted.

## Hand-written edge cases

28 of 29 as expected. Misses:

- `Our CFO Frank wants to change the rule` (first name excluded on purpose: expected MISS)

## Limitation

Rule-based redaction misses names that are also everyday words and unusual formats. A production system would add a trained name recogniser (for example Microsoft Presidio or spaCy).
