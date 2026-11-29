# PDF copyright and attribution review

**Reviewed file:** `docs/EpiScope_IEEE_Final_Report.pdf`  
**Scope:** visual and text review of the six-page PDF supplied for this review.

## Findings

1. **Bangladesh district map (Figure 2, page 4).** The map uses the Bangladesh ADM2 district boundaries. The matching geoBoundaries metadata record is `BGD-ADM2-16705992` (2020; 64 units), identifies Bangladesh Bureau of Statistics (BBS) and OCHA ROAP as underlying sources, and states CC BY 3.0 IGO. The original supplied PDF did not display a clear credit beside the map. A separate revised PDF copy has been prepared with a map credit, the CC BY 3.0 IGO license URL, and a bibliography entry. That revised PDF is not yet committed to this repository.
2. **Other figures.** Figure 1 is an architecture diagram. Figures 3-6 are district ranking, synthetic weekly disease trend, schematic seasonality, and illustrative allocation outputs. They appear to be project-created outputs; the authors must confirm authorship and permission to publish them.
3. **EARS source.** The original report described an EARS-style baseline without citing the EARS paper in its bibliography. The revised review copy adds Hutwagner et al. (2003). This is an attribution improvement, not a rights clearance.
4. **Other references.** The report lists references for Apache Spark, D3, Farrington et al., Page, and Apache Parquet. The review did not identify reproduced third-party photographs or logos.

## Source and license record for Figure 2

- Dataset: geoBoundaries gbOpen Bangladesh ADM2
- Boundary ID: `BGD-ADM2-16705992`
- Represented year: 2020
- Administrative units: 64
- Underlying sources in metadata: Bangladesh Bureau of Statistics (BBS), OCHA ROAP
- License in the specific metadata record: CC BY 3.0 IGO
- Metadata and data link: https://www.geoboundaries.org/api/current/gbOpen/BGD/ADM2/
- License text: https://creativecommons.org/licenses/by/3.0/igo/

CC BY 3.0 IGO requires appropriate credit, a link to the license, and an indication of changes when creating a derivative. The revised copy identifies the map as simplified for EpiScope.

## Remaining permissions that must be confirmed by the project team

- Written permission from all three report co-authors to post and redistribute the report publicly.
- Confirmation that Premier University and the CSE 4345 course do not impose ownership, confidentiality, or redistribution restrictions on the report.
- Confirmation that the architecture diagram and dashboard screenshots/charts were created by the project team or separately cleared for public redistribution.
- Confirmation that "Sajid Bin Kamal" in the report is the same rights holder identified as "Mohammad Sajid Bin Kamal" in the repository MIT notice.

## Scope limitation

This review checks the visible six-page document and known map-data provenance. It is not a legal opinion, does not prove the authors' ownership of every element, and cannot substitute for written permission from the authors, university, or third-party rights holders. The PDF must not be treated as MIT-licensed merely because the source-code repository is MIT-licensed.
