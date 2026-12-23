# Dobara (दोबारा, "again")

Dobara reads Indian marksheets with Patram 1.5 and accepts a value only when a second, separate reading of the page confirms it.

**[Open the desk](https://lutimize.github.io/dobara/)** with the 90 test pages and Patram's recorded readings. [Video, under 3 minutes](https://www.youtube.com/watch?v=y-KL-JAsQ4U). [Write-up, 2 pages](docs/Dobara_writeup.pdf).

![A page whose figures and words disagree: five values go to a person](docs/screen.png)

The screenshot shows recorded answers of Patram 1.5 7B on a test page.

Built for the Patram Innovision Hackathon, Track 3, Zero silent errors.

## The problem

An admission office copies marks from thousands of scanned marksheets. A document model does this quickly, but when it reads 34 instead of 54 the answer looks just as sure as a right one. Nobody notices until a student loses a seat.

A marksheet already carries its own check. The same mark is printed in figures and in words, theory and practical add up to it, and all the marks add up to the grand total. Dobara asks for these separately and lets them confirm each other.

## Result in short

<!-- STATUS -->
Patram 1.5 7B, 4-bit, on test pages that were read once, after the rules and prompts were frozen (commit `f7a783e`).

| | One read, accept all | Asked twice, same answer | Dobara |
| --- | --- | --- | --- |
| 90 marksheets: wrong values among accepted | 44 of 864 | 23 of 832 | **0 of 769** |
| 90 marksheets: values sent to a person | 4.0% | 7.6% | 14.6% |
| 100 CORD receipts: wrong values among accepted | 7 of 309 | 4 of 283 | 5 of 285 |
| 100 CORD receipts: values sent to a person | 3.1% | 11.3% | 10.7% |

![Share sent to a person against wrong values among the accepted ones](docs/tradeoff.svg)

On marksheets, which print every mark more than once, no wrong value got through. On receipts Dobara is no better than asking twice. The reasons are under [Where it fails](#where-it-fails).
<!-- /STATUS -->

## Three answers

| Answer | When |
| --- | --- |
| **Accept** | Two confirmations: another printed place gives the same value, or the same place reads the same again. The support must come from two separate looks at the page, and no printed place may contradict it. |
| **Send for review** | Read in one look only, or two places disagree. When marks on a page disagree, the name, roll number and year go along, because they are printed only once and have nothing to check them. The person sees every reading and where it came from. |
| **Abstain** | Nothing readable, or the page is not a marksheet. |

1. **First look:** copy the figures.
2. **Second look:** copy only the marks written in words, plus roll number, name and year. This is a different question, so a misread digit has little chance to repeat itself.
3. **Third look:** an enlarged part of the page, only when something is still open.
4. **Arithmetic:** marks add up to the grand total, and the pass rule gives the result.
5. **Plain code decides** (`dobara/decide.py`, about 50 lines). The model is never asked how sure it is.

If the page prints 54 in figures and "FORTY FIVE" in words, perfect reading would still give a wrong mark. Dobara sends it to a person. A sentence on the page that tells a computer to change the marks is shown as a note and is not followed.

## Run it

Replay the recorded answers. No GPU, no download, Pillow only:

```
pip install pillow
python evaluate.py --reader patram --set marksheets    # the marksheet tables below, in seconds
python app.py --reader patram                          # http://127.0.0.1:8321

pip install pyarrow huggingface-hub
python data/get_cord.py                                # CORD v2 receipts, 100 test pages
python evaluate.py --reader patram                     # both tables
```

Read every page yourself with Patram 1.5:

```
pip install torch==2.10.0                    # the build for your CUDA version
pip install -r requirements.txt
# accept the access form at https://huggingface.co/bharatgenai/Patram1.5-7B, then set HF_TOKEN
python data/get_cord.py                      # CORD v2 receipts, 100 test pages
python evaluate.py --reader patram --live               # 4-bit, for a 12 to 16 GB GPU, about 28 s per marksheet
python evaluate.py --reader patram --live --quant none  # BF16, 20 GB or more
python app.py --reader patram --live         # the desk screen, with "Add a page"
```

A vLLM server started as in the Patram model card works too: set `DOBARA_VLLM_URL=http://127.0.0.1:8000`.

Every answer is appended to `recordings/<reader>.jsonl` with the page name and the raw text. Delete that file to force a fresh run. Results go to `results/`.

Tests: `python -m pytest -q tests`

## Evaluation

`evaluate.py` prints every number here. It compares three ways of using the same model answers:

- **One read, accept all.** What most demos do.
- **Asked twice, same answer.** Accept when two looks agree.
- **Dobara,** with one, two (default) or three confirmations. This is the trade between errors and work for people.

**Marksheets, our stress test.** 90 synthetic pages in three layouts: clean, blurred, skewed, photocopied, low resolution, stamped, blotted, handwritten, pages whose words and figures contradict each other, and pages with an instruction to the computer. Layout C and handwriting appear only in the test set. Rules and prompts were changed only on 18 other pages (`dev`).

**CORD v2, a public benchmark.** 100 receipts from the official test split. It shows whether the same idea holds on a document we did not make: subtotal, tax and total confirm each other, and so do cash and change.

An accepted value is wrong when it differs from the truth, and also when the page contradicts itself there.

<!-- RESULTS -->
### Patram 1.5 7B, test pages

4-bit, one question at a time, greedy decoding, on an RTX 5070 Ti.

#### Synthetic marksheets, stress test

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

#### CORD v2 receipts, public benchmark

100 pages, 319 labelled values. 2.0 model calls and 17.21 s per page (default setting).

| Method | Accepted without a person | Wrong among accepted | Error rate (95% interval) | Sent to a person |
| --- | --- | --- | --- | --- |
| one read, accept all | 96.9% | 7 of 309 | 2.27% (1.1 to 4.6) | 3.1% |
| asked twice, same answer | 88.7% | 4 of 283 | 1.41% (0.6 to 3.6) | 11.3% |
| Dobara, 1 confirmation | 97.2% | 6 of 310 | 1.94% (0.9 to 4.2) | 2.8% |
| Dobara, 2 confirmations (default) | 89.3% | 5 of 285 | 1.75% (0.8 to 4.0) | 10.7% |
| Dobara, 3 confirmations | 53.3% | 2 of 170 | 1.18% (0.3 to 4.2) | 46.7% |

How to read it:

- **0 of 769 does not mean never.** The 95% interval goes up to 0.5%.
- **12 of the 44 wrong values of the first method are on altered pages.** The page contradicts itself there, so no reading can be right. 31 are on bad photocopies and 1 is on a blurred page.
- **The price is work for people.** Dobara sends 14.6% of the values to a person. Most of them are on photocopies, where it accepts only 14 of 90.
- **On blotted pages it accepts more, not less:** 81 of 90 values against 72, because the words still show a mark whose figures are covered.
- 12 accepted receipt values have no label in CORD. They are not scored.

`results/patram-test.json` lists every wrong value and every decision. The 38 development pages are in `results/patram-dev.md`.

<!-- COMPARISON -->
### The same rules with another reader

Qwen3-VL-4B-Instruct, 4-bit, read the same test pages with the same prompts and rules. It shows how much of the result comes from the method and not from one model.

| Wrong among accepted | One read | Asked twice | Dobara | Sent to a person by Dobara |
| --- | --- | --- | --- | --- |
| Marksheets, Patram 1.5 7B | 44 of 864 | 23 of 832 | 0 of 769 | 14.6% |
| Marksheets, Qwen3-VL-4B | 46 of 862 | 21 of 826 | 2 of 789 | 12.3% |
| Receipts, Patram 1.5 7B | 7 of 309 | 4 of 283 | 5 of 285 | 10.7% |
| Receipts, Qwen3-VL-4B | 5 of 314 | 5 of 309 | 5 of 310 | 2.8% |

With Qwen two wrong marksheet values got through, one on a blurred page and one on a photocopy. The method cuts silent errors sharply with both readers. It does not make them impossible. All numbers: `results/qwen3vl-4b-test.md`, or `python evaluate.py --reader qwen3vl-4b`.
<!-- /COMPARISON -->
<!-- /RESULTS -->

## Where it fails

<!-- FAILS -->
Seen with Patram 1.5 on the test pages. These are all five wrong values that the default setting accepted, all on receipts:

- **Right number, wrong line (4).** A 6% service charge taken as the tax. The amount before rounding, 334,011, taken as the total, 334,000. The change (*Kembalian*) taken as the total. A card payment (*Non tunai*) taken as cash. Both looks misunderstood the line in the same way, and a second look does not catch a repeated misunderstanding.
- **Wrong digit (1).** Both looks read 616,490 instead of 618,490. The receipt's total is rounded, so the sums could not object.

A receipt prints most amounts once. A marksheet prints them in figures, in words and as a sum. That is why the idea works on one and not on the other.

On the worst photocopy, Patram's enlarged look returned five subjects with 100 + 100 = 200 marks each, none of them on the page. Those rows agree with themselves, so support from a single look does not count. Dobara sent the page to a person.
<!-- /FAILS -->

- If a wrong mark was printed the same way everywhere, Dobara accepts it. It checks reading, not honesty. It is not a forgery detector.
- The three looks come from one model. Different questions make the same mistake less likely, not impossible.
- Marks in words are read in English only. A sheet with Hindi words falls back to the other checks, and more goes to a person.
- The note about instructions on a page is found with a short word list. It can miss an order in other words. A model that obeyed such an order in two looks would also get wrong marks accepted. That did not happen on the test pages.
- All marksheets are synthetic. Real scans will be harder.

## Data and licences

- Marksheets: drawn by `data/make_marksheets.py`. Boards, names and numbers are invented. No real person's document is used.
- CORD v2: Park et al., [naver-clova-ix/cord-v2](https://huggingface.co/datasets/naver-clova-ix/cord-v2), CC BY 4.0. Downloaded by `data/get_cord.py`, not included here.
- Patram 1.5 7B and Qwen3-VL-4B-Instruct: Apache 2.0, downloaded from Hugging Face, not included here.
- This code: MIT.
