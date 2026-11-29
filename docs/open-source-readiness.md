# Open-source release readiness

## Current release posture

EpiScope is an academic prototype that uses synthetic encounter data. It is not an official public-health service, clinical tool, or validated operational decision system.

The project-authored source code is licensed under MIT. The MIT license is deliberately scoped to source code; see [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) for exclusions and unresolved third-party materials.

## Required before making the repository public

- [ ] **GeoJSON provenance:** identify the source, version, download location, modifications, license, and required attribution for both copies of the district boundary file. If this cannot be verified, replace it with clearly licensed data or remove it from the repository and deployed site.
- [ ] **Academic deliverables:** confirm all authors' rights to the PDF and PPTX and clear any embedded third-party images/figures/course material; otherwise remove them from the public release.
- [ ] **History and secret review:** review the entire Git history, including deleted files, for credentials, API keys, private URLs, real patient data, or confidential material. Current `.gitignore` rules do not remove previously committed content.
- [ ] **Maintainer sign-off:** confirm the named collaborators agree to the public release and the scoped MIT license. Preserve correct attribution.
- [ ] **Public visibility:** after the checks above, the repository owner must change repository visibility to Public in GitHub Settings → General → Danger Zone → Change visibility. The connected GitHub actions available to this workspace can read and edit repository files and pull requests, but do not expose a repository-visibility setting action.
- [ ] **Post-publication verification:** confirm the public repository page, LICENSE detection, CI, deployment, README links, and issue/PR templates after the visibility change.

## CI evidence

The allocation helper change in PR #29 previously passed the repository CI checks: Ruff, Python compileall, and 36 pytest tests; the Cloudflare Pages check also passed. This is evidence for that branch snapshot only, not a full Spark-scale integration or performance validation. Rerun checks after any release changes and do not report a check as passing unless GitHub Actions shows it passed for the final commit.

## Scientific and engineering scope

The requirement matrix in [requirement-traceability.md](requirement-traceability.md) remains the authority for assignment scope. Several requirements are marked Partial or Not implemented. Do not claim that streaming ingestion, verified official population denominators, validated epidemiological models, complete rolling-origin evaluation, MILP optimization, role-based access, or operational readiness are complete unless implemented and evidenced.

## Claude for Open Source application

Anthropic's published program currently provides six months of Claude Ultra to approved applicants. It lists Maintainer/Contributor criteria (for example, 500 dependent repositories, 100 dependent packages, 200,000 monthly package downloads, 100 merged PRs into repositories the applicant does not own, 20 unique external merged-PR contributors, or an OpenSSF criticality score of at least 0.4). It also allows a discretionary Ecosystem Impact application.

All applicants must also have a GitHub account in good standing at least two years old, public open-source activity in the previous 90 days, and maintain or contribute to an OSI-approved-licensed project. Meeting criteria does not guarantee approval. Review the current [official program page](https://claude.com/contact-sales/claude-for-oss) and [terms](https://www.anthropic.com/claude-for-oss-terms) at the time of application.

Do not claim numerical thresholds without evidence from GitHub, package registries, or OpenSSF. A newly public EpiScope repository does not itself establish 20 external contributors, 100 merged external PRs, large downstream dependency counts, or high package downloads. Apply under the discretionary Ecosystem Impact track only with a truthful account of demonstrated use and significance.
