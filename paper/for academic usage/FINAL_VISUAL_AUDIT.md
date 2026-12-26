# Final visual audit — goal cleanup build

- Build: `goal_cleanup_build3/main.pdf`
- Format: ACM `sigconf,review`, letter
- Page count: 11, including references
- All 11 pages were rendered from the final clean build at 200 DPI for inspection.
- Figure 1 remains the first-page teaser below the authors and above the abstract, using the original-content, rights-safe schematic `figures/figure1_submission_safe.pdf`.
- The supplied Avengers frame is excluded from the submission build and retained locally for internal review only because permission/licensing was not established.
- No overflow, citation placeholder, or out-of-bounds figure was observed in the clean build.

## Issue result

1. Bibliography audit: PASS — 49 cited items compile; blanket uncited bibliography removed; duplicate glossary variants no longer enter the submission bibliography.
2. Reviewer-accessible evidence: FAIL — local archive integrity passes, but public accessibility is not verified at commit `60eacaa`.
3. ACM metadata: PASS with author confirmation — the default 2017/Washington placeholder is gone; only the verified SSDBM 2027 track name remains, with date/location intentionally blank.
4. Third-party image rights: FAIL/PENDING AUTHOR — rights for the supplied film frame are undocumented. A submission-safe original schematic is prepared and used; the original remains in the internal archive.
