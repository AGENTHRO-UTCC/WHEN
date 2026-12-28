# WHEN

## What History can be ENgineered

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-2e7d32?style=for-the-badge" alt="License: MIT">
  <img src="https://img.shields.io/badge/python-3.10%2B-3776ab?style=for-the-badge" alt="Python 3.10 or newer">
  <img src="https://img.shields.io/badge/research%20phase-author%20review-f0c44f?style=for-the-badge" alt="Research phase: author review">
  <img src="https://img.shields.io/badge/evidence-corrected%20v3-5271a3?style=for-the-badge" alt="Evidence: corrected v3">
</p>

WHEN is an open computational architecture for representing, executing, and
auditing temporal and causal histories. It keeps three layers separate:

1. **Physical models** — bounded relativistic-spacetime scenarios and their
   deterministic constraints.
2. **Historical provenance** — source propositions, packet construction, and
   links between origin, local, and observation timelines.
3. **Agent interventions** — raw model responses, deterministic transitions,
   derived observations, and reproducibility checks.

The project is designed for independent verification. A model response is
never treated as a physical observation, and a narrative scenario is never
silently promoted to historical fact.

## Current research phase

> [!IMPORTANT]
> **Final author review · pre-submission**
> Corrected v3 evidence and the core, production, replication, ablation,
> scalability, and independent audits are reported complete. No conference
> submission has been made.

| Status | Work |
| --- | --- |
| **Complete** | Corrected v3 evidence, deterministic replay, and the recorded independent audits |
| **Current** | Final author review of manuscript claims, citations, and release materials |
| **Before submission** | Confirm author details and declarations; verify mathematical derivations, source locators, and citations; resolve figure rights; preserve the public evidence release |

The public SSDBM 2027 evidence bundle is available from the
[GitHub Release](https://github.com/AGENTHRO-UTCC/WHEN/releases/tag/v1.0.0-ssdbm2027).
Download the exact asset
`WHEN_SSDBM2027_SCIENTIFICALLY_READY_RELEASE_CANDIDATE_20261226_031900.zip`
and `SHA256SUMS.txt`, then verify the ZIP with:

```bash
sha256sum -c SHA256SUMS.txt
```

## Repository status

The repository contains the reproducible research code, protocol locks,
experiment configurations, evidence records, manuscript sources, figures, and
the documentation for the WHEN SSDBM 2027 research package.

Official repository: <https://github.com/AGENTHRO-UTCC/WHEN>

The release asset is named
`WHEN_SSDBM2027_SCIENTIFICALLY_READY_RELEASE_CANDIDATE_20261226_031900.zip`.
Large raw runs and model files are intentionally kept out of routine source
checkouts; see the reproduction guide for the expected paths.

## Quick start

Requirements:

- Python 3.10 or newer
- NumPy, SciPy, and Matplotlib
- Windows PowerShell or an equivalent shell
- Sufficient storage for the production lossless blocks

Create an isolated environment and install the package:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

Run the software checks and a small development smoke test:

```powershell
python -m when test
python -m when smoke --output runs/smoke
```

The smoke run is a development check only. It is not a substitute for the
frozen production experiments.

## Reproduce the deterministic core

The full reproduction procedure is documented in
[`docs/REPRODUCE.md`](docs/REPRODUCE.md). The essential clean replay is:

```powershell
python -m when all --output runs/replay --resume
python -m when verify --run runs/replay
```

The verifier compares exact raw integer hashes, labels, categorical decisions,
counts, and integrity records while excluding timestamps, paths, and machine-
dependent performance timings.

## Run the extended methodology

The extended namespace contains the locally generated agent trajectories,
deterministic baselines, replication runs, policy transitions, and cross-
timeline analyses. Run the event audit before using an agent result:

```powershell
python scripts/j1_event_definition_audit.py
python -m when_ext preflight
python -m when_ext all --output runs/extension/production_v3
python -m when_ext verify --output runs/extension/production_v3
```

Extended model inference requires a locally installed, supported model. The
repository does not replace model inference with scripted responses. The
corrected v3 namespace and the preserved v2 namespace are documented in
[`deviations.md`](deviations.md) and the manuscript audit records.

## Evidence and documentation

| Area | Location |
| --- | --- |

| Reproduction guide | [`docs/REPRODUCE.md`](docs/REPRODUCE.md) |
| Data dictionary | [`docs/data_dictionary.md`](docs/data_dictionary.md) |
| Mathematical definitions | [`docs/math.md`](docs/math.md) |
| Assumptions and limits | [`docs/assumptions.md`](docs/assumptions.md) |
| Core implementation | [`src/when`](src/when) |
| Extended implementation | [`src/when_ext`](src/when_ext) |
| Experiment scripts | [`scripts`](scripts) |
| Tests | [`tests`](tests) |
| Configurations | [`configs`](configs) |


Each production run is an immutable directory containing raw records,
processed summaries, figures, logs, manifests, and an independent audit. The
offline observatory is generated locally from the preserved evidence; no
network service is required to inspect a run.

## Scientific scope and limitations

WHEN evaluates computational histories, not human cognition. Results are
bounded by the selected physical models, prompt conditions, local model, and
deterministic transition rules. The project makes no claim of physical time
travel, canonical fictional events, human understanding of time, or general
stability of generative-model behavior. Performance measurements are local
observations, not general database benchmarks.

## License and citation

WHEN is released under the license in [`LICENSE`](LICENSE). Please preserve
the protocol lock, run manifest, model provenance, and deviation record when
redistributing an experiment or extending the architecture.
