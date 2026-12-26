# Architecture ablation

Command:

```powershell
python scripts/architecture_ablation.py
```

Output: `runs/extension/ablation_v1/architecture_ablation.json`.

The three levels use the same preserved 3,072-row input and the same Q1--Q4
count/group semantics: basic flat event log, normalized provenance events with
parent links, and full WHEN events with SQLite indexes and verification
metadata. The output records storage, construction time, query time, lineage
reconstruction, query equality, and the bounded integrity fixture. This is a
repository-function ablation, not a comparison against every temporal database
system.
