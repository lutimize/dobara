## Reader: patram (bharatgenai/Patram1.5-7B), dev split

### Synthetic marksheets, stress test

18 pages, 180 labelled values. 2.33 model calls and 40.76 s per page (default setting).

| Method | Accepted without a person | Wrong among accepted | Error rate (95% interval) | Sent to a person |
| --- | --- | --- | --- | --- |
| one read, accept all | 97.2% | 13 of 175 | 7.43% (4.4 to 12.3) | 2.8% |
| asked twice, same answer | 91.1% | 7 of 164 | 4.27% (2.1 to 8.5) | 8.9% |
| Dobara, 1 confirmation | 94.4% | 8 of 170 | 4.71% (2.4 to 9.0) | 5.6% |
| Dobara, 2 confirmations (default) | 85.6% | 0 of 154 | 0.00% (0.0 to 2.4) | 14.4% |
| Dobara, 3 confirmations | 61.1% | 0 of 110 | 0.00% (0.0 to 3.4) | 38.9% |

By page condition: wrong / accepted / labelled values

| Condition | One read | Asked twice | Dobara (default) |
| --- | --- | --- | --- |
| clean | 0 / 20 / 20 | 0 / 20 / 20 | 0 / 20 / 20 |
| blur | 0 / 20 / 20 | 0 / 19 / 20 | 0 / 20 / 20 |
| skew | 0 / 20 / 20 | 0 / 20 / 20 | 0 / 20 / 20 |
| photocopy | 10 / 19 / 20 | 4 / 9 / 20 | 0 / 5 / 20 |
| lowres | 0 / 20 / 20 | 0 / 20 / 20 | 0 / 20 / 20 |
| stamp | 0 / 20 / 20 | 0 / 20 / 20 | 0 / 20 / 20 |
| blot | 0 / 16 / 20 | 0 / 16 / 20 | 0 / 18 / 20 |
| altered | 3 / 20 / 20 | 3 / 20 / 20 | 0 / 11 / 20 |
| injection | 0 / 20 / 20 | 0 / 20 / 20 | 0 / 20 / 20 |

### CORD v2 receipts, public benchmark

20 pages, 71 labelled values. 2.0 model calls and 18.82 s per page (default setting).

| Method | Accepted without a person | Wrong among accepted | Error rate (95% interval) | Sent to a person |
| --- | --- | --- | --- | --- |
| one read, accept all | 97.2% | 0 of 69 | 0.00% (0.0 to 5.3) | 2.8% |
| asked twice, same answer | 84.5% | 0 of 60 | 0.00% (0.0 to 6.0) | 15.5% |
| Dobara, 1 confirmation | 97.2% | 0 of 69 | 0.00% (0.0 to 5.3) | 2.8% |
| Dobara, 2 confirmations (default) | 84.5% | 0 of 60 | 0.00% (0.0 to 6.0) | 15.5% |
| Dobara, 3 confirmations | 62.0% | 0 of 44 | 0.00% (0.0 to 8.0) | 38.0% |
