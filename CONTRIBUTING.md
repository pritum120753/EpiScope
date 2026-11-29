# Contributing to EpiScope

Thank you for your interest in improving EpiScope. Contributions should keep the project reproducible, privacy-conscious, and explicit about the limitations of its synthetic-data academic prototype.

## Before you start

1. Read the project overview and limitations in [README.md](README.md).
2. Review the [architecture](docs/architecture.md) and [requirement traceability](docs/requirement-traceability.md) documents.
3. Check existing issues and pull requests before starting duplicate work.
4. For a substantial change, open an issue first to discuss the scope and proposed approach.

## Development environment

Use the Python version pinned in `.python-version` (currently Python 3.11.18). The Spark pipeline requires Java 11 or 17.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

python -m pip install -r requirements-dev.txt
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
- Use a concise, specific pull request title that follows the commit-message convention below.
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

Use the Conventional Commits format:

```text
<type>(optional-scope): <imperative summary>
```

Choose a type that describes the change:

- `feat`: add or change user-facing functionality.
- `fix`: correct a defect.
- `docs`: change documentation.
- `test`: add or update tests.
- `ci`: change continuous-integration workflows.
- `build`: change dependencies or build configuration.
- `security`: make a security-related change.
- `deploy`: change deployment configuration.
- `refactor`: restructure code without changing behavior.
- `perf`: improve performance.
- `chore`: perform maintenance that does not fit another type.

Examples for EpiScope:

- `feat(api): add the weekly trend endpoint`
- `fix(pipeline): quarantine rows with null data-quality results`
- `test(spark): cover the Bronze-to-Gold pipeline`
- `ci: run Ruff, compileall, and pytest`
- `security: audit pinned Python dependencies`
- `deploy: support HEAD health checks on Render`
- `docs: clarify synthetic demo data limitations`

Keep the summary specific, use the imperative mood, and aim for 72 characters or fewer. Avoid vague titles such as `Update README.md`, repeated generic titles, and messages that describe only a filename. Add a commit body when reviewers need more context about the reason, implementation, or validation.

For squash merges, use the same format in the pull request title so the resulting commit message remains descriptive.

## Review and merge

A maintainer reviews contributions before merging. Automated checks must pass, and documentation and tests should be updated where applicable. Avoid force-pushing shared branches; coordinate history rewrites with the repository maintainer.
