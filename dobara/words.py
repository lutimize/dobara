"""Numbers written in words, the way Indian marksheets print them."""
import re

UNITS = {w: i for i, w in enumerate(
    "ZERO ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE THIRTEEN FOURTEEN FIFTEEN "
    "SIXTEEN SEVENTEEN EIGHTEEN NINETEEN".split())}
TENS = {w: 10 * (i + 2) for i, w in enumerate("TWENTY THIRTY FORTY FIFTY SIXTY SEVENTY EIGHTY NINETY".split())}
SPELLING = {"FOURTY": "FORTY", "NINTY": "NINETY", "NIL": "ZERO", "FOURTEN": "FOURTEEN"}


def to_words(n):
    """45 -> 'FORTY FIVE', 372 -> 'THREE HUNDRED AND SEVENTY TWO'. 0..999."""
    if not 0 <= n <= 999:
        raise ValueError(n)
    names = {v: k for k, v in {**UNITS, **TENS}.items()}
    out = []
    if n >= 100:
        out += [names[n // 100], "HUNDRED"]
        n %= 100
        if n == 0:
            return " ".join(out)
        out.append("AND")
    if n < 20:
        out.append(names[n])
    else:
        out.append(names[n - n % 10])
        if n % 10:
            out.append(names[n % 10])
    return " ".join(out)


def to_digit_words(n, width=3):
    """45 -> 'ZERO FOUR FIVE', the digit-by-digit style some boards use."""
    names = {v: k for k, v in UNITS.items()}
    return " ".join(names[int(d)] for d in str(n).zfill(width))


def from_words(text):
    """Words to int. None when any word is not a number word: a half-read number is not a number."""
    if not isinstance(text, str):
        return None
    tokens = [SPELLING.get(t, t) for t in re.findall(r"[A-Z]+", text.upper()) if t not in ("AND", "ONLY", "MARKS")]
    if not tokens or any(t not in UNITS and t not in TENS and t != "HUNDRED" for t in tokens):
        return None
    if len(tokens) > 1 and all(t in UNITS and UNITS[t] < 10 for t in tokens):
        return int("".join(str(UNITS[t]) for t in tokens))
    total, current, last = 0, 0, None
    for t in tokens:
        if t == "HUNDRED":
            if last is None or not 1 <= current <= 9 or total:
                return None
            total, current = current * 100, 0
        elif t in TENS:
            if current:
                return None
            current = TENS[t]
        else:
            if current and (current % 10 or not 20 <= current <= 90 or not 1 <= UNITS[t] <= 9):
                return None
            current += UNITS[t]
        last = t
    return total + current
