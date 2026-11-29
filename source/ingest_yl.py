"""Short 'your line' coaching notes from Grok DE-35 (TW1 chase-cam lateral reads), shown on the Fix cards. Run after ingest_v4.py.
Usage: python3 -I source/ingest_yl.py"""
import json
YL={'T15':'After the apex stay tight on the inside through the exit, like your L12 and L18 to L20 laps (about 0.25 s quicker through T13 to T15). Now you drift to mid-track at the apex.',
'T20':'After the apex unwind and let it run out to the red exit paint. You finish mid-road, about a lane short. Free speed onto the front straight.',
'T1':'A touch closer to the inside at the apex, then let it run out to the exit curb (you stopped using it).',
'T19':'Good: you stay off the inside strip now. Let the exit open up a little less wide.',
'6A':'Apex is right on. Aim the exit at the red paint every lap, not just some.',
'T5':'T5 line is spot on. Use a bit more of the T3 curb in the esses.'}
D=json.load(open('data.json')); G=[t for t in D['tracks'] if t['track']=='COTA'][0]['corners']['geo']
for k,v in YL.items():
    if k in G: G[k]['yl']=v
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False); print('yl set',[k for k in YL if k in G])
