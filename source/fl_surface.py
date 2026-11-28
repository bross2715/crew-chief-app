"""Mark stitched-lap target points that sit off the asphalt (flag '2' in fl.ftg). Run after fulllap.py, before combo.py.
Usage: python3 -I source/fl_surface.py"""
import json,sys
sys.path.insert(0,'source')
from surface_split import on_asphalt,flags
D=json.load(open('data.json')); t=[x for x in D['tracks'] if x['track']=='COTA'][0]; fl=t['corners']['fl']
f=list(fl['ftg']); P=fl['tg']; off=flags(P,minrun=4); c=0
for i,o in enumerate(off):
    if o and f[i]=='0': f[i]='2'; c+=1
fl['ftg']=''.join(f); json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False); print('lap pts off asphalt',c,'of',len(P))
