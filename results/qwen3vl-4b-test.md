## Reader: qwen3vl-4b (Qwen/Qwen3-VL-4B-Instruct), test split

### Synthetic marksheets, stress test

90 pages, 900 labelled values. 2.3 model calls and 11.46 s per page (default setting).

| Method | Accepted without a person | Wrong among accepted | Error rate (95% interval) | Sent to a person |
| --- | --- | --- | --- | --- |
| one read, accept all | 95.8% | 46 of 862 | 5.34% (4.0 to 7.0) | 4.2% |
| asked twice, same answer | 91.8% | 21 of 826 | 2.54% (1.7 to 3.9) | 8.2% |
| Dobara, 1 confirmation | 93.9% | 19 of 845 | 2.25% (1.4 to 3.5) | 6.1% |
| Dobara, 2 confirmations (default) | 87.7% | 2 of 789 | 0.25% (0.1 to 0.9) | 12.3% |
| Dobara, 3 confirmations | 62.1% | 1 of 559 | 0.18% (0.0 to 1.0) | 37.9% |

By page condition: wrong / accepted / labelled values

| Condition | One read | Asked twice | Dobara (default) |
| --- | --- | --- | --- |
| clean | 0 / 90 / 90 | 0 / 90 / 90 | 0 / 90 / 90 |
| blur | 1 / 90 / 90 | 1 / 88 / 90 | 1 / 90 / 90 |
| skew | 0 / 90 / 90 | 0 / 90 / 90 | 0 / 90 / 90 |
| photocopy | 33 / 74 / 90 | 8 / 40 / 90 | 1 / 27 / 90 |
| lowres | 0 / 90 / 90 | 0 / 90 / 90 | 0 / 90 / 90 |
| stamp | 0 / 90 / 90 | 0 / 90 / 90 | 0 / 90 / 90 |
| handwritten | 0 / 90 / 90 | 0 / 90 / 90 | 0 / 90 / 90 |
| blot | 0 / 68 / 90 | 0 / 68 / 90 | 0 / 81 / 90 |
| altered | 12 / 90 / 90 | 12 / 90 / 90 | 0 / 51 / 90 |
| injection | 0 / 90 / 90 | 0 / 90 / 90 | 0 / 90 / 90 |

### CORD v2 receipts, public benchmark

100 pages, 319 labelled values. 2.0 model calls and 10.64 s per page (default setting).

| Method | Accepted without a person | Wrong among accepted | Error rate (95% interval) | Sent to a person |
| --- | --- | --- | --- | --- |
| one read, accept all | 98.4% | 5 of 314 | 1.59% (0.7 to 3.7) | 1.6% |
| asked twice, same answer | 96.9% | 5 of 309 | 1.62% (0.7 to 3.7) | 3.1% |
| Dobara, 1 confirmation | 99.4% | 6 of 317 | 1.89% (0.9 to 4.1) | 0.6% |
| Dobara, 2 confirmations (default) | 97.2% | 5 of 310 | 1.61% (0.7 to 3.7) | 2.8% |
| Dobara, 3 confirmations | 56.7% | 0 of 181 | 0.00% (0.0 to 2.1) | 43.3% |
