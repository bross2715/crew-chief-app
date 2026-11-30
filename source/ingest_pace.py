"""Per-run pace stats (all laps and clean laps, mean and median) from the sector tracker into crew.runs[].pace.
Usage: python3 -I source/ingest_pace.py /home/claude/crew-chief-hq/feedback/cota-sector-tracker.json"""
import json,statistics as S,sys
T=json.load(open(sys.argv[1])); D=json.load(open('data.json'))
t=[x for x in D['tracks'] if x['track']=='COTA'][0]; c=t['crew']
MAP={'N24':'N24','B':'B','D':'D','E':'R27','G':'R7P','H':'R7R','I':'TW1','J':'TW2','K':'TW2','L':'TW3','M':'KT1','N':'KT2'}
LAPS={'J':range(1,8),'K':range(9,18)}
sess={s['id']:s for s in T['sessions']}
def ps(x):
    m,s=x.split(':'); return int(m)*60+float(s)
for r in c['runs']:
    p={}
    s=sess.get(MAP.get(r['id']))
    if s:
        ls=[l for l in s['laps'] if r['id'] not in LAPS or int(l['lap_id'].split('-L')[1]) in LAPS[r['id']]]
        a=[l['lap_time_s'] for l in ls if l.get('lap_time_s')]
        k=[l['lap_time_s'] for l in ls if l.get('lap_time_s') and l.get('clean')]
        p['na']=len(a); p['am']=round(S.mean(a),2); p['amed']=round(S.median(a),2)
        if k: p['nc']=len(k); p['cm']=round(S.mean(k),2); p['cmed']=round(S.median(k),2)
    cl=r.get('clean','')
    try:
        v=ps(cl.split(' ')[0])
        if 'cmed' not in p: p['cmed']=round(v,2)
    except Exception: pass
    r['pace']=p
    print(r['id'],r['tag'],p)
json.dump(D,open('data.json','w'),ensure_ascii=False)
