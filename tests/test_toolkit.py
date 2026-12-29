import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest  # noqa: E402

from aivt import (MetamorphicRelation, check_grounding, combine, conserved,  # noqa: E402
                  field_equals, no_duplicate, non_inferiority, paraphrase,
                  required_sample_size, run_metamorphic, same_numbers,
                  validate_outcome, wilson_interval, wilson_lower_bound)
from aivt.core import ValidationReport, CheckResult  # noqa: E402


# ---- metamorphic ----------------------------------------------------------

def test_paraphrase_changes_wording_not_numbers():
    q = "What is the price of plan 2?"
    assert paraphrase(q) != q
    assert same_numbers(q, paraphrase(q))


def test_metamorphic_detects_wording_sensitive_bug():
    buggy = lambda q: "40" if "cost" in q else "35"
    mr = MetamorphicRelation("paraphrase", paraphrase, same_numbers)
    report = run_metamorphic(buggy, ["What is the price?"], [mr])
    assert not report.passed


def test_metamorphic_passes_stable_system():
    stable = lambda q: "The answer is 35"
    report = run_metamorphic(stable, ["What is the price?", "Can I buy it?"])
    assert report.passed


# ---- statistical oracle ---------------------------------------------------

def test_wilson_interval_contains_rate():
    lo, hi = wilson_interval(45, 50)
    assert lo < 0.9 < hi


def test_non_inferiority_rejects_small_samples():
    # 10/10 looks perfect but is not enough evidence for a 99% requirement
    assert not non_inferiority(10, 10, required_rate=0.99, margin=0.01).passed


def test_non_inferiority_accepts_strong_evidence():
    assert non_inferiority(495, 500, required_rate=0.97, margin=0.02).passed


def test_non_inferiority_rejects_faulty_system():
    assert not non_inferiority(80, 100, required_rate=0.95, margin=0.05).passed


def test_required_sample_size_monotonic():
    assert required_sample_size(0.99, 0.95, 0.02) < required_sample_size(0.97, 0.95, 0.01)


def test_lower_bound_below_point_estimate():
    assert wilson_lower_bound(90, 100) < 0.9


# ---- grounding ------------------------------------------------------------

SRC = ["Refunds are available within 30 days of purchase with a receipt."]


def test_grounding_accepts_supported_answer():
    assert check_grounding("Refunds are available within 30 days of purchase.", SRC).passed


def test_grounding_flags_wrong_number():
    assert not check_grounding("Refunds are available within 90 days of purchase.", SRC).passed


# ---- outcome --------------------------------------------------------------

def test_outcome_flags_silent_failure():
    after = {"subtotal": 100.0, "total": 81.0}
    inv = [field_equals("total", lambda s: s["subtotal"] * 0.9)]
    report = validate_outcome({}, after, [], inv, agent_reported_success=True)
    assert not report.passed
    assert any(r.name == "no-silent-failure" and not r.passed for r in report.results)


def test_no_duplicate_detects_double_charge():
    actions = [{"type": "charge", "txn_id": "A"}, {"type": "charge", "txn_id": "A"}]
    ok, _ = no_duplicate("txn_id", "charge")({}, {}, actions)
    assert not ok


def test_conserved_inventory():
    ok, _ = conserved("units")({"units": 10}, {"units": 10}, [])
    assert ok


# ---- suite ----------------------------------------------------------------

def _rep(title, ok):
    r = ValidationReport(title)
    r.add(CheckResult("x", ok))
    return r


def test_combine_all_and_k_of_n():
    reps = [_rep("a", True), _rep("b", False), _rep("c", True)]
    assert not combine(reps, "all").passed
    assert combine(reps, "k_of_n", k=2).passed
    with pytest.raises(ValueError):
        combine(reps, "k_of_n")
