# Contributing to iPilot

iPilot is a research artifact accepting focused contributions in four areas. Other contributions are welcome but may be lower priority for review.

## In-scope contributions

**New connectivity scenarios.** Annotated traces with the schema documented in `data/traces/README.md`. Open a PR with the trace, a calibration report, and a one-page note describing the collection method.

**New policies.** Implement the `Policy` interface in `policies/`. The PR must include unit tests demonstrating policy behavior on a synthetic scenario and a result against the four baselines on `subway_morning`.

**New device profiles.** Add a `DeviceProfile` instance with calibration source and residual-error documentation. Numbers must come from a public benchmark or measured telemetry; analytical estimates are not accepted without an explicit caveat in the profile docstring.

**New pressures.** Add a virtual queue to `FourPressurePolicy` plus a feasibility check on the relevant actions. The PR must include a docstring change explaining the pressure and a unit test exercising the feasibility logic.

## Code quality

- Type hints required on all public APIs (mypy strict mode).
- Ruff must pass with the project configuration.
- Public functions need NumPy-style docstrings.
- Test coverage for new modules must exceed 80 percent.

## Development workflow

```
make dev          # install dev dependencies
make test         # run tests with coverage
make lint         # run ruff
make typecheck    # run mypy
```

PRs that fail any of the above will be sent back for fixes before review.

## Out-of-scope

- Production hardening (logging, retries, configuration management beyond YAML).
- Web UI or visualization beyond the paper's matplotlib figures.
- Real-time inference. iPilot is a simulator; real-silicon work belongs in the MLX-backend extension described in the README.
