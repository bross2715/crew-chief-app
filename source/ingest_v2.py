"""Apply Grokbot DE-29 lines v2 (target line running onto curbs and runoff). Updates source/raw_lines.json 'tg' per turn
(own segments, or the chain through the esses / stadium / final corners), and data.json geo: cue, off_track note, do_not_touch.
Then run smooth_lines.py, surface_split.py, fulllap.py, fl_surface.py, ingest_markers.py, combo.py, build.
Usage: python3 -I source/ingest_v2.py <json>"""
import json,sys,math
src=json.load(open(sys.argv[1])); RAW=json.load(open('source/raw_lines.json')); D=json.load(open('data.json'))
t=[x for x in D['tracks'] if x['track']=='COTA'][0]; C=t['corners']; G=C['geo']
CHAIN={'esses_T2_to_T6':['T2','T3','T4','T5','T6'],'stadium_T12_to_T15':['T12','T13','T14','T15'],'final_T19_to_T20':['T19','T20']}
chains={c['chain']:c for c in src['chains'] if c['line']=='target'}
def seg_list(segs): return [['green_solid',[list(map(float,p)) for p in s['pts']]] for s in segs if len(s['pts'])>=2]
tr={x['turn']:x for x in src['turns']}
used={}
for ck,members in CHAIN.items():
    sl=seg_list(chains[ck]['segments'])
    for m in members: used[m]=sl
for k,x in tr.items():
    if k not in RAW: continue
    sl=used.get(k) or seg_list(x['target'].get('segments') or [])
    if not sl: print(k,'no v2 target segments, keeping old'); continue
    RAW[k]['tg']={'s':sl}
    print(k,'raw tg pieces',len(sl),'pts',sum(len(p[1]) for p in sl),'chain' if k in used else 'own')
    g=G[k]; g['cue']=x['driver_cue']; g['dnt']=x['do_not_touch']; g['ota']=x['off_track_allowed_where']
json.dump(RAW,open('source/raw_lines.json','w'),separators=(',',':'))
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
