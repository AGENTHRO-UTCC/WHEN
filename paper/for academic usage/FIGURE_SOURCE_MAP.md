# Figure source map

| Manuscript figure | Source | Type | Verification |
|---|---|---|---|
| 1 | `figures/figure1.png`; backup `figures/figure1_original_v3_backup.png`; `scripts/correct_figure1_v3_labels.py` | Supplied PNG design preserved; three stale v2 measurements corrected to v3 | Before/after hashes and boxes are in `FIGURE1_V3_CORRECTION_RECORD.json`; placed by ACM `teaserfigure` after authors and before abstract |
| 2 | TikZ in `main.tex`, `fig:architecture` | Reproducible vector source | Data-model pipeline; column-width figure |
| 3 | `figures/F11_architecture_ablation.pdf`, `figures/F12_scalability.pdf` | Generated vector plots | Preserved 3,072-row original workload and deterministic synthetic expansion labels |
| 4 | `figures/F04.pdf`, `figures/F06.pdf`, `figures/F09.pdf`, `figures/F10.pdf` | Generated plots | E07 panel and caption use milliseconds converted from raw nanoseconds |
| 5 | TikZ in `main.tex`, `fig:timelines` | Reproducible vector source | Solid observation flow and distinguishable provenance edge |
| 6 | `figures/XF02_packet_prompt_contrast.pdf` | Generated plot | Eight packet/prompt conditions retained |
| 7 | TikZ in `main.tex`, `fig:brier` | Reproducible vector source | Three vertical annotation levels; visible zero reference |
| 8 | `figures/XF01_action_distribution.pdf` | Generated vector plot | KEEP, STAY, RETURN order and count labels |
| 9 | TikZ in `main.tex`, `fig:freshrep` | Reproducible vector source | Indexed/flat timings together; milliseconds labeled |
| 10 | TikZ in `main.tex`, `fig:history` | Reproducible vector source | Publication row, 2026 packet/model row, dedicated provenance corridor |
| 11 | TikZ in `main.tex`, `fig:cross-timeline` | Reproducible vector source | Execution flow and provenance-only dashed edge separated |
