# AI Validation Toolkit (aivt)

![tests](https://github.com/rajeshkumar-rajaseakaran-nair/ai-validation-toolkit/actions/workflows/tests.yml/badge.svg)

**Open-source checks for AI systems that pass conventional tests but still produce wrong results.**

Large language models (LLMs) and AI agents are non-deterministic: the same input can give a different output each time, and there is often no single "expected answer" to compare against. Traditional pass/fail testing breaks down. An AI agent can even report *"task completed"* while the business outcome is wrong: a wrong price, a duplicate charge, a missing discount.

`aivt` gives engineering and QA teams four practical, lightweight validators for these problems:

| Module | Problem it addresses | What it checks |
|---|---|---|
| `aivt.metamorphic` | No single correct answer (the test-oracle problem) | Relations between outputs, e.g. rephrasing a question must not change the facts in the answer |
| `aivt.oracle` | Non-deterministic outputs | Repeated runs with a statistical decision (non-inferiority with confidence bounds), plus answer consistency |
| `aivt.grounding` | Hallucinations | Every claim in an answer is supported by the source documents |
| `aivt.outcome` | "Task completed, outcome wrong" | Business invariants on the agent's resulting state: correct totals, no duplicate transactions, values within bounds |

`aivt.suite` combines the results into one release decision.

The toolkit has **no required dependencies** (pure Python 3.9+), needs **no API keys**, and works with any AI system you can call from Python.

---

## Install

```bash
git clone https://github.com/rajeshkumar-rajaseakaran-nair/ai-validation-toolkit.git
cd ai-validation-toolkit
pip install -e .
```

## Quick start

### 1. Catch a "task completed, outcome wrong" failure

```python
from aivt import validate_outcome, field_equals, no_duplicate

after = {"subtotal": 45.50, "total": 36.86}          # state after the agent ran
actions = [{"type": "charge", "txn_id": "T-100"},
           {"type": "charge", "txn_id": "T-100"}]    # the agent retried

report = validate_outcome(
    before={}, after=after, actions=actions,
    invariants=[
        field_equals("total", lambda s: round(s["subtotal"] * 0.9, 2)),  # 10% discount
        no_duplicate("txn_id", action_type="charge"),
    ],
    agent_reported_success=True,
)
print(report.summary())
```

```
== Outcome validation ==
3 checks, 3 failed (pass rate 0%)
  [FAIL] total-correct: total=36.86, expected 40.95
  [FAIL] no-duplicate-txn_id: duplicates: ['T-100']
  [FAIL] no-silent-failure: agent reported success but the business outcome is wrong
```

### 2. Metamorphic testing of a chatbot

```python
from aivt import run_metamorphic, TEXT_RELATIONS

report = run_metamorphic(my_chatbot, ["What is the price of the basic plan?"], TEXT_RELATIONS)
print(report.summary())
```

### 3. Statistical acceptance of a non-deterministic system

```python
from aivt import run_repeated, required_sample_size

# How many runs do I need before the decision means something?
print(required_sample_size(expected_rate=0.99, required_rate=0.95, margin=0.02))

result = run_repeated(my_llm, "Summarise the refund policy",
                      judge=lambda out: "30 days" in out,
                      n=60, required_rate=0.95, margin=0.05)
print(result)
```

A system is accepted only when the evidence shows it meets the requirement. "We did not detect a problem in 10 runs" is not treated as a pass.

### 4. Hallucination (grounding) check

```python
from aivt import check_grounding

report = check_grounding(answer, sources=[policy_text])
print(report.summary())
```

The default verifier is simple and transparent (word overlap plus exact number matching). Plug in a stronger verifier, such as an entailment model, with `check_grounding(answer, sources, verifier=my_verifier)`.

---

## Examples

```bash
python examples/order_agent_outcome.py    # AI agent with a retry bug
python examples/chatbot_metamorphic.py    # wording-sensitive chatbot bug
python examples/hallucination_check.py    # grounded vs hallucinated answer
```

## Run the tests

```bash
pip install pytest
pytest
```

Tests also run automatically on every change through GitHub Actions.

## Benchmark

```bash
python benchmarks/fault_injection.py
```

Injects synthetic faults (wrong totals, duplicate charges, wording-sensitive bugs, altered facts, under-performing systems) and measures detection and false-alarm rates. Results are written to [results/benchmark_results.md](results/benchmark_results.md). The data is synthetic and reproducible; see [docs/limitations.md](docs/limitations.md) for how to read it.

## Where this helps

- **Telecommunications**: AI assistants that quote plans, eligibility or billing amounts
- **Retail and e-commerce**: AI agents that apply prices, promotions and refunds
- **Payments and finance**: duplicate charges and unsafe retries by automated agents
- **Any RAG system**: answers that must stay faithful to source documents

## Documentation

- [Concepts](docs/concepts.md): the ideas behind each validator
- [Architecture](docs/architecture.md): how the pieces fit together
- [Use cases](docs/use_cases.md): telecom, retail, payments and public-service scenarios
- [Roadmap](docs/roadmap.md): planned features
- [Known limitations](docs/limitations.md)

Contributions are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). To report a security issue, see [SECURITY.md](SECURITY.md).

## Citation

If you use this toolkit in research, please cite it using the metadata in [CITATION.cff](CITATION.cff).

## License

MIT License. See [LICENSE](LICENSE).

## Author

Rajeshkumar Rajaseakaran Nair, Independent Researcher, AI Validation Engineering
ORCID: [0009-0008-8407-3659](https://orcid.org/0009-0008-8407-3659)

This is an independent personal project. It is not affiliated with, sponsored by, or endorsed by any employer or client.
