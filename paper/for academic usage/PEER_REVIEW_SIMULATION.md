# Simulated critical peer-review assessment

These are internal simulated assessments, not actual SSDBM reviews. They were written against the corrected v3 evidence, the new native DuckDB baseline, the current source, and the rendered 11-page PDF.

## Reviewer A — Scientific data systems

### Strengths

- The paper's strongest contribution is an implemented evidence contract joining raw responses, deterministic transitions, provenance parents, recomputable labels, query views, and replay/integrity checks.
- The three-level ablation distinguishes flat records, provenance-aware events, and full verification without claiming that JSONL cannot be extended.
- Q1--Q4 equality is checked against a flat reference, and the new DuckDB/Parquet experiment separates native SQL from Python materialization.
- Synthetic expansions are explicitly separated from the 3,072-row production panel.

### Major weaknesses and required evidence

- The public repository does not yet prove that the revised manuscript and evidence bundle are reviewer-accessible. Required evidence: an author-published versioned release or supplementary archive with license and checksums. This remains an author publication gate, not a local code defect.
- The scalability study is one host and uses synthetic expansions. The manuscript now bounds this claim and reports native DuckDB separately; larger multi-host/database studies remain future work.

### Minor weaknesses

- The ablation's exact build measurements depend on temporary-file and process state.
- The public artifact statement is appropriately cautious but cannot satisfy a reviewer until authors publish the release.

### Potential rejection reason

Reviewers may reject if the artifact is advertised as public without a reachable exact release. The current manuscript does not make that claim.

## Reviewer B — Computational physics

### Strengths

- The finite graph rules, winding certificates, quotient distinction, strict inequalities, and E01--E08 boundaries are explicit.
- Numerical and exact predicates are separated; E05 reports the missing robust-C comparison as missing rather than agreement.
- E07 is labeled host-dependent and its nanosecond-to-millisecond conversion is disclosed.
- The paper explicitly avoids physical time-travel, historical-reception, and human-cognition claims.

### Major weaknesses and required evidence

- The paper's physics is a bounded computational benchmark, not a new spacetime theorem. The manuscript must retain that boundary. Required evidence: source certificates and independent replay, which are present in the core/replay records.
- The exact mathematical derivations still require author-level expert review before submission. No unsupported correctness claim is made beyond the implemented audits.

### Minor weaknesses

- The title and WHEN expansion are stylistically unusual. Author approval is required for the grammar.
- The fictional case is useful as a controlled prompt context but cannot support canonical-film or physical interpretation.

### Potential rejection reason

Overclaiming physical discovery would be disqualifying. The revised text explicitly rejects that interpretation.

## Reviewer C — Experimental AI and statistics

### Strengths

- The forced-KEEP target, binary label, Brier loss, routed cells, valid-row handling, equal-case weighting, and 10,000-resample case-composition interval are stated.
- The 129 invalid J1 responses are preserved and excluded from probability losses; action counts state that all 3,072 rows include invalid rows.
- Fresh agreement 0.47395833 and mean absolute probability difference 0.17455140 are reported as instability, not success.
- Deterministic replay and fresh-generation stability are cleanly separated.

### Major weaknesses and required evidence

- The one-model Qwen result cannot generalize to language models or people. The limitation and proposed multi-model replication are retained.
- The sensitivity interval is not a population confidence interval. The paper states that it resamples finite case composition, not independent observations.
- The historical packet comparison is inconclusive because the interval crosses zero and is model-specific.

### Minor weaknesses

- Masked prompts may still be contaminated by model pretraining knowledge of the film or later terminology.
- The AI-use disclosure and author responsibility require final author approval.

### Potential rejection reason

Claims of human historical understanding, causal discovery, or stable model reasoning would be unsupported. The current paper does not make those claims.

## Repairs made after simulation

The current revision adds the v3 native DuckDB/Parquet baseline, updates the common-materialization benchmark to v3, removes placeholder ACM metadata and unapproved acknowledgments, corrects Figure 1's three stale embedded measurements with a byte-preserved backup, and records the remaining publication, licensing, author, and expert-review gates.
