# Dobara: accept a value only when the page confirms it

Patram Innovision Hackathon, Track 3, Zero silent errors. Draft: every `[Patram]` is filled from `results/patram-test.md` after the run, and nothing is submitted before that.

## Problem

An admission office copies marks from thousands of scanned marksheets into its system. A document model does the typing quickly, but a wrong 34 looks exactly as sure as a right 54. The office does not need a model that never errs. It needs to know which values it can file unseen and which ones a person must look at.

## Approach

A marksheet carries its own check. The same mark is printed in figures and in words, theory and practical add up to it, and all marks add up to the grand total.

Dobara asks Patram 1.5 two different questions about the page: copy the figures, then copy only the words. When something is still open it asks a third, about an enlarged part. The model never judges itself and is never asked for a confidence. About 50 lines of plain code compare the answers:

- **Accept:** two confirmations that come from two separate looks, and no printed place that contradicts the value.
- **Send for review:** support from one look only, or a contradiction. When marks on a page disagree, the name, roll number and year are sent along. The person sees every reading and its place.
- **Abstain:** nothing readable, or not a marksheet.

The two-look rule came from the development pages. On a bad photocopy the comparison model invented a table in the enlarged look: a subject called "Welding" and four rows of 84, in figures, in words and as a sum. Those rows agreed with themselves perfectly. Agreement inside one answer is therefore worth nothing.

A page that prints 54 in figures and "forty five" in words goes to a person even if it was read perfectly.

## Evaluation

Three methods use the same recorded model answers, so the only difference is the decision:

1. one read, accept everything;
2. two reads, accept when they agree;
3. Dobara with one, two (default) or three confirmations.

**Stress test:** 90 synthetic marksheets, nine in each of ten conditions: clean, blur, skew, photocopy, low resolution, stamp, blot, handwritten, altered (figures and words contradict), and an instruction to computers on the page. One layout and the handwriting appear only in the test set. **Public benchmark:** 100 receipts from the CORD v2 test split. Prompts and rules were changed only on 18 other marksheets and 20 receipts from the CORD validation split.

A value counts as wrong when it was accepted and differs from the truth, or when it was accepted although the page contradicts itself there. Error rates come with a 95% Wilson interval, because small test sets make a zero look better than it is.

## Results

| Patram 1.5 7B, 4-bit | Marksheets: accepted | Marksheets: wrong | CORD: accepted | CORD: wrong |
| --- | --- | --- | --- | --- |
| One read | [Patram] | [Patram] | [Patram] | [Patram] |
| Asked twice | [Patram] | [Patram] | [Patram] | [Patram] |
| Dobara, default | [Patram] | [Patram] | [Patram] | [Patram] |

Time per page on an RTX 5070 Ti: [Patram].

`python evaluate.py --reader patram` prints these numbers from the recorded answers without a GPU. With `--live` it reads every page again.

## Where it fails

[Patram: the accepted errors, one by one, from `results/patram-test.json`]

- A wrong mark that is printed the same way everywhere is accepted. Dobara checks reading, not honesty.
- One model gives all the readings, so its mistakes are not fully independent.
- Marks in words are understood in English only.
- The marksheets are synthetic. Real scans will be harder, and the share sent to a person will be higher.

## Next steps

Hindi number words. A trial on real marksheets inside an admission office, with consent, where the pages never leave the building. Other papers that repeat themselves: cheques, invoices, land records.
