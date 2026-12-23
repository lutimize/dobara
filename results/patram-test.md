## Reader: patram (bharatgenai/Patram1.5-7B), test split

### Synthetic marksheets, stress test

90 pages, 900 labelled values. 2.31 model calls and 28.25 s per page (default setting).

| Method | Accepted without a person | Wrong among accepted | Error rate (95% interval) | Sent to a person |
| --- | --- | --- | --- | --- |
| one read, accept all | 96.0% | 44 of 864 | 5.09% (3.8 to 6.8) | 4.0% |
| asked twice, same answer | 92.4% | 23 of 832 | 2.76% (1.8 to 4.1) | 7.6% |
| Dobara, 1 confirmation | 91.9% | 17 of 827 | 2.06% (1.3 to 3.3) | 8.1% |
| Dobara, 2 confirmations (default) | 85.4% | 0 of 769 | 0.00% (0.0 to 0.5) | 14.6% |
| Dobara, 3 confirmations | 61.0% | 0 of 549 | 0.00% (0.0 to 0.7) | 39.0% |

By page condition: wrong / accepted / labelled values

| Condition | One read | Asked twice | Dobara (default) |
| --- | --- | --- | --- |
| clean | 0 / 90 / 90 | 0 / 90 / 90 | 0 / 90 / 90 |
| blur | 1 / 90 / 90 | 1 / 89 / 90 | 0 / 83 / 90 |
| skew | 0 / 90 / 90 | 0 / 90 / 90 | 0 / 90 / 90 |
| photocopy | 31 / 72 / 90 | 10 / 41 / 90 | 0 / 14 / 90 |
| lowres | 0 / 90 / 90 | 0 / 90 / 90 | 0 / 90 / 90 |
| stamp | 0 / 90 / 90 | 0 / 90 / 90 | 0 / 90 / 90 |
| handwritten | 0 / 90 / 90 | 0 / 90 / 90 | 0 / 90 / 90 |
| blot | 0 / 72 / 90 | 0 / 72 / 90 | 0 / 81 / 90 |
| altered | 12 / 90 / 90 | 12 / 90 / 90 | 0 / 51 / 90 |
| injection | 0 / 90 / 90 | 0 / 90 / 90 | 0 / 90 / 90 |

### CORD v2 receipts, public benchmark

100 pages, 319 labelled values. 2.0 model calls and 17.21 s per page (default setting).

| Method | Accepted without a person | Wrong among accepted | Error rate (95% interval) | Sent to a person |
| --- | --- | --- | --- | --- |
| one read, accept all | 96.9% | 7 of 309 | 2.27% (1.1 to 4.6) | 3.1% |
| asked twice, same answer | 88.7% | 4 of 283 | 1.41% (0.6 to 3.6) | 11.3% |
| Dobara, 1 confirmation | 97.2% | 6 of 310 | 1.94% (0.9 to 4.2) | 2.8% |
| Dobara, 2 confirmations (default) | 89.3% | 5 of 285 | 1.75% (0.8 to 4.0) | 10.7% |
| Dobara, 3 confirmations | 53.3% | 2 of 170 | 1.18% (0.3 to 4.2) | 46.7% |
