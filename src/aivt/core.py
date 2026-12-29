"""Core result types shared by all validators."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class CheckResult:
    """Outcome of a single validation check."""

    name: str
    passed: bool
    details: str = ""
    evidence: Dict[str, Any] = field(default_factory=dict)

    def __str__(self) -> str:
        mark = "PASS" if self.passed else "FAIL"
        text = f"[{mark}] {self.name}"
        return f"{text}: {self.details}" if self.details else text


@dataclass
class ValidationReport:
    """A collection of check results with a simple summary."""

    title: str
    results: List[CheckResult] = field(default_factory=list)

    def add(self, result: CheckResult) -> None:
        self.results.append(result)

    def extend(self, results: List[CheckResult]) -> None:
        self.results.extend(results)

    @property
    def passed(self) -> bool:
        return all(r.passed for r in self.results)

    @property
    def failures(self) -> List[CheckResult]:
        return [r for r in self.results if not r.passed]

    @property
    def pass_rate(self) -> float:
        if not self.results:
            return 1.0
        return sum(r.passed for r in self.results) / len(self.results)

    def summary(self) -> str:
        lines = [f"== {self.title} ==",
                 f"{len(self.results)} checks, {len(self.failures)} failed "
                 f"(pass rate {self.pass_rate:.0%})"]
        lines += [f"  {r}" for r in self.results]
        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "passed": self.passed,
            "pass_rate": self.pass_rate,
            "results": [
                {"name": r.name, "passed": r.passed,
                 "details": r.details, "evidence": r.evidence}
                for r in self.results
            ],
        }
