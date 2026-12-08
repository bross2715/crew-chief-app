#!/usr/bin/env python3
# PBR goal per track. Run after the other ingests, before build.py.
# goal = the lap the PBR pace scores are measured against. Falls back to track target in the app.
import json
D=json.load(open('data.json'))
GOAL={'COTA':99.0}
# Best laps the app had stale. Bristol: BRI-19 15.363 (practice race vs AI 102, HUD verified) beats the old 15.813.
PB={'Bristol':(15.363,'practice race vs AI 102, HUD verified (BRI-19)')}
for t in D['tracks']:
    if t['track'] in GOAL: t['goal']=GOAL[t['track']]
    if t['track'] in PB: t['pb'],t['pb_status']=PB[t['track']]
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
print('pbr goals ok')
