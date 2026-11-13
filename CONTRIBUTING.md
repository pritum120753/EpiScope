# Contributing to EpiScope

Thank you for your interest in improving EpiScope. Contributions should keep the project reproducible, privacy-conscious, and explicit about the limitations of its synthetic-data academic prototype.

## Before you start

1. Read the project overview and limitations in [README.md](README.md).
2. Review the [architecture](docs/architecture.md) and [requirement traceability](docs/requirement-traceability.md) documents.
3. Check existing issues and pull requests before starting duplicate work.
4. For a substantial change, open an issue first to discuss the scope and proposed approach.

## Development environment

The project uses Python 3.10 or 3.11. The Spark pipeline requires Java 11 or 17.

```bash
python -m venv .venv
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
# macOS / Linux
source .venv/bin/activate

python -m pip install -r requirements.txt
python -m pip install -r requirements-web.txt
```

## Run checks

Run the automated test suite before submitting a change:

```bash
python -m pytest -q
```

For changes to the FastAPI application, run it locally and verify the health and status endpoints:

```bash
uvicorn app:app --reload
```

Then check `/health`, `/api/v1/status`, and the relevant API route. Changes to Spark processing should also be tested with a small synthetic input before attempting a large-scale run.

## Pull request guidelines

- Use a focused branch and keep each pull request limited to one logical change.
- Explain the problem, the approach, and any trade-offs in the pull request description.
- Add or update tests for changed behavior.
- Update the README or documentation when setup, behavior, data assumptions, or limitations change.
- Include reproducible commands and actual test results. Do not claim tests or benchmarks that were not run.
- Keep generated datasets, credentials, local environments, and temporary outputs out of commits.
- Do not commit API keys, passwords, private keys, production credentials, or real patient-level data.
- Preserve the project's synthetic-data disclaimer and do not describe prototype analytics as validated operational tools.

## Data, privacy, and safety

EpiScope currently documents itself as an academic prototype using synthetic demonstration data. Do not introduce real health or patient data into this repository. Any future proposal involving sensitive or real-world data must be reviewed for lawful authorization, privacy, security, retention, access control, and disclosure risks before implementation.

Hashing or pseudonymization alone does not guarantee anonymity. Do not weaken existing privacy protections or remove synthetic-data notices without an explicit, reviewed reason.

## Commit messages

Use clear, imperative commit messages, for example:

- `Add API endpoint tests`
- `Document pipeline batch recovery behavior`
- `Fix district normalization in synthetic generator`

## Review and merge

A maintainer reviews contributions before merging. Automated checks must pass, and documentation and tests should be updated where applicable. Avoid force-pushing shared branches; coordinate history rewrites with the repository maintainer.
