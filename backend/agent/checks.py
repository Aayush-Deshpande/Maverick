"""What the copilot may say: every sentence is checked before it leaves the server (D120).

A sentence is held back when it holds a number or a designation (API SG, EN 228, MIL-L-87252) that is in none of the data the
model was given: a language model knows many oils and fuels, and not which one this engine takes. It is also held back when it calls the engine
healthy while the status is CAUTION or NO-GO, or when the model writes a tool call as text. The check compares values, not meanings: a right number said about the wrong
reading passes. The model's instructions and the conversation tests (scripts/verify/copilot_talks.py) are for that.
"""
from __future__ import annotations

import json
import re
from typing import Any, Collection, Dict, Iterator, List, Optional, Sequence, Set

SENTENCE = re.compile(r"(?<=[.!?])(?=\s)|(?<=\n)")
NUMBER = re.compile(r"(?<![A-Za-z_\d.])\d+(?:[.,]\d+)*")
STEP = re.compile(r"^\s*(?:[-*#|>]\s*)*(?:\d+[.)]\s)?")                 # "2. Check ..." : the 2 is no reading
HEALTHY = re.compile(r"\b(engine|everything|all readings|it|we)('s| is| are|'re| looks?)( all| completely| perfectly| currently)? "
                     r"(healthy|fine|normal|ok|okay|good)\b|\bnothing('s| is) wrong\b", re.I)
NOT_NOW = re.compile(r"\b(not|n't|before|was|were|until|if|once|when|after)\b", re.I)
SERIOUS = ("CAUTION", "NO-GO")
TOLERANCE, SMALLEST = 0.02, 0.051                                        # "about 1.7" for 1.68, "88" for 87.6
CODE = re.compile(r"(?<![A-Za-z])[A-Z][A-Z0-9]*[A-Z][A-Z0-9]*(?![a-z])")
EVERYDAY = frozenset("AI OK GO NO ON OFF UAV RPM EGT CHT OAT ECU TCU FADEC RUL ATA CAN PM AM ISA NASA ADVISORY CAUTION ENGINE NOT YES".split())
UNITS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = {w: 10 * n for n, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), start=2)}
SPELLED = re.compile(rf"\b({'|'.join(TENS)})(?:[- ]({'|'.join(UNITS[1:10])}))?\b|\b({'|'.join(UNITS[11:])})\b", re.I)


def _value(n: str) -> float:
    """1,352 is a thousand; 10,5 is how the European certificates write 10.5."""
    return float(n.replace(",", "") if re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?", n) else n.replace(",", "."))


def _numbers_in(value: Any) -> Iterator[float]:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    for n in re.findall(r"\d+(?:,\d{3}(?!\d))+(?:\.\d+)?|\d+[.,]\d+|\d+", text):
        yield _value(n)


def _changes(live: Dict[str, Any]) -> Iterator[float]:
    """How far a reading moved, and how far it is from its limits: a fair thing to say, but not written in the data."""
    for name, r in (live.get("readings") or {}).items():
        now = r.get("now")
        if isinstance(now, (int, float)):
            others = [r.get("min"), r.get("max")] + [then.get(name) for then in (live.get("earlier") or {}).values()]
            yield from (abs(now - o) for o in others if isinstance(o, (int, float)))


def allowed_numbers(live: Dict[str, Any], *data: Any) -> List[float]:
    found = [n for d in (live, *data) for n in _numbers_in(d)] + list(_changes(live))
    return found + [100 * n for n in found if n <= 1] + [100 - 100 * n for n in found if n <= 1]      # 0.82 is 82 %, and 18 % against


def _written_numbers(sentence: str) -> Iterator[float]:
    for n in NUMBER.findall(STEP.sub("", sentence, count=1)):
        try:
            yield _value(n)
        except ValueError:                                              # a section or part number such as 4.2.1
            continue
    for tens, unit, teen in SPELLED.findall(sentence):
        yield float(TENS[tens.lower()] + (UNITS.index(unit.lower()) if unit else 0)) if tens else float(UNITS.index(teen.lower()))


def codes_in(*data: Any) -> Set[str]:
    return {c for d in data for c in CODE.findall(d if isinstance(d, str) else json.dumps(d, ensure_ascii=False))}


def unknown_codes(sentence: str, known: Collection[str]) -> Set[str]:
    return set(CODE.findall(sentence)) - set(known) - EVERYDAY


def is_grounded(sentence: str, allowed: Sequence[float]) -> bool:
    return all(any(abs(v - a) <= max(SMALLEST, TOLERANCE * abs(a)) for a in allowed) for v in _written_numbers(sentence))


def contradicts(sentence: str, level: Optional[str]) -> bool:
    return level in SERIOUS and bool(HEALTHY.search(sentence)) and not NOT_NOW.search(sentence)


class Checked:
    """Lets text through sentence by sentence and counts what was held back."""

    def __init__(self, level: Optional[str], tool_names: Sequence[str] = ()) -> None:
        self.level = level
        self._numbers: List[float] = []
        self._codes: Set[str] = set()
        self._tools = tool_names
        self._open, self.said = "", ""
        self.held_back: List[str] = []

    def knows(self, live: Dict[str, Any], *data: Any) -> None:
        """What the model has been given: from now on its sentences are compared with this."""
        self._numbers, self._codes = allowed_numbers(live, *data), codes_in(live, *data)

    def _pass(self, sentence: str) -> str:
        wrong = (not is_grounded(sentence, self._numbers) or unknown_codes(sentence, self._codes)
                 or contradicts(sentence, self.level) or any(t in sentence for t in self._tools))
        if wrong and sentence.strip():
            self.held_back.append(sentence.strip())
            return ""
        self.said += sentence
        return sentence

    def feed(self, piece: str) -> str:
        self._open += piece
        *done, self._open = SENTENCE.split(self._open)
        return "".join(map(self._pass, done))

    def finish(self) -> str:
        rest, self._open = self._open, ""
        return self._pass(rest)
