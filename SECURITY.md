# Security Policy

## Scope

EpiScope is an academic prototype. The hosted demonstration uses synthetic, precomputed artifacts and is not an operational public-health service.

Please report security issues responsibly. Do not publish exploit details, credentials, personal data, or proof-of-concept material that could expose another person's information.

## Reporting a vulnerability

Use GitHub's **Report a vulnerability** / private vulnerability reporting feature for this repository when it is available. If that feature is not enabled, contact the repository maintainer privately through their GitHub profile:

https://github.com/pritum120753

Please include:
- A concise description and affected component or commit.
- Reproduction steps that use synthetic or non-sensitive data.
- The potential impact and any suggested mitigation.
- Whether the issue is publicly known or actively exploited, if known.

Please do not create a public issue for an unpatched security vulnerability.

## Response expectations

The maintainer will review reports and determine severity, affected versions, and remediation priorities. No fixed response or remediation SLA is currently offered for this academic project. Please allow reasonable time for assessment and coordinated disclosure.

## Security-sensitive project limitations

- Never use real patient data in issues, pull requests, screenshots, or test fixtures.
- Configure a strong, private `EPISCOPE_HASH_SALT` before processing any non-demo data. The repository's demo fallback is not suitable for sensitive data.
- Configure `CORS_ORIGINS` to the intended dashboard origin rather than relying on a permissive wildcard for any sensitive deployment.
- Do not commit `.env` files, tokens, passwords, or private keys.
