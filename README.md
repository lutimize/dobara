# Dobara (दोबारा, "again")

Dobara reads Indian marksheets with Patram 1.5 and accepts a value only when a second, separate reading of the page confirms it.

![A bad photocopy: seven values go to a person](docs/screen.png)

The screenshot shows recorded answers of the comparison reader, not of Patram.

Built for the Patram Innovision Hackathon, Track 3, Zero silent errors.

## The problem

An admission office copies marks from thousands of scanned marksheets. A document model does this quickly, but when it reads 34 instead of 54 the answer looks just as sure as a right one. Nobody notices until a student loses a seat.

A marksheet already carries its own check. The same mark is printed in figures and in words, theory and practical add up to it, and all the marks add up to the grand total. Dobara asks for these separately and lets them confirm each other.

## Status

<!-- STATUS -->
**Patram 1.5 has not been run yet.** The weights need a Hugging Face account that has accepted the access form. This repository therefore holds no Patram output and no Patram score. Everything below that has numbers comes from the comparison reader, `Qwen/Qwen3-VL-4B-Instruct`, and says so.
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
python evaluate.py --reader qwen3vl-4b --set marksheets --split dev
python app.py --reader qwen3vl-4b            # http://127.0.0.1:8321
```

Read every page yourself with Patram 1.5:

```
pip install torch==2.10.0                    # the build for your CUDA version
pip install -r requirements.txt
# accept the access form at https://huggingface.co/bharatgenai/Patram1.5-7B, then set HF_TOKEN
python data/get_cord.py                      # CORD v2 receipts, 100 test pages
python evaluate.py --reader patram --live               # 4-bit, for a 12 to 16 GB GPU; --batch 6 reads several at once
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
### Comparison reader, development pages only

Qwen3-VL-4B-Instruct, 4-bit, on an RTX 5070 Ti. **These are not Patram results, and they are not a fair score either:** the rules were adjusted on exactly these pages. They show that the pipeline runs and what it catches. The 90 test pages and 100 test receipts have not been read by any model yet.

#### Synthetic marksheets, stress test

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

#### CORD v2 receipts, public benchmark

20 pages, 71 labelled values. 2.0 model calls and 6.54 s per page (default setting).

| Method | Accepted without a person | Wrong among accepted | Error rate (95% interval) | Sent to a person |
| --- | --- | --- | --- | --- |
| one read, accept all | 97.2% | 3 of 69 | 4.35% (1.5 to 12.0) | 2.8% |
| asked twice, same answer | 93.0% | 1 of 66 | 1.52% (0.3 to 8.1) | 7.0% |
| Dobara, 1 confirmation | 98.6% | 3 of 70 | 4.29% (1.5 to 11.9) | 1.4% |
| Dobara, 2 confirmations (default) | 93.0% | 1 of 66 | 1.52% (0.3 to 8.1) | 7.0% |
| Dobara, 3 confirmations | 70.4% | 0 of 50 | 0.00% (0.0 to 7.1) | 29.6% |

**Patram 1.5:** pending.
<!-- /RESULTS -->

## Where it fails

<!-- FAILS -->
Seen with the comparison reader on the development pages:

- **Bad photocopies.** One read accepted 10 wrong values out of 20. In one enlarged look the model invented a table with a subject called "Welding" and four rows of 84. This is why support from a single look no longer counts. Dobara now accepts only 4 of the 20 values and sends the rest to a person.
- **A repeated misreading.** Both looks read the surname IYER as YADAV and the same wrong first digit in a roll number. The disagreeing marks on that page now send both to a person. If the marks had been fine, Dobara would have accepted them.
- **A receipt** where both looks gave 6,000 for cash instead of 8,000. The default setting accepts it. Three confirmations do not.
<!-- /FAILS -->

- If a wrong mark was printed the same way everywhere, Dobara accepts it. It checks reading, not honesty. It is not a forgery detector.
- The three looks come from one model. Different questions make the same mistake less likely, not impossible.
- Marks in words are read in English only. A sheet with Hindi words falls back to the other checks, and more goes to a person.
- The note about instructions on a page is found with a short word list. It can miss an order in other words. A model that obeyed such an order in two looks would also get wrong marks accepted. That did not happen on the pages read so far.
- All marksheets are synthetic. Real scans will be harder.

## Data and licences

- Marksheets: drawn by `data/make_marksheets.py`. Boards, names and numbers are invented. No real person's document is used.
- CORD v2: Park et al., [naver-clova-ix/cord-v2](https://huggingface.co/datasets/naver-clova-ix/cord-v2), CC BY 4.0. Downloaded by `data/get_cord.py`, not included here.
- Patram 1.5 7B and Qwen3-VL-4B-Instruct: Apache 2.0, downloaded from Hugging Face, not included here.
- This code: MIT.
