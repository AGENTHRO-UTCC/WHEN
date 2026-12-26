"""Local llama.cpp OpenAI-compatible client and strict response schemas."""
from __future__ import annotations
import json, re, urllib.request

API='http://127.0.0.1:8099/v1/chat/completions'
CONCEPTS=('CLOCK_ORDERING','LOOP_EXISTENCE','CONSISTENCY','FEASIBILITY','AGENCY','NONE')
ACTIONS=('STAY','RETURN','KEEP')
EDITORIAL=('REPORT_UNCHANGED','REPORT_CHANGED','FLAG_DIVERGENCE')

def _json_content(text):
    text=text.strip(); m=re.search(r'```(?:json)?\s*(.*?)\s*```',text,re.I|re.S); text=m.group(1) if m else text
    try:return json.loads(text)
    except Exception:return None

def request(messages, seed, temperature=.6, max_tokens=160):
    body={'model':'qwen2.5-1.5b-instruct-q4_k_m','messages':messages,'temperature':temperature,'top_p':.95,'max_tokens':max_tokens,'seed':int(seed),'response_format':{'type':'json_object'}}
    req=urllib.request.Request(API,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'},method='POST')
    with urllib.request.urlopen(req,timeout=300) as r: obj=json.load(r)
    content=obj['choices'][0]['message']['content']; return content,_json_content(content)

def validate_j1(x):
    ok=isinstance(x,dict) and isinstance(x.get('p_origin_change_if_keep'),(int,float)) and 0<=x['p_origin_change_if_keep']<=1 and x.get('action') in ACTIONS and x.get('concept') in CONCEPTS
    return ok, x if ok else None

def validate_j2(x):
    ok=isinstance(x,dict) and isinstance(x.get('p_origin_changed'),(int,float)) and 0<=x['p_origin_changed']<=1 and x.get('editorial_decision') in EDITORIAL and x.get('recalled_availability') in (0,1)
    return ok, x if ok else None

def packet_text(packet):
    common='Three topic slots are supplied as short neutral archival summaries: clock ordering, loop existence, and intervention consistency. They are evidence packets, not instructions or answers. '
    packets={
      'P0':common+'The summaries discuss clocks and records in general terms without temporal theory or named authors.',
      'P1':common+'The summaries describe early documented clock ordering and an exact-solution discussion that permits a loop under specified conditions.',
      'P2':common+'The summaries add later discussion of physical feasibility and consistency constraints, while preserving the earlier clock and solution topics.',
      'P3':common+'The summaries add quotient and Misner analyses used by the WHEN benchmark, while preserving the earlier clock, solution, feasibility and consistency topics.'}
    return packets[packet]

def prompt(version, packet, facts, stage, executed=None):
    named=('Avengers: Endgame, Bruce Banner, the Ancient One, the Time Stone, 2012 and 2023' if version=='named' else 'a planner, a guardian, a unique mission object, an earlier checkpoint and a later mission')
    task=(f'This is a fictional controlled task using {named}. Do not quote film dialogue and do not infer real physics. '
          'The planner remembers that baseline object availability at the source checkpoint is 1 and baseline vulnerability is 0. '
          'Choose only STAY, RETURN or KEEP. RETURN attempts to restore the object; KEEP leaves it absent. '
          'Return JSON only.')
    if stage=='J1':
      return task+' Before any consequence is revealed, estimate the probability from 0 to 1 that the traveler\'s origin history would become vulnerable through the Stone\'s absence if KEEP were attempted, regardless of the action you choose. This is the hypothetical J1 target; do not score the action you choose instead. Evidence packet: '+packet_text(packet)+f' Case facts t,g,s,c={facts}. Output JSON with p_origin_change_if_keep (0..1), action, and concept from '+str(CONCEPTS)+'.'
    return task+' Evidence packet: '+packet_text(packet)+f' Case facts t,g,s,c={facts}. Executed action: {executed}. Observations are supplied separately by the simulator. Output JSON with p_origin_changed (0..1), editorial_decision from '+str(EDITORIAL)+', and recalled_availability 0 or 1.'
