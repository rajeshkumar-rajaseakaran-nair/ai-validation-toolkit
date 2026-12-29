# Use cases

These are illustrative scenarios showing where each validator applies. They use generic, made-up examples and do not describe any specific company's systems.

## Telecommunications

- **AI support assistant quoting plans and fees.** Metamorphic tests check that rephrased questions ("How much is the unlimited plan?" / "What does the unlimited plan cost?") return the same price. Grounding checks confirm quoted fees appear in the published rate card.
- **Agent that changes a customer's plan.** Outcome invariants check that the new monthly charge matches the plan table, that a one-time fee is charged once, and that the effective date is within allowed bounds.

## Retail and e-commerce

- **Shopping agent applying promotions.** `field_equals` confirms the order total matches the promotion rule; `no_duplicate` catches a discount or charge applied twice after a retry.
- **Product Q&A bot.** Grounding flags answers that invent warranty terms or return windows not present in the policy text.

## Payments and finance

- **Refund or payment agent.** `no_duplicate("txn_id")` detects double refunds; `conserved` checks that money moved between accounts balances to zero.
- **Model-based decisions released to production.** `run_repeated` with `non_inferiority` gives a documented acceptance decision with a stated confidence level.

## Healthcare and public services (information assistants)

- **Policy or benefits assistant.** Grounding checks that eligibility statements are supported by the official source text; consistency checks flag assistants that give different answers to the same question.

## In a delivery pipeline

Run the validators in CI (see `.github/workflows/tests.yml`) on every model, prompt or agent change, and block a release with `combine(reports, rule="all")` when any validator fails.
