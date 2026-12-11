# Releasing (maintainers)

`main` is the only branch. Versions, tags, the changelog and PyPI publishing are automated with
[release-please](https://github.com/googleapis/release-please) and
[PyPI Trusted Publishing](https://docs.pypi.org/trusted-publishers/).

## How it works

1. Merge pull requests into `main` with a conventional-commit title (squash merge uses the PR title as the commit):
   `feat:`, `fix:`, `perf:`, `docs:`, `chore:`, `test:`, `refactor:`.
2. Every push to `main` runs CI. The release workflow then opens or updates one **release pull request** that bumps
   `src/hsrcpay/_version.py` (the line marked `x-release-please-version`) and adds the `CHANGELOG.md` entry.
3. Merge the release pull request when you want to ship. That creates the `vX.Y.Z` tag and the GitHub release. The same
   workflow then lints, type checks and tests the tag, builds the sdist and wheel, checks that the version matches the
   tag, and publishes to PyPI from the `pypi` environment.

Nothing is published from a plain push to `main`, and nobody tags or uploads by hand.

## Version rules

| Commit | Bump |
|---|---|
| `fix:`, `perf:` | patch |
| `feat:` | minor |
| `feat!:` or a `BREAKING CHANGE:` footer | major, or minor while the version is below 1.0.0 |

`docs:`, `chore:`, `test:` and `refactor:` do not trigger a release on their own. Move to 1.0.0 deliberately with a
`Release-As: 1.0.0` commit footer.

## One-time setup

1. **PyPI trusted publisher.** On pypi.org, Account settings, Publishing, add a *pending publisher* (the project is
   created on the first upload):
   - PyPI project name: `hsrcpay`
   - Owner: `hsrcpay`
   - Repository name: `python-sdk`
   - Workflow name: `release.yaml`
   - Environment name: `pypi`
2. **GitHub environment.** Repository settings, Environments, New environment `pypi`. Optionally add required
   reviewers so every upload waits for an approval, and limit deployments to tags `v*`.
3. **Actions may open pull requests.** Organization settings, Actions, General: allow GitHub Actions to create and
   approve pull requests. Without it the release pull request cannot be opened.

No API token is stored: PyPI trusts the workflow through OIDC (`id-token: write` on the publish job only).

## What CI checks

`ruff check`, `ruff format --check`, `mypy --strict`, `pytest` on Python 3.10 to 3.13, `uv build`, and an import of the
built wheel in an isolated environment.
