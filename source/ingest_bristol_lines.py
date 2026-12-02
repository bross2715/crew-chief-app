"""Adds Bristol corner views (cv) to maps.json: ChatGPT turn art + estimated You / Target lines.
Usage: python3 -I source/ingest_bristol_lines.py /path/to/overlay_pack_dir
Lines are ESTIMATES built from Grokbot lane reads (car widths off the yellow line, ~6 across).
Replace the knot tables with real registered points when Grokbot sends them."""
import json,sys,io,base64,math,os
from PIL import Image
P=sys.argv[1]
M=json.load(open(os.path.join(P,'overlay_manifest.json')))
B=M['boundary_samples_world']  # [station,[ix,iy],[ox,oy]]
def edge(s):
    s%=1.0;f=s*800;i=int(f);j=min(i+1,800);t=f-i
    a,b=B[i],B[j]
    return [[a[1][k]*(1-t)+b[1][k]*t for k in (0,1)],[a[2][k]*(1-t)+b[2][k]*t for k in (0,1)]]
def lane_at(knots,s):
    if s<=knots[0][0]:return knots[0][1]
    for (s0,w0),(s1,w1) in zip(knots,knots[1:]):
        if s0<=s<=s1:
            t=(s-s0)/(s1-s0);t=(1-math.cos(math.pi*t))/2
            return w0+(w1-w0)*t
    return knots[-1][1]
# lane = car widths off the yellow line (0) toward the wall (6). Zone A = T1-T2, zone B = T3-T4. Estimates.
K={'A':{'you':[(.085,5.4),(.14,3.8),(.20,2.6),(.30,2.4),(.36,3.0),(.401,3.6),(.46,3.8)],
        'tg': [(.085,5.4),(.14,3.2),(.20,1.6),(.30,1.25),(.36,2.2),(.401,2.8),(.46,3.4)]},
   'B':{'you':[(.54,5.4),(.593,5.4),(.65,3.0),(.72,1.6),(.80,1.5),(.86,2.2),(.91,2.6),(.97,3.0)],
        'tg': [(.54,5.4),(.593,5.4),(.65,2.8),(.72,1.3),(.80,1.2),(.86,2.0),(.91,2.5),(.97,3.2)]}}
Z={'T1':'A','T2':'A','T3':'B','T4':'B'}
def xf(m,x,y):
    r=m['world_to_asset'];return (r[0][0]*x+r[0][1]*y+r[0][2],r[1][0]*x+r[1][1]*y+r[1][2])
out={}
for tn,z in Z.items():
    m=M['turns'][tn];vb=m['viewBox']
    d={}
    for key in ('you','tg'):
        kn=K[z][key];s0,s1=kn[0][0],kn[-1][0];pts=[]
        n=240
        for i in range(n+1):
            s=s0+(s1-s0)*i/n;ie,oe=edge(s);w=min(5.7,max(.2,lane_at(kn,s)))/6
            x=ie[0]+(oe[0]-ie[0])*w;y=ie[1]+(oe[1]-ie[1])*w
            a=xf(m,x,y);pts.append((s,a))
        inside=[(s,a) for s,a in pts if -20<=a[0]<=vb[2]+20 and -20<=a[1]<=vb[3]+20]
        d[key]=' '.join(('M' if i==0 else 'L')+'%.1f,%.1f'%a for i,(s,a) in enumerate(inside))
    im=Image.open(os.path.join(P,'png','Bristol_%s.png'%tn)).convert('RGB').resize((800,600),Image.LANCZOS).quantize(48)
    bio=io.BytesIO();im.save(bio,'PNG',optimize=True)
    out[tn]={'img':'data:image/png;base64,'+base64.b64encode(bio.getvalue()).decode(),'vb':vb,'you':d['you'],'tg':d['tg'],'zone':z}
D=json.load(open('maps.json'))
D['Bristol']['cv']=out
json.dump(D,open('maps.json','w'),separators=(',',':'),ensure_ascii=False)
print({k:(len(v['img'])//1000,len(v['you'])) for k,v in out.items()},len(json.dumps(D))//1000,'KB')
