"""Example: metamorphic and statistical tests for a support chatbot.

The toy chatbot answers plan-price questions. It is non-deterministic, and it
has a hidden bug: when a question contains the word "kindly" it quotes an old
price. No single expected answer is needed to find the bug.

Run:  python examples/chatbot_metamorphic.py
"""

import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from aivt import TEXT_RELATIONS, consistency, run_metamorphic, run_repeated  # noqa: E402

random.seed(7)
PRICES = {"basic": 25, "premium": 60}


def toy_chatbot(question: str) -> str:
    q = question.lower()
    plan = "premium" if "premium" in q else "basic"
    price = PRICES[plan]
    if "kindly" in q:  # BUG: stale price table triggered by wording
        price += 5
    opener = random.choice(["Sure!", "Happy to help.", "Of course."])
    return f"{opener} The {plan} plan is ${price} per month."


if __name__ == "__main__":
    questions = ["What is the price of the basic plan?",
                 "Please show the premium plan price."]
    print(run_metamorphic(toy_chatbot, questions, TEXT_RELATIONS,
                          title="Chatbot metamorphic tests").summary(), "\n")

    print(run_repeated(toy_chatbot, questions[0],
                       judge=lambda out: "$25" in out, n=40,
                       required_rate=0.95, margin=0.05))
    print(consistency(toy_chatbot, questions[0], n=20, min_agreement=0.8,
                      normalize=lambda s: s.split("!")[-1].split(".")[-2]))
