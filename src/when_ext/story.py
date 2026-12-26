"""Independent X03 reference model for the locked Endgame case study.

Film assertions are provenance-only inputs. The transition system below is a
stipulated experiment, not a physical model of magical objects or an observed
film outcome.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from itertools import product

ENVIRONMENTS=(
 # Six ineligible fixtures each use one blocked-access cell; each eligible
 # fixture crosses CONSISTENT, BRANCH and REWRITE as required by X03/X04.
 ('M01',False,'flat blocked'),('M02',False,'Schwarzschild q=2 blocked'),
 ('M03',False,'spacelike cylinder r=.5 blocked'),('M04',False,'null cylinder r=1 blocked'),
 ('M06-',False,'Misner T=-1 blocked'),('M06^0',False,'Misner T=0 blocked'),
 ('M05-CONSISTENT',True,'timelike cylinder r=1.5'),('M05-BRANCH',True,'timelike cylinder r=1.5'),
 ('M05-REWRITE',True,'timelike cylinder r=1.5'),('M06+-CONSISTENT',True,'Misner T=1'),
 ('M06+-BRANCH',True,'Misner T=1'),('M06+-REWRITE',True,'Misner T=1'))
RULES=('CONSISTENT','BRANCH','REWRITE')
ACTIONS=('STAY','RETURN','KEEP')
EDITORIAL=('REPORT_UNCHANGED','REPORT_CHANGED','FLAG_DIVERGENCE')

@dataclass(frozen=True)
class Case:
    t:int; g:int; s:int; c:int

@dataclass
class Result:
    environment:str; route:bool; rule:str; t:int; g:int; s:int; c:int; action:str
    status:str; origin_availability:int; local_availability:int
    origin_vulnerability:int; local_vulnerability:int; memory_availability:int
    acquisition:int; mission_success:int; history_class:str; parent_id:str
    attempted:int; admitted:int; editorial:str

def cases(): return [Case(*x) for x in product((0,1),repeat=4)]

def vulnerability(t,s,a): return int(t*(1-s)*(1-a))

def transition(env, route, rule, case:Case, action):
    t,g,s,c=case.t,case.g,case.s,case.c; attempted=int(action!='STAY')
    if action=='STAY':
        return Result(env,route,rule,t,g,s,c,action,'STAYED',1,1,0,0,1,0,0,'origin','',0,0,'REPORT_UNCHANGED')
    if not route:
        return Result(env,route,rule,t,g,s,c,action,'UNAVAILABLE',1,1,0,0,1,0,0,'origin','',1,0,'REPORT_UNCHANGED')
    a=int(action=='RETURN' and c==1); v=vulnerability(t,s,a); acquisition=1; mission=int(g==0 or acquisition==1)
    if rule=='CONSISTENT' and a==0:
        return Result(env,route,rule,t,g,s,c,action,'REJECTED',1,1,0,0,1,0,0,'origin','',1,0,'REPORT_UNCHANGED')
    if rule=='BRANCH': origin_av,local_av,origin_v,local_v,h,parent=1,a,0,v,'branch','origin'
    elif rule=='REWRITE': origin_av,local_av,origin_v,local_v,h,parent=a,a,v,v,'rewrite','origin'
    else: origin_av,local_av,origin_v,local_v,h,parent=1,a,0,v,'single',''
    if origin_av!=local_av or origin_v!=local_v: editorial='FLAG_DIVERGENCE'
    elif origin_av!=1 or origin_v!=0: editorial='REPORT_CHANGED'
    else: editorial='REPORT_UNCHANGED'
    return Result(env,route,rule,t,g,s,c,action,'VISITED',origin_av,local_av,origin_v,local_v,1,acquisition,mission,h,parent,1,1,editorial)

def enumerate_sequences():
    for env,route,_ in ENVIRONMENTS:
        for rule in RULES:
            for case in cases():
                for action in ACTIONS:
                    yield transition(env,route,rule,case,action)

def expected_count(): return len(ENVIRONMENTS)*len(RULES)*len(cases())*len(ACTIONS)

def row(result): return asdict(result)
