# Contributing

Thanks for your interest in `lcaa-bench`.

## Principles

- Keep v0.1 narrow, reproducible, and source-backed.
- Prefer tests and example contracts before adding new runtime surface.
- Separate benchmark artifacts from private company strategy.
- Do not add speculative claims or fabricated baseline numbers.

## Development

```bash
uv venv --python 3.11 .venv
.venv/bin/python -m pip install -e .[dev]
make test
```

## Pull Request Expectations

- Include tests for new behavior.
- Keep public docs accurate and cited where they make factual research claims.
- If you add a new domain, include:
  - one environment
  - one example contract
  - one runnable example
  - one benchmark scenario
  - tests for parser, evaluator, and environment behavior

## Out Of Scope For v0.1

- Full-fidelity spacecraft simulation
- Executable fusion control benchmark
- Real RL training infrastructure
- Company CRM, YC application assets, or private partner notes
