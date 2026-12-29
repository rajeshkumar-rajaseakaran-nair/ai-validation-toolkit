"""Example: detect unsupported claims (hallucinations) in a RAG answer.

Run:  python examples/hallucination_check.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from aivt import check_grounding  # noqa: E402

SOURCES = [
    "Refunds are available within 30 days of purchase with a receipt.",
    "Store credit is offered for returns between 31 and 60 days.",
]

GOOD = ("Refunds are available within 30 days of purchase with a receipt. "
        "Store credit is offered for returns between 31 and 60 days.")
BAD = ("Refunds are available within 90 days of purchase. "
       "Opened electronics get a free replacement warranty.")

if __name__ == "__main__":
    print(check_grounding(GOOD, SOURCES, title="Grounded answer").summary(), "\n")
    print(check_grounding(BAD, SOURCES, title="Hallucinated answer").summary())
