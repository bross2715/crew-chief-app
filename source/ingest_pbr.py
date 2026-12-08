#!/usr/bin/env python3
# PBR goal per track. Run after the other ingests, before build.py.
# goal = the lap the PBR pace scores are measured against. Falls back to track target in the app.
import json
D=json.load(open('data.json'))
GOAL={'COTA':99.0}
for t in D['tracks']:
    if t['track'] in GOAL: t['goal']=GOAL[t['track']]
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
print('pbr goals ok')
