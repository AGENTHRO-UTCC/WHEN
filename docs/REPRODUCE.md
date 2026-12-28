# Reproduction

The production run is in `runs/full`. A clean deterministic replay requires a
separate output directory and enough storage for the lossless E04b blocks.

```powershell
$env:PYTHONPATH='src'
python -m when test
python -m when all --output runs/replay --resume
python -m when verify --run runs/replay
```

Replay comparison excludes timestamps, paths and performance timings and
compares raw integer hashes, exact labels, categorical decisions and counts.

## Public SSDBM 2027 evidence bundle

Reviewers can download the public [SSDBM 2027 evidence bundle release](https://github.com/AGENTHRO-UTCC/WHEN/releases/tag/v1.0.0-ssdbm2027).
The exact ZIP asset is
`WHEN_SSDBM2027_SCIENTIFICALLY_READY_RELEASE_CANDIDATE_20261226_031900.zip`.
Download it together with `SHA256SUMS.txt` and verify the archive with:

```bash
sha256sum -c SHA256SUMS.txt
```

## Extended audit and system experiments

Run the event-definition audit before using any agent result:

```powershell
$env:PYTHONPATH = 'src'
python scripts/j1_event_definition_audit.py
```

The corrected model namespace is `runs/extension/production_v3`. It is
generated only with actual local inference and can resume safely:

```powershell
$env:PYTHONPATH = 'src'
python -c "from when_ext.production import run_production; print(run_production('runs/extension/production_v3', True))"
```

The preserved v2 namespace is not silently upgraded: its prompt defect is
documented in `paper/ssdbm2027/J1_EVENT_AUDIT.md` and `deviations.md`.

Run the measured architecture and scalability experiments:

```powershell
python scripts/architecture_ablation.py
python scripts/scalability_benchmark.py
```
