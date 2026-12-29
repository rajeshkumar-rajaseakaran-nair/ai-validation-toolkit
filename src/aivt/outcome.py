"""Outcome validation for AI agents: "task completed, outcome wrong".

An AI agent can report success ("order placed", "refund issued") while the
business result is wrong: the wrong price, a duplicate charge, a missing
discount. Checking the agent's message is not enough; the resulting *state*
must satisfy business rules (invariants).

An invariant is a function ``(before, after, actions) -> (ok, message)``.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Callable, Dict, Iterable, List, Tuple

from .core import CheckResult, ValidationReport

State = Dict[str, Any]
Action = Dict[str, Any]
Invariant = Callable[[State, State, List[Action]], Tuple[bool, str]]


def invariant(name: str):
    """Decorator that attaches a readable name to an invariant function."""
    def wrap(fn: Invariant) -> Invariant:
        fn.invariant_name = name  # type: ignore[attr-defined]
        return fn
    return wrap


# ---------------------------------------------------------------------------
# Reusable invariant builders
# ---------------------------------------------------------------------------

def no_duplicate(key: str, action_type: str | None = None) -> Invariant:
    """No two actions (optionally of one type) share the same ``key`` value.

    Catches double charges, duplicate orders and unsafe retries.
    """
    @invariant(f"no-duplicate-{key}")
    def _inv(before, after, actions):
        vals = [a.get(key) for a in actions
                if action_type is None or a.get("type") == action_type]
        dups = [v for v, c in Counter(vals).items() if v is not None and c > 1]
        return (not dups, f"duplicates: {dups}" if dups else "")
    return _inv


def field_equals(field: str, expected: Callable[[State], Any],
                 tolerance: float = 0.005) -> Invariant:
    """``after[field]`` must equal a value computed from the final state."""
    @invariant(f"{field}-correct")
    def _inv(before, after, actions):
        want, got = expected(after), after.get(field)
        try:
            ok = abs(float(got) - float(want)) <= tolerance
        except (TypeError, ValueError):
            ok = got == want
        return ok, "" if ok else f"{field}={got}, expected {want}"
    return _inv


def conserved(field: str, tolerance: float = 0.005) -> Invariant:
    """A numeric field (for example total inventory) must not change."""
    @invariant(f"{field}-conserved")
    def _inv(before, after, actions):
        ok = abs(float(before.get(field, 0)) - float(after.get(field, 0))) <= tolerance
        return ok, "" if ok else f"{field} {before.get(field)} -> {after.get(field)}"
    return _inv


def within_bounds(field: str, low: float | None = None,
                  high: float | None = None) -> Invariant:
    """A numeric field must stay within [low, high]."""
    @invariant(f"{field}-in-bounds")
    def _inv(before, after, actions):
        v = float(after.get(field, 0))
        ok = (low is None or v >= low) and (high is None or v <= high)
        return ok, "" if ok else f"{field}={v} outside [{low}, {high}]"
    return _inv


def validate_outcome(before: State, after: State, actions: List[Action],
                     invariants: Iterable[Invariant], agent_reported_success: bool = True,
                     title: str = "Outcome validation") -> ValidationReport:
    """Check every business invariant on the agent's resulting state.

    If the agent reported success but an invariant fails, the report flags a
    "task completed, outcome wrong" (silent) failure.
    """
    report = ValidationReport(title)
    for inv in invariants:
        ok, msg = inv(before, after, actions)
        report.add(CheckResult(
            name=getattr(inv, "invariant_name", inv.__name__),
            passed=bool(ok), details=msg))
    silent = agent_reported_success and not report.passed
    report.add(CheckResult(
        name="no-silent-failure",
        passed=not silent,
        details=("agent reported success but the business outcome is wrong"
                 if silent else ""),
    ))
    return report
