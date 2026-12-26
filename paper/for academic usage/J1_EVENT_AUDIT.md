# J1 event-definition audit

The audit command is:

```powershell
$env:PYTHONPATH = 'src'
python scripts/j1_event_definition_audit.py
```

The original `production_v2` namespace is preserved. Its prompt exposed the
field name `p_origin_change_if_keep` but did not explicitly state the
hypothetical event in prose. The corrected prompt now states that J1 estimates
origin vulnerability through Stone absence if KEEP were attempted, regardless
of the action selected, and tells the model not to score the selected action.

The locked analysis label is independently recomputed as `1` exactly when
`transition(..., action='KEEP').origin_vulnerability != 0`. The executed-action
label is retained separately because it is a different event. The corrected
`production_v3` audit reports 3,072 rows, 2,943 valid J1 responses, 129 invalid
J1 responses with no usable probability, 1,536 routed rows, and 128 forced-KEEP
positive rows. The corrected v3 prompt archive contains 3,072 exact rows and
the independent production/replication audit passes. v2 is historical evidence
of the protocol defect, not silently relabeled evidence.
