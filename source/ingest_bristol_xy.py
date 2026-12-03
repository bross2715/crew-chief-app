"""Bristol Track Coach data from Grokbot + ChatGPT overlay pack v2.
Usage: python3 -I source/ingest_bristol_xy.py TRACKER.json XY_POINTS.json LINES_V2.json OVERLAY_PACK_DIR
Writes tracks[Bristol].tc into data.json and Bristol.sec / secp / lb / cv into maps.json.
Sectors are the atlas 4 (S1 frontstretch, S2 T1-T2, S3 backstretch, S4 T3-T4). Reference = Pro Line (Pinnacle, best lap 15.157).
All lanes are Grok guesses from car-width reads; speeds at gates are HUD reads; dot station is a speed-integral guess."""
import json,sys,io,base64,math,os,statistics as st
from PIL import Image
TRK,XY,LV2,PACK=sys.argv[1:5]
T=json.load(open(TRK));X=json.load(open(XY));L2=json.load(open(LV2));M=json.load(open(os.path.join(PACK,'overlay_manifest.json')))
SK=['S1','S2','S3','S4']
# ---------- runs ----------
laps=[(s['id'],l) for s in T['sessions'] for l in s['laps']]
def okl(l): return l.get('clean') and not l.get('partial')
def meds(sel):
    out=[];bs=[]
    for k in SK:
        v=[l['sectors'][k] for i,l in sel if okl(l) and l.get('sectors',{}).get(k)]
        out.append(round(st.median(v),2));bs.append(round(min(v),2))
    return out,bs
def lapstats(sel):
    v=[l['lap_time_s'] for i,l in sel if okl(l)];return round(st.median(v),3),round(min(l['lap_time_s'] for i,l in sel if l.get('lap_time_s')),3)
names={'B%d'%i:'Test %d'%i for i in range(1,6)}
runs=[]
for s in T['sessions']:
    sel=[(s['id'],l) for l in s['laps']];C=T['comparison_tests_1_to_5'];i=s['id']
    runs.append({'id':i,'name':names.get(i,i),'date':s.get('date'),'med':C['lap_median'][i],'best':C['best'][i],'sm':[C[k+'_median'][i] for k in SK],'sb':[C[k+'_best'][i] for k in SK],'n':sum(1 for _,l in sel if okl(l))})
sm,sb=meds(laps);m,b=lapstats(laps);allr={'id':'all','name':'All tests','med':m,'best':b,'sm':sm,'sb':sb,'n':sum(1 for i,l in laps if okl(l))}
P=T['pro_line']['best_lap_sectors_s'];pro=[P[k] for k in SK]
# L35 sectors
L35=[l for i,l in laps if l['lap_id']=='B3-L35'][0]['sectors']
# ---------- sectors ----------
sp=lambda a,b:[a,b]
secs=[
 {'k':'S1','name':'Frontstretch','short':'FS','cover':'T4 exit gate to T1 entry gate, across the stripe','speeds':[['T4 exit',119.5,130],['Top speed',133,None]],
  'cue':'The T4 exit speed is the loss: about 119.5 mph at the gate against the Pro Line at 130. Stay low off T4 and squeeze the gas early. The inside-wall hits off T4 came from getting loose here, so it takes patience, not more gas.'},
 {'k':'S2','name':'Turns 1 and 2','short':'T1-T2','cover':'T1 entry gate to T2 exit gate','speeds':[['Slowest',106,110],['T2 exit',120,126]],
  'cue':'One lift, then 1 to 1.5 car widths off the yellow line. Your best lap (L35) carried 113 there. The Pro Line keeps its left tires on the yellow. Gas only as the wheel unwinds.'},
 {'k':'S3','name':'Backstretch','short':'BS','cover':'T2 exit gate to T3 entry gate','speeds':[['T2 exit',120,126],['T3 entry (L35)',120,131]],
  'cue':'Set by the drive off T2: 120 mph at the exit gate against 126. Soft partial gas while the wheel is still turned, then full as it unwinds. It got 0.07 s better from Test 3 to Test 4.'},
 {'k':'S4','name':'Turns 3 and 4','short':'T3-T4','cover':'T3 entry gate to T4 exit gate','speeds':[['Slowest',108,113],['T4 exit',119.5,130]],
  'cue':'Biggest loss on Test 5, about 0.27 s. You slow to 108 in the middle against the Pro Line at 113, then run flat before the gas. Your L35 line (1 to 1.5 car widths, 114 mph) was the right idea.'}]
for i,s in enumerate(secs): s['pro']=pro[i];s['l35']=L35[SK[i]]
# ---------- geometry ----------
B=M['boundary_samples_world']
def bnd(s):
    s%=1.0;f=s*800;i=int(f);j=min(i+1,800);t=f-i;a,b=B[i],B[j]
    return [[a[1][k]*(1-t)+b[1][k]*t for k in(0,1)],[a[2][k]*(1-t)+b[2][k]*t for k in(0,1)]]
def smooth(pts):
    if len(pts)<3:return ''.join(('M' if i==0 else 'L')+'%.1f,%.1f'%p for i,p in enumerate(pts))
    d='M%.1f,%.1f'%pts[0]
    for i in range(1,len(pts)-1):
        mx=(pts[i][0]+pts[i+1][0])/2;my=(pts[i][1]+pts[i+1][1])/2;d+='Q%.1f,%.1f %.1f,%.1f'%(pts[i][0],pts[i][1],mx,my)
    return d+'L%.1f,%.1f'%pts[-1]
def poly(st0,st1,n=60):
    ins=[];out=[]
    for i in range(n+1):
        e=bnd(st0+(st1-st0)*i/n);ins.append(tuple(e[0]));out.append(tuple(e[1]))
    return 'M'+' L'.join('%.1f,%.1f'%p for p in ins+out[::-1])+'Z'
SR={'S1':[(0.91013956,1.0),(0.0,0.08504349)],'S2':[(0.08504349,0.40088771)],'S3':[(0.40088771,0.59319501)],'S4':[(0.59319501,0.91013956)]}
secp={k:' '.join(poly(a,b) for a,b in v) for k,v in SR.items()}
surf=poly(0,1,400)
lb={k:X['sector_labels'][k]['label_xy'] for k in SK}
# line points by station for pins
def lp(line,s):
    P_=X['lines'][line]['points'];i=min(range(len(P_)),key=lambda j:abs(P_[j][0]-s));return [round(P_[i][2],1),round(P_[i][3],1)]
fixes=[
 {'s':2,'turn':'T2','t':'T2 exit: no gas on the wall','c':'Soft partial throttle while the wheel is still turned. Hold about 1.25 car widths to the gate, squeeze to full as the wheel unwinds, then out to the wall. If you touch the wall, wait half a beat.','e':'Test 1 L7 spin (gas on the wall, seen). Test 3 saves L40, L42, L43, L52 right after the T2 exit (no contact).','pin':lp('target_v1',0.41)},
 {'s':1,'turn':'T1','t':'T1 to T2 middle: one lift, low, carry 110+','c':'One lift at the same spot, then 1 to 1.5 car widths off the yellow line. Your best lap (L35) did this at 113 mph. The Pro Line keeps its left tires on the yellow.','e':'Typical laps run 2 to 3 car widths at about 107. L35 at 1 to 1.5 was 0.15 s faster.','pin':lp('target_v1',0.195)},
 {'s':3,'turn':'T3','t':'Copy T3 to T4 into T1 to T2','c':'T3 to T4 is your steadiest corner: 1 to 1.5 car widths, 114 mph at the slowest point, clean exit every lap. Run T1 to T2 the same way.','e':'Mid-corner speeds match the Pro Line. The gap is the exit.','pin':lp('target_v1',0.68)},
 {'s':0,'turn':'T4','t':'T4 exit: carry speed to the stripe','c':'Stay low off T4 (about 1.25 car widths) and squeeze the gas early. You are at 122 at the gate, the Pro Line is at 130.','e':'S3 and S1 are 0.38 s of the 0.66 s gap to the Pro Line (Grok, seen).','pin':lp('target_v1',0.9)}]
# ---------- corner views ----------
LN={'you':'you_typical','best':'you_L35','pro':'pro_pinnacle','tg':'target_v1'}
DOTS={'you':'test3-L35','pro':'pro-P1-15.157'}
dl={l['lap_id']:l for l in X['dots']['laps']}
def xf(m,x,y):
    r=m['world_to_asset'];return (r[0][0]*x+r[0][1]*y+r[0][2],r[1][0]*x+r[1][1]*y+r[1][2])
cv={}
for tn in('T1','T2','T3','T4'):
    m=M['turns'][tn];vb=m['viewBox'];ins=lambda a:-14<=a[0]<=vb[2]+14 and -14<=a[1]<=vb[3]+14
    d={}
    for k,ln in LN.items():
        pts=[xf(m,p[2],p[3]) for p in X['lines'][ln]['points']];keep=[a for a in pts if ins(a)]
        d[k]=smooth(keep)
    dd={}
    for k,lid in DOTS.items():
        rows=[(r[0],xf(m,r[3],r[4]),r[5]) for r in dl[lid]['samples']];keep=[r for r in rows if ins(r[1])]
        if not keep: dd[k]=[];continue
        t0=keep[0][0];dd[k]=[[round(r[0]-t0,2),round(r[1][0],1),round(r[1][1],1),r[2]] for r in keep]
    im=Image.open(os.path.join(PACK,'png','Bristol_%s.png'%tn)).convert('RGB').resize((800,600),Image.LANCZOS).quantize(48)
    bio=io.BytesIO();im.save(bio,'PNG',optimize=True)
    cv[tn]={'img':'data:image/png;base64,'+base64.b64encode(bio.getvalue()).decode(),'vb':vb,'l':d,'dots':dd,'zone':'A' if tn in('T1','T2') else 'B'}
Dm=json.load(open('maps.json'));b=Dm['Bristol']
# ---------- full lap (all lines + one dot each) ----------
FL={'l':{},'dots':{}}
for k,ln in LN.items():
    FL['l'][k]=smooth([(q[2],q[3]) for q in X['lines'][ln]['points']])
def rowsof(lid): return [(r[0],r[2],r[3],r[4],r[5]) for r in dl[lid]['samples']]
DL={'you':'test3-L51','best':'test3-L35','pro':'pro-P1-15.157'}
for k,lid in DL.items(): FL['dots'][k]=[[round(t,2),round(x,1),round(y,1),mph] for t,stn,x,y,mph in rowsof(lid)]
# Target has no observed lap: walk the target line on the Pro Line's station-time curve, stretched to a lap halfway between L35 and the Pro lap (illustrative only)
TP=X['lines']['target_v1']['points'];TLAP=round((15.813+15.157)/2,3);kk=TLAP/15.157
def tpt(stn):
    i=min(range(len(TP)),key=lambda j:abs(TP[j][0]-stn));return TP[i][2],TP[i][3]
FL['dots']['tg']=[[round(t*kk,2),round(tpt(stn)[0],1),round(tpt(stn)[1],1),None] for t,stn,x,y,mph in rowsof('pro-P1-15.157')]
FL['laps']={'you':15.914,'best':15.813,'pro':15.157,'tg':TLAP}
im=Image.open(os.path.join(PACK,'png','Bristol_full.png')).convert('RGB').resize((960,480),Image.LANCZOS).quantize(48)
bio=io.BytesIO();im.save(bio,'PNG',optimize=True);FL['img']='data:image/png;base64,'+base64.b64encode(bio.getvalue()).decode()
b['fl']=FL
xs=[v for r in B for v in (r[1][0],r[2][0])];ys=[v for r in B for v in (r[1][1],r[2][1])];b['bb']=[round(min(xs)-50),round(min(ys)-50),round(max(xs)-min(xs)+100),round(max(ys)-min(ys)+100)]
b['secp']=secp;b['surf']=surf;b['lb']=lb;b['cv']=cv
json.dump(Dm,open('maps.json','w'),separators=(',',':'),ensure_ascii=False)
# ---------- corners (lines v2) ----------
lanes={'T1-T2':{'usual':[2,3],'best':[1,1.5],'exit':[3,4],'wall':'L1, L2, L7 exit; L12 and L31 T2 exit'},'T3-T4':{'usual':[1,2],'best':[1,1.5],'exit':[2,3],'wall':'never on the wall'}}
corners=[]
for c in L2['corners']:
    k=c['corner'];fl=c['first_line']
    corners.append({'k':k,'name':'Turns 1 and 2' if k=='T1-T2' else 'Turns 3 and 4','s':1 if k=='T1-T2' else 3,'lift':c['lift'],'lane':lanes[k],'best_min':c['your_best_min_mph'],'med_min':c['median_min_mph'],'med_exit':c['median_exit_mph'],'ref':c.get('reference_lap'),'best_sector':c['best_sector_s'],'steps':[[a,v] for a,v in fl.items() if a!='no_go'],'nogo':fl.get('no_go')})
inc={'saves':'Loose saves, no contact (test 3 L40, L42, L43, L52): caught the slide off T2, lifted down the backstretch.','hits':'Wall contact, not saves (test 2 L18-19 and L21): loose off T4, hit the inside pit wall past the line. Stay against the outside wall to the lift point.'}
D=json.load(open('data.json'));bt=[t for t in D['tracks'] if t['track']=='Bristol'][0]
bt['tc']={'src':'Grokbot sector tracker (atlas 4 sectors, HUD speed integrated, about 0.15 s absolute, lap to lap about 0.05 s), tests 1 to 5, Dec 1. Reference is the Pinnacle Racing Pro Line best lap 15.157 (hood cam, his own setup).','src2':'Grokbot lines v2 and x/y points. Lanes are read from the chase cam in car widths, so lines are guesses; lift and apex speeds are read from the HUD.',
 'goal':T['pro_line']['practice_goal_s'],'proLap':T['pro_line']['lap'],'theory':None,'runs':runs,'all':allr,'sectors':secs,'fixes':fixes,'corners':corners,'inc':inc,
 'pending':'Tests 4 and 5 (wedge 48) are in. The lines and dots still come from Test 3 L35 until Grok registers the new best laps (Test 5 C4 15.710, Test 4 L24 15.753).','wedge':{'rows':[['Wedge 47.5',4,16.084,15.883],['Wedge 48 (test 4)',16,15.942,15.753],['Wedge 48 (test 5)',13,15.94,15.71]],'note':'Grok, clean laps. 48 is about 0.14 s better on the median, and both best laps are on it. It gains in T1-T2 and off T2. T3-T4 is about 0.05 s slower on 48, and the loose exits did not go away: 4 inside-wall hits off T4 and 1 loose off T2 into the wall.'}}

# ---------- controller and per-run setup notes (Brandon's words, Dec 1 evening) ----------
for r in bt['tc']['runs']:
    r['setup']={'B1':'Throttle Non Linear 70','B2':'Throttle Non Linear 70','B3':'Throttle Non Linear 70, wedge 47.5 late','B4':'Throttle Non Linear 80, wedge 47.5 then 48','B5':'Throttle Non Linear 80, wedge 48, AI cars off'}.get(r['id'])
bt['tc']['all']['setup']='Tests 1 to 3 at Throttle Non Linear 70, tests 4 and 5 at 80'
ct=bt['controller']
for row in ct['rows']:
    if row[0]=='Throttle Non Linear': row[1]=80
ct['note']="COTA custom values with Braking Strength 65 (Brandon's word). Throttle Non Linear went from 70 to 80 for the last two sessions, Tests 4 and 5 (Brandon's word, not visible on the video). An oval profile from a community guide (Steering Non Linear 50, Throttle and Brake Non Linear 100) is queued as a later A/B test. No Bristol specific controller values exist anywhere, so every value here is a test, not a recommendation."
bt['next_obj']="Throttle Non Linear 80 is loaded (Tests 4 and 5). Next: stop the loose exits off T4 and T2, and learn to run the top line as well as the bottom line (Brandon's words). Wedge is 48."

# ---------- new setups: tests 4 and 5 (Grokbot app outputs v2; Throttle Non Linear is Brandon's word) ----------
VALS="Springs 1410 / 1680 / 1087.5 / 1425, camber +5.0 / -6.0 / -2.0 / -2.0, sways F 1.00 R 0.750, wheel lock 7.50, brake bias 58%, RER 5.200, left 53.0%, nose 50.0%, Throttle Non Linear 80"
D['setups']=[x for x in D['setups'] if x.get('id') not in('BRI-05','BRI-06')]
D['setups'].append({'track':'Bristol','id':'BRI-05','lf':17.5,'rf':17.5,'lr':15.0,'rr':15.0,'wedge':'48.0','preset':None,'best_lap':15.753,'vals':VALS+' (seen in the garage at 0:50 of Test 4, with wedge 47.5 then; wedge 48.0 saved at 3:31)',
 'handling':"Test 4 stints B to D, wedge 47.5 to 48.0 at 3:31 (who changed it: can't tell). Throttle Non Linear 80 (Brandon). The loose backstretch moments off T2 stopped after the change. 3 wall contacts, all loose off T4 exit down to the inside pit wall (L19, L25, L32). RF wears about 1.0 to 1.1% a lap and runs far the hottest.",
 'status':'tested','band':'best 15.753 (L24), clean median 15.942 over 16 laps, stints B to D','verdict':'Best setup so far on the median, about 0.14 s better than wedge 47.5. T4 exit is still loose.'})
D['setups'].append({'track':'Bristol','id':'BRI-06','lf':17.5,'rf':17.5,'lr':15.0,'rr':15.0,'wedge':'48.0','preset':None,'best_lap':15.710,'vals':'Same as BRI-05 (guess: no car setup screen was opened in Test 5). Throttle Non Linear 80 (Brandon). AI cars in practice 10 to 0.',
 'handling':'Test 5, 22 timed laps, 13 clean. 0 saves, 3 contact incidents off T4 exit. Slowing more in the middle of T1-T2 (106 mph) and T3-T4 (108) than in Test 4, getting a little back off T2 (120 mph). Best C4 15.710 was a fresh-tire lap.',
 'status':'tested','band':'best 15.710 (C4), clean median 15.940 over 13 laps','verdict':'New best lap, but the typical lap is flat against Test 4. The T4 exit loose moments are the next fix.'})
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
print([ (r['id'],r['med'],r['best'],r['sm']) for r in runs],allr['sm'],pro,[len(v['l']['you']) for v in cv.values()],[ (k,len(v['dots']['you']),len(v['dots']['pro'])) for k,v in cv.items()],os.path.getsize('maps.json')//1000,'KB')
