"""Example: catch a "task completed, outcome wrong" failure in an AI agent.

A toy order agent applies a 10% discount code. It reports success every time,
but a bug applies the discount twice when the customer retries. Checking the
agent's message would pass; checking the business outcome fails.

Run:  python examples/order_agent_outcome.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from aivt import field_equals, no_duplicate, validate_outcome, within_bounds  # noqa: E402

PRICES = {"SKU-1": 20.00, "SKU-2": 5.50}


def toy_agent(cart, code=None, retry=False):
    """Returns (final_state, actions, reported_success). Contains a retry bug."""
    subtotal = sum(PRICES[s] * q for s, q in cart.items())
    total = subtotal * 0.9 if code == "SAVE10" else subtotal
    actions = [{"type": "charge", "txn_id": "T-100", "amount": total}]
    if retry:  # BUG: discount applied again and a second charge recorded
        total = total * 0.9
        actions.append({"type": "charge", "txn_id": "T-100", "amount": total})
    state = {"cart": cart, "code": code, "subtotal": subtotal, "total": round(total, 2)}
    return state, actions, True


def expected_total(state):
    rate = 0.9 if state.get("code") == "SAVE10" else 1.0
    return round(state["subtotal"] * rate, 2)


INVARIANTS = [
    field_equals("total", expected_total),
    no_duplicate("txn_id", action_type="charge"),
    within_bounds("total", low=0),
]

if __name__ == "__main__":
    cart = {"SKU-1": 2, "SKU-2": 1}
    for retry in (False, True):
        state, actions, ok = toy_agent(cart, code="SAVE10", retry=retry)
        report = validate_outcome({}, state, actions, INVARIANTS, ok,
                                  title=f"Order agent (retry={retry})")
        print(report.summary(), "\n")
