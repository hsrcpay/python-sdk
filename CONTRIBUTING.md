# Contributing to hsrcpay (Python)

Thanks for helping improve the HSRCPay Python SDK. Please read the [Code of Conduct](CODE_OF_CONDUCT.md) first.

## Ground rules

- **Tests required.** Bug fixes need a regression test, features need tests.
- **uv for development.** `uv sync` installs the locked toolchain; commit `uv.lock` changes.
- **Generated code.** Everything under `src/` is written by [sdkgen](https://github.com/hsrcpay/sdk-generator) from the
  HSRCPay OpenAPI document and `sdkgen.yaml`; never edit it by hand. A missing feature goes into the generator or the
  spec. The "Regenerate SDK" workflow does this every day.
- **Small dependency tree.** Runtime dependencies are `httpx` and `typing_extensions` only. Ask before adding one.
- **Deterministic tests.** No real network: use `httpx.MockTransport`. `tests/conftest.py` replaces sleep and jitter.
- **Conventional commits**: `feat:`, `fix:`, `docs:`, `test:`, `chore:`, `refactor:`. Breaking changes use `feat!:` or a
  `BREAKING CHANGE:` footer.

## Development

```sh
uv sync
uv run ruff check . && uv run ruff format --check .
uv run mypy
uv run pytest
uv build
HSRCPAY_OPENAPI=openapi.json sdkgen generate   # regenerate src/
```

## Branching and releases

`main` is the only long-lived branch. Open pull requests against `main`.

- Pushes and pull requests run CI only (lint, strict type check, tests on Python 3.10 to 3.13, build). A plain push to
  `main` never publishes.
- Pull request titles must be conventional commits; squash merge uses the title as the commit message and the release
  tooling reads it.
- A release happens only when a maintainer merges the automatically maintained release pull request. Contributors never
  tag or publish. See [docs/releasing.md](docs/releasing.md).

## Pull request process

1. Open an issue first for large changes or new API surface.
2. Fork, create a topic branch from `main`, keep the pull request small and focused.
3. Fill in the pull request template and make sure CI is green.
4. A maintainer review (see `.github/CODEOWNERS`) is required before merge.

## Licensing

This repository is under the [HSRCPAY API Client License](LICENSE). By submitting a contribution you confirm that you
have the right to submit it and that it is provided under the same license.

## Security

Do not open public issues for vulnerabilities. See [SECURITY.md](SECURITY.md).
