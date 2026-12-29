# Contributing

Thank you for your interest in improving the AI Validation Toolkit.

## Ways to help

- Report a bug or a confusing result by opening an issue
- Suggest a new metamorphic relation, invariant or verifier
- Add an example from your domain (telecom, retail, finance, healthcare)
- Improve the documentation

## Development setup

```bash
git clone https://github.com/rajeshkumar-rajaseakaran-nair/ai-validation-toolkit.git
cd ai-validation-toolkit
pip install -e ".[dev]"
pytest
```

## Guidelines

- Keep the core free of required dependencies
- Add a test for every new check
- Do not include proprietary code or real customer data in examples
- Keep pull requests small and focused

By contributing, you agree that your contributions are licensed under the MIT License.
