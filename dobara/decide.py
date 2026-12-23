"""The decision. No model runs here: only what was read, where it was printed, and whether it agrees.

Evidence is one reading of one value.
  source: which printed place it came from ("figures", "words", "parts", "column" ...)
  look:   which pass over the page read it (1 whole page, 2 whole page with another question, 3 enlarged)

Two things make a value believable: another printed place says the same, or another look at the same place says
the same. Two things stop it whatever the score: a printed place that never agrees with it, and support that all
comes from one look. A model that loses the page invents figures, words and sums that fit each other.
"""
from collections import namedtuple

Evidence = namedtuple("Evidence", "value source look")
Decision = namedtuple("Decision", "status value strength reasons evidence")

ACCEPT, REVIEW, ABSTAIN = "accept", "review", "abstain"


def strength(value, evidence):
    """Distinct printed places that say `value`, plus one when some place said it in two looks."""
    agree = [e for e in evidence if e.value == value]
    places = {e.source for e in agree}
    repeated = any(len({e.look for e in agree if e.source == p}) > 1 for p in places)
    return len(places) + (1 if repeated else 0)


def candidate(evidence):
    """The value with the most support. Ties go to the one read first."""
    values = list(dict.fromkeys(e.value for e in evidence if e.value is not None))
    return max(values, key=lambda v: strength(v, evidence)) if values else None


def disputes(value, evidence):
    """One sentence for every printed place that was read but never gave `value`."""
    said = {}
    for e in evidence:
        said.setdefault(e.source, []).append(e.value)
    return [f"{source} says {values[0]}, not {value}" for source, values in said.items() if value not in values]


def decide(evidence, need=2):
    evidence = [e for e in evidence if e.value is not None]
    value = candidate(evidence)
    if value is None:
        return Decision(ABSTAIN, None, 0, ["nothing readable"], evidence)
    score = strength(value, evidence)
    reasons = disputes(value, evidence)
    if reasons:
        return Decision(REVIEW, value, score, reasons, evidence)
    if need > 1 and len({e.look for e in evidence if e.value == value and e.look}) < 2:  # look 0 is arithmetic, not a look
        return Decision(REVIEW, value, score, ["read in one look only"], evidence)
    if score < need:
        return Decision(REVIEW, value, score, [f"only {score} of {need} confirmations"], evidence)
    return Decision(ACCEPT, value, score, [], evidence)
