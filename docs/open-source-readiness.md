# Open-source release readiness

## Current release posture

EpiScope is an academic prototype that uses synthetic encounter data. It is not an official public-health service, clinical tool, or validated operational decision system.

The project-authored source code is licensed under MIT. Third-party data and libraries retain their own terms; see [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).

## Verified and completed in the current release-preparation branch

- [x] **GeoJSON source record and attribution:** the two repository copies contain 64 district features and the `ADM2_EN` / `ADM2_PCODE` attributes. These align with the official geoBoundaries gbOpen BGD ADM2 metadata: boundary ID `BGD-ADM2-16705992`, underlying sources BBS/OCHA ROAP, boundary year 2020, and CC BY 3.0 IGO. The data credit has been added to the notices and dashboard. A byte-for-byte checksum comparison to the upstream file was not possible in this environment, so no exact geometry identity is claimed.
- [x] **Course deliverables removed from current tree:** `docs/EpiScope_IEEE_Final_Report.pdf` and `docs/EpiScope_Presentation.pptx` are deleted in this branch because public redistribution rights for embedded third-party material were not evidenced.
- [x] **Full-history secret scan:** Gitleaks 8.30.1 ran against all fetched refs using `gitleaks git --log-opts="--all"` after a full-history checkout. On commit `b2aba4ba6b13d9541ac290b3ab641ff70d75f9dd`, it scanned 155 commits (about 1.90 MB) and the current working tree (about 1.23 MB); both scans reported `no leaks found`. This checks secret-like patterns, not all PHI/PII.
- [x] **Current branch-tip inventory reviewed:** 20 existing branch tips were inspected. No raw CSV, Parquet, Excel, database, or credential-file artifacts were found by filename extension at those tips. Both course deliverables were present at all 20 branch tips before this cleanup change. This filename inventory is not a substitute for scanning file contents or every historical blob for personal/health data.

## Mandatory blockers before changing repository visibility to Public

- [ ] **Rewrite all Git history and refs:** remove both course deliverables from every branch and tag history. The current repository has 20 branches, and all 20 branch tips contained the PDF and PPTX before this change. Deleting them from the current branch alone does not remove historical copies. Follow [HISTORY_PURGE_REQUIRED.md](HISTORY_PURGE_REQUIRED.md). The main branch is protected, and this connected GitHub workflow cannot safely force-push or rewrite all refs.
- [x] **Full-history secret scan:** the run above reported no leaks across the fetched history and current tree. Re-run it after the all-refs history rewrite and before public visibility; also rotate any credentials known to have been exposed in the past.
- [ ] **Personal/health-data review:** Gitleaks detects secrets, not all patient or personal information. Review any historical datasets, binary documents, logs, screenshots, and attachments for PHI/PII. Do not rely on filename checks alone.
- [ ] **Contributor sign-off:** the collaborators should confirm their consent to public release and attribution. The MIT license is already in the current main branch, but the owner should preserve a record of consent.

## CI evidence

PR #29 and its merge commit passed Ruff, Python compileall, and 36 pytest tests. The Cloudflare Pages check passed on the earlier PR snapshot. This is not a full Spark-scale integration or performance validation. This release-cleanup PR must pass its own checks and the new Gitleaks scan before the release review is complete.

## Scientific and engineering scope

The requirement matrix in [requirement-traceability.md](requirement-traceability.md) remains the authority for assignment scope. Several requirements are marked Partial or Not implemented. Do not claim that streaming ingestion, verified official population denominators, validated epidemiological models, complete rolling-origin evaluation, MILP optimization, role-based access, or operational readiness are complete unless implemented and evidenced.

## Claude for Open Source application

Anthropic's published program provides six months of Claude Ultra to approved applicants. It lists Maintainer/Contributor criteria (for example, 500 dependent repositories, 100 dependent packages, 200,000 monthly package downloads, 100 merged PRs into repositories the applicant does not own, 20 unique external merged-PR contributors, or an OpenSSF criticality score of at least 0.4). It also allows a discretionary Ecosystem Impact application.

All applicants must also have a GitHub account in good standing at least two years old, public open-source activity in the previous 90 days, and maintain or contribute to an OSI-approved-licensed project. Meeting criteria does not guarantee approval. Review the current [official program page](https://claude.com/contact-sales/claude-for-oss) and [terms](https://www.anthropic.com/claude-for-oss-terms) at the time of application.

Do not claim numerical thresholds without evidence from GitHub, package registries, or OpenSSF. A newly public EpiScope repository does not itself establish 20 external contributors, 100 merged external PRs, large downstream dependency counts, or high package downloads. Apply under the discretionary Ecosystem Impact track only with a truthful account of demonstrated use and significance.
