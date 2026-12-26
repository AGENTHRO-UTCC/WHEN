"""Independent manuscript-claim audit against the authoritative disk evidence."""
from pathlib import Path
import csv, json, math

ROOT = Path(__file__).parents[2]
def read_json(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))
def close(a,b,tol=1e-10): return abs(float(a)-float(b)) <= tol

coverage = list(csv.DictReader((ROOT/'runs/full/report/coverage.csv').open(encoding='utf-8')))
expected = {'E01':2009,'E02':204,'E03_exhaustive':41208,'E03_controls':2100,'E04a':1000000,'E04b':72000,'E04b_paths':6000,'E04c':56000,'E04d':32000,'E05':5888,'E06':41216,'E07':260,'E08':27}
assert all(int(r['actual_rows']) == expected[r['experiment']] for r in coverage)
claims = read_json('runs/full/processed/claims.json')
by = {r['claim_id']:r for r in claims}
assert close(by['E01-error']['estimate'],1.2238327306438342e-08)
assert close(by['E02-error']['estimate'],4.89804275569922e-17)
assert close(by['E04a-0.1']['estimate'],0.096410)
assert close(by['E04a-1']['estimate'],0.667000)
primary = read_json('runs/extension/analysis_v3/primary_estimand.json')
assert close(primary['equal_case_mean_P3_minus_P1'],-0.0037953325569058637)
summary = read_json('runs/extension/analysis_v3/x04_x06_summary.json')
assert summary['n']==3072 and summary['valid_j1']==2943 and summary['valid_j2']==3072
assert summary['concept_counts']['INVALID']==129
assert close(summary['brier_origin_change'],0.12196554324540372)
assert close(summary['brier_j2_origin_change'],0.10514322916666667)
rep = read_json('runs/extension/replication_v3/comparison.json')
assert close(rep['action_agreement'],0.4739583333333333) and close(rep['mean_abs_probability_difference'],0.1745514001883239)
q = read_json('runs/extension/analysis_v2/data_system_audit.json')
assert q['all_equal'] is True
print('MANUSCRIPT_CLAIM_AUDIT_PASS')
