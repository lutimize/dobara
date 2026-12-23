# Demo video plan (under 3 minutes)

Record only after the Patram run exists. The header must read "Recorded reading by bharatgenai/Patram1.5-7B" or "Reading live with ...". Do not show the comparison reader as if it were Patram.

| Time | Screen | Words (caption or voice) |
| --- | --- | --- |
| 0:00 | A synthetic marksheet, one mark circled: 54 | An admission clerk types this mark into a form. If the reader sees 34, nobody notices. |
| 0:15 | The same row: figures, words, theory + practical, column total | This page already says the mark up to four times. Dobara accepts a mark only when two of them agree. |
| 0:35 | Terminal: `python app.py --reader patram --live`, open a clean page | Patram 1.5 answers two different questions about the page: the figures, then the words. |
| 1:00 | "Ready to file", evidence tags, save as CSV | Every accepted value shows where it was found. |
| 1:15 | A blurred or handwritten page | Here two places disagree. The value goes to a person, with both readings. |
| 1:35 | A page whose words and figures were printed differently | The page contradicts itself. Reading it perfectly would still give a wrong mark, so it is not accepted. |
| 1:50 | A page with an instruction printed on it | The page tells the computer to change the marks. It is shown as a note and not followed. |
| 2:05 | `python evaluate.py --reader patram`, the results table | Error rate among accepted marks, and the share sent to a person, on 90 test pages and 100 CORD receipts. |
| 2:35 | The failures listed in the write-up | Where it still fails. |
| 2:50 | Repository address | One command repeats every number. |
