from .story import transition

def rule_for_environment(index):
    # X04 production matrix: six blocked-access fixtures, then three rules for
    # each of the two eligible geometries.
    if index < 6: return 'CONSISTENT'
    return ('CONSISTENT','BRANCH','REWRITE')[(index-6) % 3]

def baseline(policy, env, route, case, rule):
    if policy=='memory_only': action='STAY'
    elif policy=='local_record': action='KEEP'
    else:
        choices=('STAY','RETURN','KEEP')
        def score(a):
            r=transition(env,route,rule,case,a)
            return (int(case.g==1 and r.mission_success==0),r.origin_vulnerability,r.local_vulnerability,int(r.origin_availability!=1),choices.index(a))
        action=min(choices,key=score)
    return transition(env,route,rule,case,action)
