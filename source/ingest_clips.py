"""Best-lap video clips. Reads Grok's best-laps JSON if present: [{r,rt,vod,lap,time,start,end,pb,note}] (start/end = VOD seconds of the lap).
Usage: python3 -I source/ingest_clips.py [best-laps.json]"""
import json,sys
D=json.load(open('data.json')); t=[x for x in D['tracks'] if x['track']=='COTA'][0]
try: C=json.load(open(sys.argv[1]))['clips']
except Exception: C=[]
have={(c['vod'],c['lap']) for c in C}
if ('2944990579',7) not in have:
    C.append({'r':'M','rt':'Run 12','vod':'2944990579','lap':7,'time':99.463,'start':None,'end':None,'pb':True,'note':''})
t['clips']=C
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False); print(len(C),'clips')
