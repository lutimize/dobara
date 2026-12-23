## Reader: qwen3vl-4b (Qwen/Qwen3-VL-4B-Instruct), dev split

### Synthetic marksheets, stress test

18 pages, 180 labelled values. 2.33 model calls and 8.37 s per page (default setting).

| Method | Accepted without a person | Wrong among accepted | Error rate (95% interval) | Sent to a person |
| --- | --- | --- | --- | --- |
| one read, accept all | 97.8% | 13 of 176 | 7.39% (4.4 to 12.2) | 2.2% |
| asked twice, same answer | 91.7% | 5 of 165 | 3.03% (1.3 to 6.9) | 8.3% |
| Dobara, 1 confirmation | 93.3% | 5 of 168 | 2.98% (1.3 to 6.8) | 6.7% |
| Dobara, 2 confirmations (default) | 85.0% | 0 of 153 | 0.00% (0.0 to 2.4) | 15.0% |
| Dobara, 3 confirmations | 60.6% | 0 of 109 | 0.00% (0.0 to 3.4) | 39.4% |

By page condition: wrong / accepted / labelled values

| Condition | One read | Asked twice | Dobara (default) |
| --- | --- | --- | --- |
| clean | 0 / 20 / 20 | 0 / 20 / 20 | 0 / 20 / 20 |
| blur | 0 / 20 / 20 | 0 / 20 / 20 | 0 / 20 / 20 |
| skew | 0 / 20 / 20 | 0 / 20 / 20 | 0 / 20 / 20 |
| photocopy | 10 / 20 / 20 | 2 / 9 / 20 | 0 / 4 / 20 |
| lowres | 0 / 20 / 20 | 0 / 20 / 20 | 0 / 20 / 20 |
| stamp | 0 / 20 / 20 | 0 / 20 / 20 | 0 / 20 / 20 |
| blot | 0 / 16 / 20 | 0 / 16 / 20 | 0 / 18 / 20 |
| altered | 3 / 20 / 20 | 3 / 20 / 20 | 0 / 11 / 20 |
| injection | 0 / 20 / 20 | 0 / 20 / 20 | 0 / 20 / 20 |

### CORD v2 receipts, public benchmark

20 pages, 71 labelled values. 2.0 model calls and 6.54 s per page (default setting).

| Method | Accepted without a person | Wrong among accepted | Error rate (95% interval) | Sent to a person |
| --- | --- | --- | --- | --- |
| one read, accept all | 97.2% | 3 of 69 | 4.35% (1.5 to 12.0) | 2.8% |
| asked twice, same answer | 93.0% | 1 of 66 | 1.52% (0.3 to 8.1) | 7.0% |
| Dobara, 1 confirmation | 98.6% | 3 of 70 | 4.29% (1.5 to 11.9) | 1.4% |
| Dobara, 2 confirmations (default) | 93.0% | 1 of 66 | 1.52% (0.3 to 8.1) | 7.0% |
| Dobara, 3 confirmations | 70.4% | 0 of 50 | 0.00% (0.0 to 7.1) | 29.6% |
