"""Apply Grokbot DE-31 lines v4 (smooth, dense, one target line + average line, pedal zones, lap script).
Draws Grok's points as sent: no snapping, no re-smoothing, no clamp. Each stitched-lap index i takes the v4 point at the arc
position where F[i] projects onto the v4 polyline. Writes C.fl tg/you/ftg/fyou/ptg and per-turn geo tg/you slices (styles p_<b|c|p|f>[_off]),
plus geo lap script and speeds. Supersedes smooth_lines.py / surface_split.py / fl_surface.py for the drawn lines (those only feed cl and art).
Order: ... fulllap.py -> ingest_v4.py -> ingest_de28.py -> ingest_markers.py -> combo.py -> build.py
Usage: python3 -I source/ingest_v4.py <json>"""
import json,sys,math
src=json.load(open(sys.argv[1])); D=json.load(open('data.json'))
t=[x for x in D['tracks'] if x['track']=='COTA'][0]; C=t['corners']; fl=C['fl']; F=fl['F']; n=fl['n']; G=C['geo']; st=fl['st']
PC={'brake':'b','coast / lift':'c','partial throttle':'p','full throttle':'f'}
def build(L):
    P=L['points']+[dict(L['points'][0])]; xy=[(p['x'],p['y']) for p in P]; m=len(xy)-1
    cum=[0.0]
    for i in range(1,len(xy)): cum.append(cum[-1]+math.hypot(xy[i][0]-xy[i-1][0],xy[i][1]-xy[i-1][1]))
    def proj(q,lo,hi):
        best=None
        for j in range(lo,hi):
            jj=j%m;ax,ay=xy[jj];bx,by=xy[jj+1];dx,dy=bx-ax,by-ay;L2=dx*dx+dy*dy or 1e-9
            u=max(0,min(1,((q[0]-ax)*dx+(q[1]-ay)*dy)/L2));d=math.hypot(q[0]-ax-u*dx,q[1]-ay-u*dy)
            if best is None or d<best[0]: best=(d,j,jj,u)
        return best
    b0=proj(F[0],0,m); j=b0[1]; out=[];maxd=0
    for i in range(n):
        b=proj(F[i],j-3,j+40); d,j,jj,u=b; maxd=max(maxd,d)
        ax,ay=xy[jj];bx,by=xy[jj+1];x=ax+u*(bx-ax);y=ay+u*(by-ay);nr=P[jj] if u<.5 else P[jj+1]
        out.append(([round(x,2),round(y,2)],nr))
    return out,maxd
T,dT=build(src['lines']['target']); A,dA=build(src['lines']['average'])
fl['tg']=[a[0] for a in T]; fl['you']=[a[0] for a in A]
fl['ftg']=''.join('2' if a[1]['surface']!='on_track' else '0' for a in T)
fl['fyou']=''.join('1' if a[1].get('read')=='no_read' else '0' for a in A)
fl['ptg']=''.join(PC.get(a[1]['pedal'],'f') for a in T)
print('stitched lap from v4: max distance F to v4 polyline m (target, average)',round(dT,1),round(dA,1))
def segs(P,flag,ped,kind):
    out=[];cur=[P[0]]
    def sty(k):
        if kind=='tg': return 'p_'+ped[k]+('_off' if flag[k]=='2' else '')
        return 'grey_dotted' if flag[k]=='1' else 'orange_dashed'
    cs=sty(0)
    for k in range(1,len(P)):
        s=sty(k)
        if s==cs: cur.append(P[k])
        else: cur.append(P[k]); out.append([cs,cur]); cur=[P[k]]; cs=s
    out.append([cs,cur]); return out
def nidx(q): return min(range(n),key=lambda i:(F[i][0]-q[0])**2+(F[i][1]-q[1])**2)
tt={x['turn']:x for x in src['lines']['target']['turns']}
for k,g in G.items():
    cl=g['cl']; a=nidx(cl[0]); b=nidx(cl[-1]); ln=(b-a)%n
    if ln>n//2: a,b=b,a; ln=(b-a)%n
    ix=[(a+q)%n for q in range(ln+1)]
    g['tg']={'s':segs([fl['tg'][i] for i in ix],[fl['ftg'][i] for i in ix],[fl['ptg'][i] for i in ix],'tg'),'a0':0.0,'st':st}
    g['you']={'s':segs([fl['you'][i] for i in ix],[fl['fyou'][i] for i in ix],None,'you'),'a0':0.0,'st':st}
    x=tt.get(k)
    if x:
        g['lap']=x.get('lap_script','')
        s=x.get('speeds') or {}
        g['spd']={'b':(s.get('brake_point') or {}).get('mph'),'a':(s.get('apex_min') or {}).get('mph'),'x':(s.get('exit') or {}).get('mph'),'y':s.get('your_best_min_mph')}
    print(k,len(ix),'idx',a,b,'lap script' if x else 'no v4 turn')
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
