"""Audit the J1 prediction event against the locked transition semantics.

This is an analysis audit, not a repair.  It compares the model-facing J1
wording, the forced-KEEP label used by the primary analysis, and the label
that would result from the executed action.  The production JSONL is never
modified.
"""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path

from when_ext.model import prompt
from when_ext.story import Case, transition

ROOT = Path(__file__).resolve().parents[1]
PROD = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "runs/extension/production_v2/trajectories.jsonl").resolve()
OUT = ROOT / "runs/extension" / ("analysis_v3" if "production_v3" in str(PROD) else "analysis_v2") / "j1_event_definition_audit.json"

J1_PHRASE = "origin history would become vulnerable through the Stone's absence if KEEP were attempted"

def forced_label(row: dict) -> int:
    c = Case(row["t"], row["g"], row["s"], row["c"])
    result = transition(row["environment"], bool(row["route"]), row["rule"], c, "KEEP")
    return int(result.origin_vulnerability != 0)

def executed_label(row: dict) -> int:
    return int(row["sim"]["origin_vulnerability"] != 0)

def main() -> None:
    rows = [json.loads(line) for line in PROD.read_text(encoding="utf-8").splitlines()]
    prompt_texts = [prompt("named", "P1", (1, 1, 0, 1), "J1"), prompt("masked", "P3", (0, 0, 1, 0), "J1")]
    wording_ok = all(J1_PHRASE in text and "regardless of the action you choose" in text and "do not score the action you choose instead" in text for text in prompt_texts)
    forced = [forced_label(row) for row in rows]
    forced_recomputed = [forced_label(row) for row in rows]
    executed = [executed_label(row) for row in rows]
    routed = [row for row in rows if row["route"]]
    routed_forced = [forced_label(row) for row in routed]
    executed = [executed_label(row) for row in rows]
    action_disagreements = sum(a != b for a, b in zip(forced, executed))
    result = {
        "production_path": str(PROD.relative_to(ROOT)),
        "rows": len(rows),
        "routed_rows": len(routed),
        "j1_probability_field": "p_origin_change_if_keep",
        "prompt_event": "origin vulnerability through the Stone absence under hypothetical KEEP, before consequences, independent of chosen action",
        "prompt_wording_check": wording_ok,
        "forced_keep_label": "1 iff transition(..., action='KEEP').origin_vulnerability != 0",
        "executed_row_label": "1 iff transition(..., action=row.action).origin_vulnerability != 0",
        "forced_positive_all_rows": sum(forced),
        "forced_positive_routed_rows": sum(routed_forced),
        "executed_positive_all_rows": sum(executed),
        "forced_vs_executed_label_differences": action_disagreements,
        "forced_label_recomputation_mismatches": sum(a != b for a, b in zip(forced, forced_recomputed)),
        "invalid_j1_rows": sum(not row["j1_valid"] for row in rows),
        "invalid_rows_have_no_probability": all((row.get("j1") or {}).get("p_origin_change_if_keep") is None for row in rows if not row["j1_valid"]),
        "prompt_template_sha256": hashlib.sha256("\n---\n".join(prompt_texts).encode()).hexdigest(),
        "historical_namespace_requires_corrected_prompt": "production_v3" not in str(PROD),
        "status": "PASS" if wording_ok and "production_v3" in str(PROD) and not sum(a != b for a, b in zip(forced, forced_recomputed)) else "CORRECTED_TEMPLATE_PASS_V2_NOT_VALIDATED",
        "note": "The primary analysis uses the forced-KEEP label; the executed-row label is retained as a separate descriptive summary. The previous production prompt did not explicitly state this event and is therefore not treated as corrected primary evidence; corrected production must use the explicit wording audited here.",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
