# SSDBM 2027 layout audit

Status: `WHEN_SSDBM2027_SCIENTIFICALLY_READY_FOR_AUTHOR_REVIEW`

## Build

- Source: `main.tex`
- Engine: Tectonic 0.17.0
- Mode: ACM `sigconf,review`
- Paper size: US letter
- Page count including references: 11
- Page limit checked: PASS (11 <= 12)
- Fresh-output build directory: `final_build_scientifically_ready2/`
- Final PDF: `main.pdf`

## Visual pass

All 11 pages were rendered at 200 DPI with Poppler and inspected. The first page uses standard ACM title/author/abstract flow. The corrected working copy of `figures/figure1.png` is placed full-width through the official ACM `teaserfigure` immediately after the authors and before the abstract; its original backup, current SHA256, and targeted edits are recorded in `FIGURE1_CHECKSUM.txt` and `FIGURE1_V3_CORRECTION_RECORD.json`. Tables and figures remain inside the page area, the JSON walkthrough no longer overflows, and the reference pages contain no broken cross-reference tokens or empty inserted page. The embedded historical labels are supplied-asset content and are not treated as independent corrected v3 evidence.

Figure checks: the four-panel core figure has labeled units; the primary Brier interval has a visible zero reference and numerical axis; indexed and flat timings are shown together with a bounded caption; the historical map separates dated scientific sources from the 2026 packet/model run; and the cross-timeline diagram uses distinct policy labels and a dashed provenance-only edge.

## Automated checks

- `pdfinfo`: PASS, 11 pages.
- `pdftotext` quantitative audit: PASS for corrected v3 values `-0.00379533`, `[-0.01621627, 0.00773933]`, `0.47395833`, `0.17455140`, `3,072`, `2,943`, `129`, and `384`.
- Stale v2 value scan of extracted manuscript text: PASS; no `0.01454`, `0.01845`, `0.04470`, or `0.4844` found.
- Bibliography: PASS; 67 active records, duplicate DOI/title records consolidated, Einstein 1905 and Avengers: Endgame screenplay present, and all manuscript citations resolve in the clean build.
- `git diff --check`: PASS except the pre-existing README line-ending warning.

The TeX log retains minor underfull/overfull vertical-box diagnostics in dense pages; rendered inspection found no visible clipping, overlap, broken references, or unreadable figure labels. Author confirmation remains required for names, the WHEN expansion grammar, declarations, licensing, and any reviewer-accessible archive URL.
