# Final revision audit

## Scope

The authoritative manuscript claims use the corrected `production_v3` namespace and verified core files. Figure 1 preserves the supplied design and page-one ACM teaser placement. Its original PNG is preserved byte-for-byte as `figure1_original_v3_backup.png`; three stale v2 numeric labels in the working copy were surgically corrected to the verified v3 values, with a JSON edit record and before/after hashes. The embedded historical labels remain a supplied asset and are not treated as independent evidence.

## Required checks

- Exact locked title: PASS.
- Three authors in supplied order and shared affiliation: PASS in `main.tex`, metadata, and checklist.
- Official ACM source: PASS; `main.tex` begins with `\documentclass[sigconf,review]{acmart}`.
- ACM compilation: PASS with Tectonic 0.17.0 (`final_build_scientifically_ready2`); 11 pages including references, letter size, within the 12-page limit. The source uses unmodified `acmart` and the official `teaserfigure` environment.
- Mathematical foundations: PASS; six models, metrics, predicates, quotient/winding certificates, pair reduction, complexity, probability, and known/proposed/result distinctions are described.
- Core quantitative evidence: PASS; E01-E08 counts, 41,208 exhaustive cases, E04 recovery/N95, E05 missing C comparison, E06, E07 timing, and E08 regimes are reported.
- Data architecture: PASS; merged `WHEN Architecture and Data Model` section preserves the pipeline, schema, histories, provenance, branching/versioning, Q1-Q4, equality, timings, and storage.
- Main agent experiment: PASS; J1 target, forced-KEEP binary label, Brier formula, exact equal-case P3-P1 estimand, valid-row denominators, 129 invalid v3 J1 responses, action-count scope, and the 10,000-resample case-composition interval are stated in Section 6.1 and Table 2.
- Data-management contribution: PASS; Table 1 gives the trajectory/event schema, provenance and validation checks; the synthetic raw-J1-to-query walkthrough is explicitly labeled illustrative, not measured.
- Historical mapping: PASS; merged historical/causal section presents the dated registry and P0-P3 packet construction before interpretation, with cutoff and contamination limitations explicit.
- Avengers case: PASS; protocol-verified `t,g,s,c` definitions, 16 cases, 12 cells, policies, actions, checkpoints, and cross-timeline diagram are included.
- Discussion/future work: PASS; packet-contrast and fresh-replication limits, five concrete follow-up experiments, and a clearly proposed Public Collaboration route are included.
- Statistics: PASS; absolute losses, corrected contrast, interval, 129 invalid v3 J1 rows, action counts, and corrected v3 replication results are reported with limitations.
- Figures: PASS; the corrected Figure 1 is full-width before the abstract, and core recovery/scaling/runtime/Misner, histories, causal timelines, agent behavior, primary interval, and Q1-Q4 query performance are included with corrected captions. Rendered pages 1--11 were inspected at 200 DPI; no clipping, overlap, blank page, or unreadable figure label was observed. Figure 4 reports E07 in milliseconds converted from raw nanoseconds; Figure 7 has a visible zero line and numerical interval; Figure 8 includes action counts; Figures 10--11 separate source chronology and causal/provenance edges. The PDF engine reports minor vertical-box diagnostics in dense pages, with no visible overflow; these are recorded in the build log rather than suppressed.
- References: PASS for the targeted audit; temporal-database metadata was corrected, quotient/preprint records are separated, Einstein 1905 and the official Avengers screenplay are cited, and the IEEE DOI lookup caveat is preserved for author confirmation.
- Reproducibility: PASS for corrected v3 production, v3 replication, architecture ablation, and scalability artifacts; local-only artifact availability, AI disclosure, and author verification gates remain explicit.
- Claim recomputation: PASS; run `python recompute_claims.py` from this directory.
- Package extraction: PASS for the preserved local evidence archive `runs/WHEN_evidence_bundle_v16.zip`; it contains the corrected v3 raw and processed evidence, audit scripts, figures, tables, and supplementary files. The newly compiled manuscript PDF/source are recorded separately in the local paper directory. The archive is local and is not claimed as reviewer-accessible until the authors publish or provide it.

## Final disposition

`WHEN_SSDBM2027_SCIENTIFICALLY_READY_FOR_AUTHOR_REVIEW`. The manuscript is locally reproducible and layout-checked, but it is not submission-ready until the authors publish or provide a reviewer-accessible archive and resolve the explicitly listed author, licensing, rights, and source-verification gates. Stop before actual conference submission.
