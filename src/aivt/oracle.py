"""Statistical oracles for non-deterministic AI systems.

An LLM can give a different answer each time it is called, so a single run
cannot prove it is correct. These helpers run a system many times and make a
decision with an explicit confidence level.

Important design choice: a system is only accepted when the evidence shows it
is good enough (non-inferiority). A plain "we could not detect a problem" test
tends to pass faulty systems when the sample is small.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Any, Callable, Tuple

from .core import CheckResult

_Z = {0.90: 1.2816, 0.95: 1.6449, 0.975: 1.9600, 0.99: 2.3263}


def _z(one_sided_confidence: float) -> float:
    if one_sided_confidence not in _Z:
        raise ValueError(f"confidence must be one of {sorted(_Z)}")
    return _Z[one_sided_confidence]


def wilson_interval(successes: int, n: int,
                    confidence: float = 0.95) -> Tuple[float, float]:
    """Two-sided Wilson score interval for a pass rate."""
    if n <= 0:
        raise ValueError("n must be positive")
    z = _z((1 + confidence) / 2)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def wilson_lower_bound(successes: int, n: int,
                       confidence: float = 0.95) -> float:
    """One-sided lower confidence bound for a pass rate."""
    z = _z(confidence)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half)


def non_inferiority(successes: int, n: int, required_rate: float,
                    margin: float = 0.05, confidence: float = 0.95,
                    name: str = "non-inferiority") -> CheckResult:
    """Accept only if the pass rate is shown to be >= required_rate - margin.

    The check passes when the one-sided lower confidence bound of the observed
    pass rate is above ``required_rate - margin``.
    """
    lower = wilson_lower_bound(successes, n, confidence)
    threshold = required_rate - margin
    ok = lower >= threshold
    return CheckResult(
        name=name,
        passed=ok,
        details=(f"pass rate {successes}/{n} = {successes / n:.1%}, "
                 f"lower bound {lower:.1%} vs threshold {threshold:.1%}"),
        evidence={"successes": successes, "n": n, "lower_bound": lower,
                  "threshold": threshold, "confidence": confidence},
    )


def required_sample_size(expected_rate: float, required_rate: float,
                         margin: float = 0.05, confidence: float = 0.95,
                         max_n: int = 100_000) -> int:
    """Smallest n where a system at ``expected_rate`` would pass the check.

    Useful for planning: how many runs are needed before a decision is
    meaningful?
    """
    threshold = required_rate - margin
    if expected_rate <= threshold:
        raise ValueError("expected_rate must be above required_rate - margin")
    for n in range(5, max_n + 1):
        if wilson_lower_bound(round(expected_rate * n), n, confidence) >= threshold:
            return n
    raise ValueError("no sample size found below max_n")


def run_repeated(system: Callable[[Any], Any], prompt: Any,
                 judge: Callable[[Any], bool], n: int = 30,
                 required_rate: float = 0.95, margin: float = 0.05,
                 confidence: float = 0.95) -> CheckResult:
    """Call ``system`` n times, judge each output, then test non-inferiority."""
    outputs = [system(prompt) for _ in range(n)]
    successes = sum(bool(judge(o)) for o in outputs)
    result = non_inferiority(successes, n, required_rate, margin, confidence,
                             name=f"repeated-run | {str(prompt)[:40]}")
    result.evidence["sample_outputs"] = outputs[:5]
    return result


def consistency(system: Callable[[Any], Any], prompt: Any, n: int = 20,
                min_agreement: float = 0.8,
                normalize: Callable[[Any], Any] = lambda x: str(x).strip().lower()
                ) -> CheckResult:
    """Check that the most common answer appears at least ``min_agreement``."""
    answers = [normalize(system(prompt)) for _ in range(n)]
    top, count = Counter(answers).most_common(1)[0]
    rate = count / n
    return CheckResult(
        name=f"consistency | {str(prompt)[:40]}",
        passed=rate >= min_agreement,
        details=f"top answer agreement {rate:.0%} (required {min_agreement:.0%})",
        evidence={"top_answer": top, "distinct_answers": len(set(answers))},
    )
