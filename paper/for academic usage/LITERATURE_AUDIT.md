# Literature audit — expanded SSDBM 2027 manuscript

## Counts

- Baseline BibTeX records reconstructed before this pass: 151.
- Baseline records cited in the manuscript: 49.
- New candidates identified and independently verified: 45.
- New references actually cited: 45.
- Current BibTeX records: 196.
- Final compiled bibliography items: 94 intended citations.
- Current uncited source-database records: 102 (retained in the database for possible future use, not emitted in the manuscript).
- Page-limit verification: 12 pages in the final ACM PDF; SSDBM 2027 maximum is 12 pages including references.

## Duplicate and metadata audit

The previous source database contained two uncited records with the same title, venue, year, volume, issue, and pages: `temporal_jensen1998` and `temporal_bitemporal1998`, both titled “The consensus glossary of temporal database concepts.” They are not cited in the manuscript and therefore neither enters the 94-item compiled bibliography. The distinct 1992 glossary record `jensen1992` remains cited and retained. No distinct cited work was removed merely for topical similarity.

The 45 additions were checked against the authoritative records listed in `LITERATURE_VERIFICATION_TABLE.md`. DOI and stable URL fields were retained. No DOI was inferred from a title alone.

## DOI resolution check

An automated Crossref check found 79 unique DOI fields in the pre-second-tranche source database: 77 resolved successfully. Two DOI requests did not resolve through the Crossref endpoint and remain flagged for manual publisher verification: `10.1007/s00778-005-0157-z` (the CQL continuous query language article) and `10.1038/d41586-021-02421-0` (the Nature reproducibility/transparency record). They were not silently rewritten or removed. The six second-tranche DOI records were independently checked against the IEEE or ACM records listed in the verification table.

## Rejected or deferred candidates

- A 2026 computational-reproducibility paper was deferred because it is outside the manuscript’s historical scope and was not needed to support an existing claim.
- LakeMem was deferred because it is a 2026 systems paper about disaggregated-memory caching, not a close comparison for WHEN’s audited local event-store contract.
- Search results without a publisher, IEEE, ACM, official project, institutional, or clearly identified arXiv record were not added.
- Existing uncited records were not force-cited merely to increase the count.

The expansion prioritizes verified relevance over the numerical ceiling of 60. The revised paper has 94 intended compiled references, and the isolated final PDF build contains 94 bibliography items on 12 pages. The baseline count is reconstructed as 196 current source records minus the 45 newly added keys; the prior 49-item compiled bibliography is retained as the build baseline.
