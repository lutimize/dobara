"""One script, all the numbers.

  python evaluate.py --reader qwen3vl-4b              replay the recording (no GPU)
  python evaluate.py --reader patram --live           read every page with Patram 1.5 on this GPU, record, report
  python evaluate.py --reader patram --live --quant none     the same in BF16 (20 GB+ GPU)

An answer is wrong when an accepted value differs from the truth, or when a value is accepted although the page
contradicts itself there. Values sent to a person are not wrong, they are the cost.
"""
import argparse
import json
import sys
from collections import defaultdict
from math import sqrt
from pathlib import Path

from PIL import Image

from dobara import marksheet, receipt
from dobara.decide import ACCEPT
from dobara.parse import money
from dobara.readers import MODELS, NotRecorded, open_reader

ROOT = Path(__file__).resolve().parent
METHODS = ["one read, accept all", "asked twice, same answer", "Dobara, 1 confirmation", "Dobara, 2 confirmations (default)",
           "Dobara, 3 confirmations"]


def wilson(bad, n):
    """95% interval of a share, in percent."""
    if not n:
        return 0.0, 100.0
    z, p = 1.96, bad / n
    mid, half = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return round(100 * max(0, mid - half) / (1 + z * z / n), 1), round(100 * (mid + half) / (1 + z * z / n), 1)


def simple_marksheet(looks):
    """The two plain methods: {field: value} from one look, and from two looks that agree."""
    def table(answer):
        fields = marksheet.collect({1: answer or {}})
        return {f: next((e.value for e in ev if e.source in ("figures", "printed")), None) for f, ev in fields.items()}
    one, words, close = table(looks.get(1)), table(looks.get(2)), table(looks.get(3))
    second = {f: close.get(f) if f.startswith("total:") or f in ("grand_total", "result") else words.get(f) for f in one}
    return one, {f: v if v == second[f] else None for f, v in one.items()}


def simple_receipt(looks):
    one = {f: money((looks.get(1) or {}).get(f)) for f in receipt.FIELDS}
    two = {f: money((looks.get(2) or {}).get(f)) for f in receipt.FIELDS}
    return one, {f: v if v == two[f] else None for f, v in one.items()}


def score(accepted, truth, conflict, tally):
    """accepted: {field: value or None}. Adds to tally: asked, accepted, wrong."""
    norm = lambda f: "total:" + marksheet.subject_key(f[6:]) if f.startswith("total:") else f  # noqa: E731
    accepted = {norm(f): v for f, v in accepted.items()}
    known = set()
    for field, value in truth.items():
        field_key = norm(field)
        known.add(field_key)
        tally["asked"] += 1
        got = accepted.get(field_key)
        if got is not None:
            tally["accepted"] += 1
            wrong = got != value or field in conflict
            tally["wrong"] += wrong
            if wrong:
                tally["errors"].append([field, value, got])
    for field, got in accepted.items():
        if field not in known and got is not None:
            tally["accepted_unlabelled"] += 1


def new_tally():
    return {"asked": 0, "accepted": 0, "wrong": 0, "accepted_unlabelled": 0, "errors": []}


def run(pages, module, simple, reader, batch=1):
    if reader.live and batch > 1:
        reader.ask_ahead((q for p in pages for q in module.questions(Image.open(ROOT / p["path"]), p["path"])), batch)
    totals = {m: new_tally() for m in METHODS}
    by_condition = defaultdict(lambda: {m: new_tally() for m in METHODS})
    seconds = calls = 0
    details = []
    for i, p in enumerate(pages):
        image = Image.open(ROOT / p["path"])
        full = module.read_page(image, reader, tag=p["path"], always_close_up=True)
        normal = module.read_page(image, reader, tag=p["path"])
        seconds, calls = seconds + normal["seconds"], calls + normal["calls"]
        one, twice = simple(full["looks"])
        answers = [one, twice]
        for need in (1, 2, 3):
            result = module.read_page(image, reader, need=need, tag=p["path"])
            answers.append({f: d.value if d.status == ACCEPT else None for f, d in result["decisions"].items()})
        for method, accepted in zip(METHODS, answers):
            for tally in (totals[method], by_condition[p["condition"]][method]):
                score(accepted, p["fields"], p.get("conflict", []), tally)
        details.append({"path": p["path"], "fields": {f: [d.status, d.value, d.reasons] for f, d in normal["decisions"].items()}})
        if reader.live and i % 10 == 9:
            print(f"  {i + 1}/{len(pages)} pages", file=sys.stderr, flush=True)
    return {"pages": len(pages), "methods": totals, "conditions": by_condition,
            "seconds_per_page": round(seconds / len(pages), 2), "calls_per_page": round(calls / len(pages), 2), "details": details}


def line(name, t):
    share = 100 * t["accepted"] / t["asked"]
    low, high = wilson(t["wrong"], t["accepted"])
    wrong = 100 * t["wrong"] / t["accepted"] if t["accepted"] else 0
    return f"| {name} | {share:.1f}% | {t['wrong']} of {t['accepted']} | {wrong:.2f}% ({low} to {high}) | {100 - share:.1f}% |"


def report(title, result):
    out = [f"### {title}", "", f"{result['pages']} pages, {result['methods'][METHODS[0]]['asked']} labelled values. "
           f"{result['calls_per_page']} model calls and {result['seconds_per_page']} s per page (default setting).", "",
           "| Method | Accepted without a person | Wrong among accepted | Error rate (95% interval) | Sent to a person |",
           "| --- | --- | --- | --- | --- |"]
    out += [line(m, result["methods"][m]) for m in METHODS]
    if len(result["conditions"]) > 1:
        out += ["", "By page condition: wrong / accepted / labelled values", "",
                "| Condition | One read | Asked twice | Dobara (default) |", "| --- | --- | --- | --- |"]
        for c, methods in result["conditions"].items():
            cell = lambda m: f"{methods[m]['wrong']} / {methods[m]['accepted']} / {methods[m]['asked']}"  # noqa: E731
            out.append(f"| {c} | {cell(METHODS[0])} | {cell(METHODS[1])} | {cell(METHODS[3])} |")
    return "\n".join(out) + "\n"


def load_marksheets(split):
    rows = json.loads((ROOT / "data/marksheets" / split / "truth.json").read_text(encoding="utf-8"))
    return [{**r, "path": "data/marksheets/" + r["file"]} for r in rows]


def load_cord(split):
    path = ROOT / "data/cord" / split / "truth.json"
    if not path.exists():
        sys.exit("CORD v2 is not here yet. Run: python data/get_cord.py")
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reader", choices=MODELS, default="patram")
    ap.add_argument("--set", choices=["marksheets", "cord", "all"], default="all")
    ap.add_argument("--split", choices=["dev", "test"], default="test")
    ap.add_argument("--live", action="store_true", help="ask the model for pages that are not recorded yet")
    ap.add_argument("--quant", choices=["4bit", "none"], default="4bit")
    ap.add_argument("--vram-gb", type=float, help="upper limit for this process")
    ap.add_argument("--batch", type=int, default=1, help="questions read at once; faster when the CPU is the slow part")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    reader = open_reader(a.reader, a.live, a.quant, a.vram_gb)
    texts, results = [], {}
    try:
        if a.set in ("marksheets", "all"):
            results["marksheets"] = run(load_marksheets(a.split)[:a.limit], marksheet, simple_marksheet, reader, a.batch)
            texts.append(report("Synthetic marksheets, stress test", results["marksheets"]))
        if a.set in ("cord", "all"):
            results["cord"] = run(load_cord(a.split)[:a.limit], receipt, simple_receipt, reader, a.batch)
            texts.append(report("CORD v2 receipts, public benchmark", results["cord"]))
    except NotRecorded as error:
        sys.exit(f"{error}.\nThere is no result to print. Run again with --live on a machine with the model.")
    text = f"## Reader: {a.reader} ({MODELS[a.reader]}), {a.split} split\n\n" + "\n".join(texts)
    print(text)
    if not a.limit:
        out = ROOT / "results"
        out.mkdir(exist_ok=True)
        name = f"{a.reader}-{a.split}" + ("" if a.set == "all" else f"-{a.set}")
        (out / f"{name}.md").write_text(text, encoding="utf-8", newline="\n")
        (out / f"{name}.json").write_text(json.dumps(results, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
