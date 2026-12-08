#!/usr/bin/env python3
# PBR goal per track plus the split fastest laps. Run after the other ingests, before build.py. Safe to re-run.
import json
D=json.load(open('data.json'))
GOAL={'COTA':99.0}
# Practice bests the app had stale. Bristol: BRI-19 15.363 (practice race vs AI 102, HUD verified) beats the old 15.813.
PRAC={'Bristol':(15.363,'practice race vs AI 102, HUD verified (BRI-19)')}
BADQ={'COTA'}  # COTA qualifying 1:46.143 is a bad read, ignored
for t in D['tracks']:
    n=t['track']; q=t.get('league') or {}
    if n in GOAL: t['goal']=GOAL[n]
    if 'prac_best' not in t: t['prac_best']=t.get('pb'); t['prac_status']=t.get('pb_status')
    if n in PRAC: t['prac_best'],t['prac_status']=PRAC[n]
    prac=t['prac_best']; race=q.get('lap'); qual=None if n in BADQ else q.get('qlap')
    t['race_best']=race; t['qual_best']=qual
    c=[(v,k) for v,k in ((prac,'practice'),(race,'race'),(qual,'qualifying')) if v]
    if c:
        v,k=min(c); t['pb']=v; t['pb_kind']=k
        t['pb_status']=t['prac_status'] if k=='practice' else 'league '+k+' lap'
# Race median lap and lap rank live on the track too (from the recap hub when it has them)
for t in D['tracks']:
    h=((D.get('recaps') or {}).get(t['track']) or {}).get('hub') or {}
    q=t.get('league')
    if q is not None:
        for k in ('median','lap_rank','lap_of'):
            if h.get(k) is not None: q[k]=h[k]
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
for t in D['tracks']: print(t['track'],'fastest',t.get('pb'),t.get('pb_kind'),'| practice',t.get('prac_best'),'| race',t.get('race_best'),'| qual',t.get('qual_best'))
