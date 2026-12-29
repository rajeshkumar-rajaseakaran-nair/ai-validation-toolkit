"""Grounding checks: is every claim in an AI answer supported by the sources?

The default verifier is deliberately simple and transparent (word overlap plus
exact number matching) so it runs anywhere with no model or API key. You can
plug in a stronger verifier, such as an entailment model, with the same
signature: ``verifier(claim, sources) -> bool``.
"""

from __future__ import annotations

import re
from typing import Callable, Iterable, List

from .core import CheckResult, ValidationReport

Verifier = Callable[[str, List[str]], bool]

_STOP = set("a an the is are was were be been of to in on for and or with "
            "at by from that this it as your you our we can will".split())


def split_claims(answer: str) -> List[str]:
    """Split an answer into sentence-level claims."""
    parts = re.split(r"(?<=[.!?])\s+", answer.strip())
    return [p.strip() for p in parts if len(p.strip()) > 3]


def _words(text: str) -> set:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in _STOP}


def _numbers(text: str) -> set:
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def overlap_verifier(min_overlap: float = 0.6) -> Verifier:
    """Claim is supported if its numbers appear in one source and most words match."""
    def _verify(claim: str, sources: List[str]) -> bool:
        cw, cn = _words(claim), _numbers(claim)
        if not cw:
            return True
        for src in sources:
            sw, sn = _words(src), _numbers(src)
            if not cn.issubset(sn):
                continue
            if len(cw & sw) / len(cw) >= min_overlap:
                return True
        return False
    return _verify


def check_grounding(answer: str, sources: Iterable[str],
                    verifier: Verifier | None = None,
                    max_unsupported: int = 0,
                    title: str = "Grounding check") -> ValidationReport:
    """Report each claim and whether the sources support it."""
    verifier = verifier or overlap_verifier()
    sources = list(sources)
    report = ValidationReport(title)
    unsupported = 0
    for claim in split_claims(answer):
        ok = verifier(claim, sources)
        unsupported += not ok
        report.add(CheckResult(
            name=f"claim | {claim[:50]}", passed=ok,
            details="" if ok else "not supported by any source",
        ))
    report.add(CheckResult(
        name="unsupported-claims-limit",
        passed=unsupported <= max_unsupported,
        details=f"{unsupported} unsupported (allowed {max_unsupported})",
    ))
    return report
