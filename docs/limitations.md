# Known limitations

Being clear about limits is part of validation engineering.

- **Metamorphic relations only find faults they can trigger.** A paraphrase relation detects wording-sensitive bugs only when the transformed input actually changes the relevant wording. Use several relations.
- **The default grounding verifier is shallow.** It relies on word overlap and exact numbers. It can miss paraphrased hallucinations and can flag correct answers that use very different wording. Plug in an entailment verifier for higher accuracy.
- **Statistical checks need enough runs.** Non-inferiority is deliberately cautious: with small samples it may reject a system that truly meets the requirement. Plan sample sizes with `required_sample_size()`.
- **Judges and invariants are only as good as the rules you write.** The toolkit enforces the business rules you encode; it does not discover missing rules.
- **Benchmark results are synthetic.** `benchmarks/fault_injection.py` uses faults inside each validator's scope, so its near-perfect scores show the validators work as specified, not how they perform on real AI systems.
- **Text-focused.** Version 0.1 targets text inputs and structured agent state; images, audio and code generation are not yet covered.
