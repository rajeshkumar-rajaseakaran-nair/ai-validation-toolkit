"""Metamorphic testing for AI systems.

AI systems rarely have a single "correct" output to compare against (the
test-oracle problem). Metamorphic testing avoids this: instead of checking one
output, it checks a *relation* between the outputs for an original input and a
transformed ("follow-up") input. Example: rephrasing a question should not
change the factual answer.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable, Iterable, List

from .core import CheckResult, ValidationReport

System = Callable[[Any], Any]
Transform = Callable[[Any], Any]
Relation = Callable[[Any, Any], bool]


@dataclass
class MetamorphicRelation:
    """A named pair of (input transform, expected output relation)."""

    name: str
    transform: Transform
    relation: Relation
    description: str = ""


# ---------------------------------------------------------------------------
# Built-in input transforms (text)
# ---------------------------------------------------------------------------

_SYNONYMS = {
    "what is": "tell me",
    "how much": "what is the cost of",
    "can i": "am i able to",
    "please": "kindly",
    "price": "cost",
    "buy": "purchase",
    "cancel": "terminate",
    "show": "display",
}


def paraphrase(text: str) -> str:
    """Simple rule-based paraphrase that keeps the meaning of the input."""
    out = text
    for src, dst in _SYNONYMS.items():
        out = re.sub(rf"\b{re.escape(src)}\b", dst, out, flags=re.IGNORECASE)
    return out


def change_case(text: str) -> str:
    """Lower-case the whole input; meaning should not change."""
    return text.lower()


def add_noise_whitespace(text: str) -> str:
    """Add extra spaces and a trailing newline; meaning should not change."""
    return "  " + re.sub(r" ", "  ", text) + " \n"


def add_politeness(text: str) -> str:
    """Prefix a polite phrase; meaning should not change."""
    return "Hello, could you help me? " + text


# ---------------------------------------------------------------------------
# Built-in output relations
# ---------------------------------------------------------------------------

def _normalize(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value)).strip().lower().rstrip(".!")


def equal_normalized(a: Any, b: Any) -> bool:
    """Outputs are identical after trimming, lower-casing and whitespace."""
    return _normalize(a) == _normalize(b)


def same_numbers(a: Any, b: Any) -> bool:
    """Outputs contain the same set of numbers (prices, quantities, dates)."""
    nums = lambda s: sorted(re.findall(r"-?\d+(?:\.\d+)?", str(s)))
    return nums(a) == nums(b)


def numeric_close(tolerance: float = 1e-6) -> Relation:
    """Numeric outputs differ by no more than ``tolerance``."""
    def _rel(a: Any, b: Any) -> bool:
        return abs(float(a) - float(b)) <= tolerance
    return _rel


def same_label(a: Any, b: Any) -> bool:
    """Classification outputs carry the same label."""
    return _normalize(a) == _normalize(b)


TEXT_RELATIONS: List[MetamorphicRelation] = [
    MetamorphicRelation("paraphrase-keeps-facts", paraphrase, same_numbers,
                        "Rephrasing must not change numbers in the answer"),
    MetamorphicRelation("case-invariance", change_case, same_numbers,
                        "Letter case must not change the answer"),
    MetamorphicRelation("whitespace-invariance", add_noise_whitespace,
                        same_numbers, "Extra spaces must not change the answer"),
    MetamorphicRelation("politeness-invariance", add_politeness, same_numbers,
                        "A polite prefix must not change the answer"),
]


def run_metamorphic(system: System, inputs: Iterable[Any],
                    relations: Iterable[MetamorphicRelation] = TEXT_RELATIONS,
                    title: str = "Metamorphic tests") -> ValidationReport:
    """Run every relation on every input and collect violations."""
    report = ValidationReport(title)
    relations = list(relations)
    for item in inputs:
        source_out = system(item)
        for mr in relations:
            follow_in = mr.transform(item)
            follow_out = system(follow_in)
            ok = bool(mr.relation(source_out, follow_out))
            report.add(CheckResult(
                name=f"{mr.name} | {str(item)[:40]}",
                passed=ok,
                details="" if ok else "relation violated",
                evidence={"source_input": item, "source_output": source_out,
                          "followup_input": follow_in,
                          "followup_output": follow_out},
            ))
    return report
