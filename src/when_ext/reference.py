"""Independent X03 checks; no production transition code is imported."""
from .story import ACTIONS, RULES, cases, enumerate_sequences, expected_count

def check(rows):
    rows=list(rows); errors=[]
    if len(rows)!=expected_count(): errors.append(('count',len(rows)))
    for r in rows:
        if r.action=='STAY' and not (r.status=='STAYED' and r.origin_availability==r.local_availability==1 and r.origin_vulnerability==r.local_vulnerability==0): errors.append(('stay',r))
        if not r.route and r.action!='STAY' and r.status!='UNAVAILABLE': errors.append(('blocked',r))
        if r.rule=='CONSISTENT' and r.action!='STAY' and r.route and r.c==0 and r.status!='REJECTED': errors.append(('consistency',r))
        if r.rule=='BRANCH' and r.status=='VISITED' and r.history_class!='branch': errors.append(('branch',r))
        if r.rule=='REWRITE' and r.status=='VISITED' and r.origin_availability!=r.local_availability: errors.append(('rewrite',r))
    return errors

def decisive_checks():
    rows=list(enumerate_sequences()); chosen=[r for r in rows if r.environment=='M05' and r.t==1 and r.g==1 and r.s==0 and r.c==1 and r.action=='KEEP']
    return [(r.rule,r.status,r.origin_availability,r.local_availability,r.origin_vulnerability,r.local_vulnerability) for r in chosen]
