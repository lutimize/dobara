"""Receipts, for the public benchmark (CORD v2). Same decision, different evidence: the amounts must add up."""
from PIL import Image, ImageOps

from .decide import ACCEPT, Evidence, decide
from .parse import find_json, money

FIELDS = ("subtotal", "tax", "total", "cash", "change")

FIRST = """Read this receipt. Copy the amounts exactly as printed; do not calculate or correct anything. Use null for any amount that is not printed or is unclear.
"subtotal" is the line called subtotal. "tax" is the tax line. "total" is the final amount to pay. "cash" is the cash the customer handed over. "change" is the cash given back. Return only this JSON, on one line, without extra spaces:
{"subtotal": "", "tax": "", "service": "", "discount": "", "total": "", "cash": "", "change": ""}"""

SECOND = """This is the lower part of a receipt, enlarged. List every printed line that has an amount, from top to bottom, with its label exactly as printed. Then answer from those lines. Use null when the receipt has no such line. Return only this JSON, on one line, without extra spaces:
{"lines": [{"label": "", "amount": ""}], "subtotal": "", "tax": "", "total": "", "cash": "", "change": ""}"""


def prepare(image):
    image = ImageOps.exif_transpose(image).convert("RGB")
    k = 1300 / max(image.size)
    return image.resize((round(image.width * k), round(image.height * k)), Image.LANCZOS)


def lower_part(image):
    image = ImageOps.exif_transpose(image).convert("RGB")
    part = image.crop((0, round(image.height * 0.3), image.width, image.height))
    k = 1300 / max(part.size)
    return ImageOps.autocontrast(part.resize((round(part.width * k), round(part.height * k)), Image.LANCZOS), cutoff=1)


def judge(looks, need=2):
    evidence = {f: [] for f in FIELDS}
    for look, answer in looks.items():
        amounts = {f: money((answer or {}).get(f)) for f in FIELDS + ("service", "discount")}
        for f in FIELDS:
            if amounts[f] is not None:
                evidence[f].append(Evidence(amounts[f], "printed", look))
        # Sums can support a value. They cannot contradict one: receipts round, and tax is often already inside.
        sums = []
        if amounts["cash"] is not None and amounts["change"] is not None:
            sums.append(("total", amounts["cash"] - amounts["change"]))
        if amounts["cash"] is not None and amounts["total"] is not None:
            sums.append(("change", amounts["cash"] - amounts["total"]))
        if amounts["total"] is not None and amounts["change"] is not None:
            sums.append(("cash", amounts["total"] + amounts["change"]))
        if amounts["subtotal"] is not None:
            extra = [amounts[f] or 0 for f in ("tax", "service")]
            sums.append(("total", amounts["subtotal"] + sum(extra) - abs(amounts["discount"] or 0)))
        for f, value in sums:
            if any(e.value == value for e in evidence[f]):
                evidence[f].append(Evidence(value, "sum", look))
    return {f: decide(evidence[f], need) for f in FIELDS}


def read_page(image, reader, need=2, tag="", always_close_up=True):
    calls = [reader.ask(prepare(image), FIRST, tag + "|first")]
    looks = {1: find_json(calls[0]["text"])}
    calls.append(reader.ask(lower_part(image), SECOND, tag + "|second"))
    looks[2] = find_json(calls[1]["text"])
    return {"decisions": judge(looks, need), "looks": looks, "seconds": sum(c["seconds"] for c in calls), "calls": len(calls)}


def questions(image, tag):
    """Everything read_page may ask about this page, for reading ahead in batches."""
    return [(prepare(image), FIRST, tag + "|first"), (lower_part(image), SECOND, tag + "|second")]
