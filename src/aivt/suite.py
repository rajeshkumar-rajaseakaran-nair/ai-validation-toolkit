"""Combine several validation reports into one release decision."""

from __future__ import annotations

from typing import Iterable

from .core import CheckResult, ValidationReport


def combine(reports: Iterable[ValidationReport], rule: str = "all",
            k: int | None = None, title: str = "Release decision") -> ValidationReport:
    """Combine reports with a decision rule.

    rule="all"   every report must pass (strictest; recommended for safety)
    rule="k_of_n" at least ``k`` reports must pass
    """
    reports = list(reports)
    passed = [r.passed for r in reports]
    if rule == "all":
        ok = all(passed)
        desc = "all validators must pass"
    elif rule == "k_of_n":
        if k is None:
            raise ValueError("k is required for rule='k_of_n'")
        ok = sum(passed) >= k
        desc = f"at least {k} of {len(reports)} validators must pass"
    else:
        raise ValueError("rule must be 'all' or 'k_of_n'")
    breakdown = ", ".join(f"{r.title}: {'pass' if r.passed else 'fail'}"
                          for r in reports)
    out = ValidationReport(title)
    out.add(CheckResult(name="decision", passed=ok,
                        details=f"{desc} ({breakdown})",
                        evidence={r.title: r.passed for r in reports}))
    return out
