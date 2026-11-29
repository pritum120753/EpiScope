# Third-party materials and licensing boundaries

This file records known third-party and non-source materials in EpiScope. The root MIT License applies only to project-authored source code. It does not replace third-party data, library, or asset licenses.

## Bangladesh district-boundary GeoJSON (ADM2)

The repository contains the same 64-feature simplified district-boundary GeoJSON at:

- `data/geo/bangladesh_districts_simplified.geojson`
- `site/data/geo/bangladesh_districts_simplified.geojson`

The two files have the same Git blob at the time of this release-preparation change. Their feature properties are `ADM2_EN` and `ADM2_PCODE`.

**Source record and attribution**

- Dataset: geoBoundaries gbOpen, Bangladesh ADM2 (districts)
- geoBoundaries boundary ID: `BGD-ADM2-16705992`
- Underlying source listed by geoBoundaries: Bangladesh Bureau of Statistics (BBS), OCHA ROAP
- Boundary year represented: 2020
- Administrative units: 64
- Source license in the official metadata: Creative Commons Attribution 3.0 Intergovernmental Organisations (CC BY 3.0 IGO)
- Official metadata endpoint: https://www.geoboundaries.org/api/current/gbOpen/BGD/ADM2/
- Official simplified GeoJSON URL listed by that metadata: https://www.geoboundaries.org/data/snapshots/1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc/gbOpen/BGD/ADM2/geoBoundaries-BGD-ADM2_simplified.geojson
- Original-source URL listed in the metadata: https://data.humdata.org/dataset/administrative-boundaries-of-bangladesh-as-of-2015
- License text: https://creativecommons.org/licenses/by/3.0/igo/

**Required attribution**

> Boundaries © geoBoundaries (www.geoboundaries.org), Bangladesh ADM2; underlying sources: Bangladesh Bureau of Statistics (BBS) and OCHA ROAP. Licensed under Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO). The EpiScope project uses a simplified 64-district GeoJSON representation and retains the ADM2_EN and ADM2_PCODE attributes. No endorsement by geoBoundaries, BBS, or OCHA is implied.

The repository copy's 64-feature count and ADM2 attribute schema align with the official geoBoundaries BGD ADM2 metadata and the BBS district layer schema. A byte-for-byte comparison against the upstream GeoJSON could not be completed in this environment; therefore this notice does **not** claim an exact geometry hash match. Keep the attribution with both the repository data and deployed dashboard. If the team later replaces the file with a newly downloaded upstream version, record the upstream release/snapshot and checksum, and describe any simplification or field changes.

## D3.js

The dashboard loads D3.js v7 from the official CDN at `https://d3js.org/d3.v7.min.js`; D3.js is not vendored into this repository. D3 has its own upstream license and notices. See the [D3 repository license](https://github.com/d3/d3/blob/main/LICENSE). Users who bundle or redistribute D3 should follow D3's license terms.

## Academic report and presentation (removed from current tree)

The following course deliverables have been removed from the current source tree because the repository did not contain evidence clearing every embedded image, figure, course material, or other third-party component for public redistribution:

- `docs/EpiScope_IEEE_Final_Report.pdf`
- `docs/EpiScope_Presentation.pptx`

They are not covered by the MIT license and must not be re-added to a public release unless all required rights and attributions are documented. **Important:** the same binaries remain reachable through older Git commits and multiple existing branches. The all-refs history purge in [HISTORY_PURGE_REQUIRED.md](docs/HISTORY_PURGE_REQUIRED.md) is mandatory before repository visibility can safely change to Public.

## Synthetic analytics artifacts

The JSON artifacts under `data/analytics/` are generated demonstration outputs and are documented as synthetic. They are not observed or official health statistics and are not automatically covered by the MIT code license. Do not replace them with real patient-level or confidential health information. Any separate data license should be chosen and documented by the data rights holder.

## Python dependencies

Packages listed in `requirements*.txt` are third-party software and remain under their respective upstream licenses. Their licenses are not replaced by the EpiScope MIT License. Consult each package's upstream project and distribution metadata before redistributing a combined/bundled application.
