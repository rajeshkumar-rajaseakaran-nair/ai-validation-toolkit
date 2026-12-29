# Architecture

The toolkit is a small library of independent validators that share one result format.

```
                 your AI system (any Python callable)
                               |
       +-----------+-----------+-----------+-----------+
       |           |           |           |
  metamorphic    oracle    grounding    outcome
  (relations)  (repeated  (claims vs  (invariants on
               runs +      sources)    agent state)
               statistics)
       |           |           |           |
       +-----------+-----+-----+-----------+
                         |
              CheckResult / ValidationReport   (core.py)
                         |
                  suite.combine()  ->  release decision
```

## Design principles

1. **System-agnostic.** A system under test is any Python callable. No vendor SDK, model or API key is required, so the same checks work for hosted LLMs, local models, rule engines or AI agents.
2. **No required dependencies.** The core is pure Python, which keeps it easy to adopt inside regulated or offline environments.
3. **Pluggable judgement.** Transforms, relations, judges, verifiers and invariants are plain functions, so teams can add domain rules without changing the library.
4. **Explicit acceptance criteria.** Statistical decisions state their confidence level and margin; outcome checks state which business rule failed.
5. **One result format.** Every check returns a `CheckResult` with evidence, so results can be printed, saved as JSON (`ValidationReport.to_dict()`), or fed into CI.

## Modules

| Module | Main entry points |
|---|---|
| `core.py` | `CheckResult`, `ValidationReport` |
| `metamorphic.py` | `MetamorphicRelation`, `run_metamorphic`, built-in transforms and relations |
| `oracle.py` | `non_inferiority`, `run_repeated`, `consistency`, `required_sample_size`, `wilson_interval` |
| `grounding.py` | `check_grounding`, `split_claims`, `overlap_verifier` |
| `outcome.py` | `validate_outcome`, `field_equals`, `no_duplicate`, `conserved`, `within_bounds` |
| `suite.py` | `combine` |
