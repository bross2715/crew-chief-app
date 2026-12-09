#!/usr/bin/env python3
# PBR goal per track plus the split fastest laps. Run after the other ingests, before build.py. Safe to re-run.
import json
D=json.load(open('data.json'))
GOAL={'COTA':99.0}
# Practice bests the app had stale. Bristol: BRI-19 15.363 (practice race vs AI 102, HUD verified) beats the old 15.813.
PRAC={'Bristol':(15.363,'practice race vs AI 102, HUD verified (BRI-19)')}
BADQ=set()  # COTA 1:46.143 quali is what the game shows (Grok verified, lobby frame t=4330), so it stays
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
# Grok 2026-12-08 (feedback/GROKBOT-to-claude-2026-12-08-race-stats-and-setup-laps.md)
RS={'Bristol':dict(median=16.34,lap_rank=8,lap_of=12,med_note='Median of 177 of 250 laps read, traffic laps included. Rank is 8th of the 11 cars on the board, the 12th car is unknown.'),
    'COTA':dict(median=103.389,lap_rank=2,lap_of=15,med_note='Median of 20 of 48 laps read. Rank is 2nd of 13 cars on the board, 2 cars unknown.'),
    'Texas':dict(median=None,lap_rank=None,lap_of=12,med_note='Median and rank not confirmed, need the race 4 VOD.')}
for t in D['tracks']:
    if t['track'] in RS and t.get('league') is not None: t['league'].update(RS[t['track']])
for k,v in RS.items():
    h=((D.get('recaps') or {}).get(k) or {}).get('hub')
    if h is not None: h.update({x:v[x] for x in ('median','lap_rank','lap_of')})
# Bristol practice runs (Grok OCR, steady reads only, so counts are floors). nk = no clean share, scored on best and typical lap only.
for t in D['tracks']:
    if t['track']=='Bristol':
        t['pruns']=[{'id':'B17','kind':'practice','best':15.660,'pace':{'cm':16.139,'na':24,'nc':21,'nk':1}},
                    {'id':'B18','kind':'practice','best':15.870,'pace':{'cm':15.993,'na':12,'nc':12,'nk':1}},
                    {'id':'B19','kind':'practice','best':15.835,'pace':{'cm':16.105,'na':16,'nc':16,'nk':1}}]
# Race median lap and lap rank live on the track too (from the recap hub when it has them)
for t in D['tracks']:
    h=((D.get('recaps') or {}).get(t['track']) or {}).get('hub') or {}
    q=t.get('league')
    if q is not None:
        for k in ('median','lap_rank','lap_of'):
            if h.get(k) is not None and k not in q: q[k]=h[k]
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
for t in D['tracks']: print(t['track'],'fastest',t.get('pb'),t.get('pb_kind'),'| practice',t.get('prac_best'),'| race',t.get('race_best'),'| qual',t.get('qual_best'))
