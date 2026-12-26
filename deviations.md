# Deviations record

| ID | Date | Protocol item | Deviation | Reason and consequence |
|---|---|---|---|---|
| DEV-001 | 2026-12-25 | Raw E04a storage | Stored completed lossless CSV as `E04a.csv.gz` after validation. | Host storage was near exhaustion. CSV.gz is permitted by the protocol; analysis/verifier accept it. |
| DEV-002 | 2026-12-25 | E04b interruption | Initial E04b write stopped at an exact 1,200-block boundary with ENOSPC; the partial binary was resumed by block offset. | No trial was rerolled; deterministic streams and completed blocks were preserved. |
| DEV-003 | 2026-12-25 | Extended model preference | gpt-oss-20b was not feasible on the available CPU/RAM budget; locked model is Qwen/Qwen2.5-1.5B-Instruct-GGUF Q4_K_M, run locally with llama.cpp b10236 CPU. | This affects only X04-X08 agent trials; no core experiment was changed. |
| DEV-004 | 2026-12-25 | Extended execution order | Production tasks were processed in deterministic factor order rather than shuffled order. | Factor keys, seeds and complete matched blocks remain fixed; order is recorded as a limitation and does not enter model responses. |
| DEV-005 | 2026-12-25 | Extended environment matrix repair | The first extended run incorrectly used controls/replicas instead of the protocol's six blocked fixtures plus three rules on each eligible fixture. It is preserved as `runs/extension/production` legacy evidence; corrected X04-X08 runs use `production_v2`, `pilot_v2`, `baselines_v2`, and `replication_v2`. | The initial extended agent findings are invalid for the locked primary matrix. Corrected production is being rerun before any readiness claim. |

No sample count, condition, acceptance criterion, or scientific rule was changed.

## 2026-12-25 J1 event-definition correction

The first production prompt exposed the field name `p_origin_change_if_keep` but did not explicitly state the event in prose. The locked protocol required the model to estimate origin vulnerability under hypothetical KEEP regardless of the action chosen. An independent audit found 36 differences between forced-KEEP and executed-action labels; these differences are expected structurally, but the missing explicit prompt statement is a protocol defect. `production_v2` is preserved as historical evidence and is not relabeled as corrected. The J1 prompt now explicitly states the hypothetical event and warns not to score the chosen action. A new `production_v3` namespace must be generated with actual local inference before corrected agent claims are made. No favorable-result criterion is used.
