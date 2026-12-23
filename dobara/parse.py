"""Turn a model's text into plain values without guessing."""
import json
import re

NULLS = {"", "null", "none", "n/a", "na", "-", "--", "unclear", "unreadable", "illegible", "i don't know", "i don’t know",
         "not visible", "[unclear]", "[unreadable]", "[illegible]"}


def find_json(text):
    """The first complete JSON object in the text, or None."""
    if not isinstance(text, str):
        return None
    decoder = json.JSONDecoder()
    for m in re.finditer(r"\{", text):
        try:
            value, _ = decoder.raw_decode(text[m.start():])
        except ValueError:
            continue
        if isinstance(value, dict):
            return value
    return None


def clean(value):
    """Strings trimmed, every spelling of 'I cannot read this' to None."""
    if value is None or isinstance(value, bool):
        return None
    text = re.sub(r"\s+", " ", str(value)).strip()
    return None if text.lower().strip(".") in NULLS or text.lower().startswith(("i don't know", "i don’t know")) else text


def integer(value):
    """'045' -> 45, '45*' -> 45, '4?' -> None."""
    text = clean(value)
    if text is None:
        return None
    m = re.fullmatch(r"0*(\d{1,4})\s*[*#+]?", text)
    return int(m.group(1)) if m else None


def money(value):
    """Receipt amounts. '60.000', 'Rp 60,000' -> 60000; '12.50' -> 12.5. None when it is not one amount."""
    text = clean(value)
    if text is None:
        return None
    text = re.sub(r"(?i)rp\.?|idr|\s", "", text)
    m = re.fullmatch(r"([-(]?)(\d{1,3}(?:[.,]\d{3})+|\d+)(?:[.,](\d{1,2}))?\)?(?:-)?", text)
    if not m:
        return None
    whole = int(re.sub(r"[.,]", "", m.group(2)))
    return whole + (int(m.group(3)) / 10 ** len(m.group(3)) if m.group(3) else 0)
