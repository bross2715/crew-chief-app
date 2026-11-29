"""Apply Grokbot DE-30: the full-lap AVERAGE line becomes the 'You' line (raw_lines.json 'you' per turn), and the carousel target
is corrected to Grok's in-car read (s2680 -0.5, s2710 +0.3, s2770 -0.8) by shifting raw T16-T18 target points toward the outside.
Run after ingest_v2.py, before smooth_lines.py.  Usage: python3 -I source/ingest_v3.py <json>"""
import json,sys,math
src=json.load(open(sys.argv[1])); RAW=json.load(open('source/raw_lines.json')); D=json.load(open('data.json'))
t=[x for x in D['tracks'] if x['track']=='COTA'][0]; fl=t['corners']['fl']; F=fl['F']; n=len(F)
tn={x['turn']:x for x in src['turns']}
for k in RAW:
    sl=[['orange_dashed',[list(map(float,p)) for p in sg['pts']]] for sg in (tn.get(k,{}).get('segments') or []) if sg['style']!='average_no_read' and len(sg['pts'])>=2]
    if not sl:
        pp=[[float(q['x']),float(q['y'])] for q in (tn.get(k,{}).get('points') or [])]
        if len(pp)>=2: sl=[['orange_dashed',pp]]
    if sl: RAW[k]['you']={'s':sl}
    else: RAW[k].pop('you',None)
    print(k,'you pieces',len(sl),'pts',sum(len(q[1]) for q in sl))
# carousel target correction
HALF=7.5; KN=[(2650,0.0),(2680,0.65),(2710,1.38),(2740,0.7),(2770,0.0)]
def shift_for(s):
    if s<=KN[0][0] or s>=KN[-1][0]: return 0.0
    for (a,x),(b,y) in zip(KN,KN[1:]):
        if a<=s<=b: return x+(y-x)*(s-a)/(b-a)
def nearest(P):
    best=min(range(n),key=lambda i:(F[i][0]-P[0])**2+(F[i][1]-P[1])**2); return best
moved=0
tg=RAW['T16-T18']['tg']['s']
for sty,pts in tg:
    for p in pts:
        i=nearest(p); s=i*fl['st']; d=shift_for(s)
        if d==0: continue
        a=F[(i-3)%n];b=F[(i+3)%n];c=F[(i+9)%n];tx,ty=b[0]-a[0],b[1]-a[1];L=math.hypot(tx,ty) or 1;lx,ly=-ty/L,tx/L  # left normal
        cr=(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])  # >0 left turn: inside is left
        out=(-lx,-ly) if cr>0 else (lx,ly)
        p[0]+=out[0]*d*HALF;p[1]+=out[1]*d*HALF;moved+=1
print('carousel target points moved',moved)
json.dump(RAW,open('source/raw_lines.json','w'),separators=(',',':'))
