# Contributing to EpiScope

Thank you for considering a contribution to EpiScope. This project is an academic prototype for exploring synthetic disease-surveillance data, batch analytics, and visualization in a Bangladesh-focused context.

## Before you contribute

- Read the [README](README.md), [architecture notes](docs/architecture.md), and [data limitations](README.md#data-privacy-and-limitations).
- Keep the project's academic and synthetic-data scope clear. Do not submit real patient data, personal information, credentials, or other sensitive records.
- For major changes, open an issue first so the proposed approach can be discussed.

## Development setup

Use Python 3.11 for the documented development environment. The Spark pipeline also requires a compatible Java installation (Java 11 or 17 is documented).

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

For API development:

```bash
python -m pip install -r requirements-web.txt
```

## Branch and pull-request workflow

1. Create a focused branch from `main`, for example `feat/short-description` or `fix/short-description`.
2. Keep each change small and explain why it is needed.
3. Add or update tests and documentation when behavior changes.
4. Run the relevant checks locally.
5. Open a pull request against `main`; describe the change, evidence, limitations, and any follow-up work.
6. Do not force-push shared branches or rewrite published release tags without maintainer approval.

## Checks

Run the existing test suite:

```bash
python -m pytest -q
```

For pipeline changes, also run a small synthetic end-to-end batch where the local Java/Spark environment is available. Record the command, input size, output counts, and any known limitations. Do not claim a test or benchmark passed unless it was actually run.

## Data, privacy, and scientific claims

- Use synthetic or properly licensed and authorized data only.
- Never commit secrets, API keys, access tokens, patient identifiers, or private datasets.
- Treat hashing as pseudonymization, not proof of anonymity.
- Keep the synthetic-data and non-operational disclaimers visible.
- Label simplified alerting, forecasting, and allocation methods as prototypes unless they have been independently validated.
- Do not describe the system as a production public-health service.

## Pull-request expectations

A good pull request should include:
- A clear problem statement and proposed solution.
- The files or components affected.
- Tests executed and their results.
- Screenshots for user-interface changes, where useful.
- Data, privacy, security, or model limitations introduced by the change.
