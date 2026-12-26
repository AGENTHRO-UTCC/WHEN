# Reproducibility statement

The complete evidence package is in the repository under `runs/`, with the authoritative corrected namespace in `runs/extension/production_v3`, `analysis_v3`, and `replication_v3`. Reproduction commands are in `runs/extension/REPRODUCE.md`. The production model is identified as `Qwen/Qwen2.5-1.5B-Instruct-GGUF`, file `models/qwen2.5-1.5b-instruct-q4_k_m.gguf`, with its SHA256 in the locked protocol records. The model weights are intentionally outside the portable evidence archive.

The package contains raw trajectory JSONL, deterministic baselines, replication JSONL, prompt archives, content-addressed responses, normalized event data, an SQLite index, source/protocol records, v3 analysis JSON, architecture-ablation and scalability results, tables, figures, an offline observatory, corruption tests, and archive hashes. The corrected production and replication were independently audited; deterministic replay has zero mismatches, while fresh model stability is reported separately.

The artifacts are currently a local author package, not a public repository or public data release. The manuscript does not claim public accessibility. Before submission, the authors must decide whether and where to release the code and evidence, and verify all licensing and redistribution permissions.
