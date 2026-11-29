# Third-party materials and licensing boundaries

This file records known third-party and non-source materials in EpiScope. It is intentionally conservative: the presence of a file in this repository is not proof that the project owns it or can relicense it.

## Project source code

Project-authored source code is licensed under the MIT License in the repository root, subject to the exclusions below.

## D3.js

The dashboard loads D3.js v7 from the official CDN at `https://d3js.org/d3.v7.min.js`; D3.js is not vendored into this repository. D3 is a third-party project with its own license and notices. See the [D3 repository license](https://github.com/d3/d3/blob/main/LICENSE). Users who bundle or redistribute D3 should follow D3's license terms.

## Bangladesh district boundary GeoJSON

The repository contains the same simplified district-boundary GeoJSON under:

- `data/geo/bangladesh_districts_simplified.geojson`
- `site/data/geo/bangladesh_districts_simplified.geojson`

The file's properties include district names and administrative codes, but the repository does not currently record the original publisher, dataset version, download URL, modification history, or license. Its source and redistribution permissions are therefore **unverified**. This data file is excluded from the project's MIT code grant. Do not treat it as MIT-licensed or redistribute it until the project records a verifiable source, applicable license, attribution requirements, and any required notices. If those rights cannot be established, replace it with a suitably licensed source or remove it from the public release and deployed site.

## Academic report and presentation

The following course deliverables are not part of the MIT code grant unless their authors separately document that they have rights to license all included content:

- `docs/EpiScope_IEEE_Final_Report.pdf`
- `docs/EpiScope_Presentation.pptx`

They may contain third-party figures, course materials, or other content subject to separate terms. Do not reuse or redistribute their embedded third-party materials without permission or a documented license. The project team should confirm whether these files should remain in the public repository; otherwise remove them from the public release.

## Synthetic analytics artifacts

The JSON artifacts under `data/analytics/` are generated demonstration outputs and are documented as synthetic. They are not observed or official health statistics. They are not automatically covered by the MIT code license. Do not replace them with real patient-level or confidential health information. Any separate data license should be chosen and documented by the data rights holder.

## Python dependencies

Packages listed in `requirements*.txt` are third-party software and remain under their respective upstream licenses. Their licenses are not replaced by the EpiScope MIT License. Consult each package's upstream project and distribution metadata before redistributing a combined/bundled application.

## Before a public release

1. Establish the GeoJSON source and license, or replace/remove the file and its deployed copy.
2. Confirm the report and presentation rights, or remove them from the public release.
3. Review all current files and Git history for secrets, credentials, private URLs, and real or confidential health data.
4. Keep synthetic-data disclaimers visible in the README, API, and dashboard.
