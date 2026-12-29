# Concepts

## Why AI systems need a different kind of validation

Conventional software testing assumes that the same input always gives the same output, and that a tester knows the expected output. AI systems break both assumptions:

1. **Non-determinism**: an LLM can give a different answer each time it is called.
2. **The test-oracle problem**: for open-ended tasks there is no single correct answer to compare against.
3. **Silent failures**: an AI agent can report success while the real-world result is wrong.

AI Validation Engineering treats these as engineering problems with measurable acceptance criteria.

## Metamorphic testing (`aivt.metamorphic`)

Instead of checking one output, check a relation between two outputs. If a question is rephrased, the facts in the answer should stay the same. If they change, at least one of the answers is wrong, even though we never needed the "correct" answer.

A metamorphic relation has two parts:
- a **transform** applied to the input (paraphrase, change case, add a polite prefix), and
- a **relation** the outputs must satisfy (same numbers, same label, equal after normalization).

## Statistical oracles (`aivt.oracle`)

Because outputs vary, one run proves little. The oracle runs the system `n` times, counts how many outputs a judge accepts, and makes a decision with a stated confidence.

The decision uses **non-inferiority**: the system passes only if the lower confidence bound of its pass rate is above `required_rate - margin`. This puts the burden of proof on the system. A design that passes whenever a problem is "not detected" tends to accept faulty systems when samples are small; non-inferiority avoids that.

`required_sample_size` tells you how many runs are needed before a decision is meaningful.

## Grounding (`aivt.grounding`)

The answer is split into claims (sentences). Each claim is checked against the source documents. Claims whose numbers or content do not appear in any source are flagged as unsupported, which is a practical signal of hallucination.

## Outcome validation (`aivt.outcome`)

For AI agents that take actions, validate the **resulting state**, not the agent's message. Business rules are written as invariants:

- `field_equals`: a computed field (such as an order total) matches the business rule
- `no_duplicate`: no repeated transaction IDs (double charges, unsafe retries)
- `conserved`: a quantity that must not change (such as total inventory) is unchanged
- `within_bounds`: values stay within allowed limits

If the agent reported success and any invariant fails, the report raises a **silent failure**: the task was completed, but the outcome is wrong.

## Combining results (`aivt.suite`)

`combine(reports, rule="all")` accepts a release only if every validator passes. `rule="k_of_n"` is available, but for safety-relevant systems the strict `all` rule is recommended.
