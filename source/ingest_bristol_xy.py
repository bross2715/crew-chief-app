"""Bristol Track Coach data from Grokbot + ChatGPT overlay pack v2.
Usage: python3 -I source/ingest_bristol_xy.py TRACKER.json XY_POINTS.json LINES_V2.json OVERLAY_PACK_DIR
Writes tracks[Bristol].tc into data.json and Bristol.sec / secp / lb / cv into maps.json.
Sectors are the atlas 4 (S1 frontstretch, S2 T1-T2, S3 backstretch, S4 T3-T4). Reference = Pro Line (Pinnacle, best lap 15.157).
All lanes are Grok guesses from car-width reads; speeds at gates are HUD reads; dot station is a speed-integral guess."""
import json,sys,io,base64,math,os,statistics as st
from PIL import Image
TRK,XY,LV2,PACK=sys.argv[1:5];XY2=sys.argv[5] if len(sys.argv)>5 else None;XY3=sys.argv[6] if len(sys.argv)>6 else None
T=json.load(open(TRK));X=json.load(open(XY));L2=json.load(open(LV2));M=json.load(open(os.path.join(PACK,'overlay_manifest.json')))
SK=['S1','S2','S3','S4']
BEST='you_L35';BESTDOT='test3-L35';BESTLAP=15.813
if XY2:
    X2=json.load(open(XY2));X['lines']['you_B9_15571']=X2['lines']['you_B9_15571'];X['dots']['laps'].append([d for d in X2['dots']['laps'] if d['lap_id']=='B9-15.571'][0]);BEST='you_B9_15571';BESTDOT='B9-15.571';BESTLAP=15.571
TOP=None
if XY3:
    X3=json.load(open(XY3));X['lines']['you_top_best']=X3['lines']['you_top_best'];X['dots']['laps'].append([d for d in X3['dots']['laps'] if d['lap_id']=='B9-3358-15.636'][0]);TOP=X3['top_vs_bottom'];PPR=X3['pro_top_reference']
# ---------- runs ----------
laps=[(s['id'],l) for s in T['sessions'] for l in s['laps']]
def okl(l): return l.get('clean') and not l.get('partial')
def meds(sel):
    out=[];bs=[]
    for k in SK:
        v=[l['sectors'][k] for i,l in sel if okl(l) and (l.get('sectors') or {}).get(k)]
        out.append(round(st.median(v),2));bs.append(round(min(v),2))
    return out,bs
def lapstats(sel):
    v=[l['lap_time_s'] for i,l in sel if okl(l)];return round(st.median(v),3),round(min(l['lap_time_s'] for i,l in sel if l.get('lap_time_s')),3)
NM={'B1':'Test 1','B2':'Test 2','B3':'Test 3','B4':'Test 4','B5':'Test 5','B6':'Test 6 race','B7':'Test 7 race','B8':'Test 8 race','B9':'Test 9 race','B10':'Test 10','B11':'Test 11','B12':'Test 12','B13':'Test 13','B14':'Test 14','B15':'Test 15 brake block','B16':'Test 16 race (AI 103)','HOT-1':'Hot lap clip'}
C=T['comparison_tests_1_to_6']
def racerun(sess):
    ls=[l for l in sess['laps'] if l.get('lap_time_s')]
    t=[l['lap_time_s'] for l in ls]
    sm_=[];sb_=[]
    for k in SK:
        v=[l['sectors'][k] for l in ls if (l.get('sectors') or {}).get(k)]
        sm_.append(round(st.median(v),2));sb_.append(round(min(v),2))
    return {'med':round(st.median(t),3),'best':round(min(t),3),'sm':sm_,'sb':sb_,'n':len(t)}
runs=[]
for s_ in T['sessions']:
    i=s_['id'];sel=[(i,l) for l in s_['laps']]
    if i in C['lap_median']:
        r={'id':i,'name':NM.get(i,i),'date':s_.get('date'),'med':C['lap_median'][i],'best':C['best'][i],'sm':[C[k+'_median'][i] for k in SK],'sb':[C[k+'_best'][i] for k in SK],'n':sum(1 for _,l in sel if okl(l))}
    elif i in ('B10','B11','B12','B13','B14','B15','HOT-1'):
        m_,b_=lapstats(sel);sm_,sb_=meds(sel)
        r={'id':i,'name':NM.get(i,i),'date':s_.get('date'),'med':m_,'best':b_,'sm':sm_,'sb':sb_,'n':sum(1 for _,l in sel if okl(l))}
    elif i=='B16':
        m_,b_=lapstats(sel);sm_,sb_=meds(sel)
        r={'id':i,'name':NM.get(i,i),'date':s_.get('date'),'race':True,'med':m_,'best':b_,'sm':sm_,'sb':sb_,'n':sum(1 for _,l in sel if okl(l))}
    else:
        r=dict({'id':i,'name':NM.get(i,i),'date':s_.get('date'),'race':True},**racerun(s_))
    runs.append(r)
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
LN={'you':'you_typical','best':BEST,'pro':'pro_pinnacle','tg':'target_v1','top':'you_top_best'}
DOTS={'you':BESTDOT,'pro':'pro-P1-15.157','top':'B9-3358-15.636'}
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
DL={'you':'test3-L51','best':BESTDOT,'pro':'pro-P1-15.157','top':'B9-3358-15.636'}
for k,lid in DL.items(): FL['dots'][k]=[[round(t,2),round(x,1),round(y,1),mph] for t,stn,x,y,mph in rowsof(lid)]
# Target has no observed lap: walk the target line on the Pro Line's station-time curve, stretched to a lap halfway between L35 and the Pro lap (illustrative only)
TP=X['lines']['target_v1']['points'];TLAP=round((BESTLAP+15.157)/2,3);kk=TLAP/15.157
def tpt(stn):
    i=min(range(len(TP)),key=lambda j:abs(TP[j][0]-stn));return TP[i][2],TP[i][3]
FL['dots']['tg']=[[round(t*kk,2),round(tpt(stn)[0],1),round(tpt(stn)[1],1),None] for t,stn,x,y,mph in rowsof('pro-P1-15.157')]
FL['laps']={'top':15.636,'you':15.914,'best':BESTLAP,'pro':15.157,'tg':TLAP}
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
bt['tc']={'src':'Grokbot sector tracker (atlas 4 sectors, HUD speed integrated, about 0.15 s absolute, lap to lap about 0.05 s), tests 1 to 16 and a hot lap, Dec 1 to 4 (tests 6 to 9 and 16 are races with AI traffic, tests 6 to 9 at 2x tire wear, all timed laps, sector splits guess grade). Reference is the Pinnacle Racing Pro Line best lap 15.157 (hood cam, his own setup).','src2':'Grokbot lines v2 and x/y points. Lanes are read from the chase cam in car widths, so lines are guesses; lift and apex speeds are read from the HUD.',
 'goal':T['pro_line']['practice_goal_s'],'proLap':T['pro_line']['lap'],'theory':None,'runs':runs,'all':allr,'sectors':secs,'fixes':fixes,'corners':corners,'inc':inc,
 'pending':'Also in: DALE B17 to B19 (best 15.660, 15.870, 15.835) and the 50% race vs 102 AI, P14, best 15.363 on the HUD, setup left 15 and right 17.5 at wedge 47. Tests 1 to 16 and a hot lap are in. Test 15 added the brake block (Dead Zone 0, Non Linear 50, Overshoot 50, Strength 60). Test 16 is the AI 103 race, 200 laps with traffic and cautions, started on Quick Setup neutral. Its best, 15.551 on the HUD read by Grok (you said 15.546), came right after a caution on what looks like fresh tires. The hot lap, left 15 and right 17.5 at wedge 47 (your word, not seen), is 15.638 and is one lap. Your 17.5 all four run was not recorded and is not logged. Grok DE-55: time from the lift to the throttle does not decide lap time (correlation 0.17, and the 15.638 lap had the longest pickup, 4.6 s). What costs time is speed through the middle of T1 and T2 (109 to 113 mph on the quick laps, 103 on the slow ones) and the T2 exit (118 to 120). Grok DE-56: every stint loses 0.2 to 0.6 s from first to last lap, mostly in S2 and S4. The quick race laps are the first four after a stop (15.55 to 15.72). Test 12 was meant as 60 against 65 but the 60 was not saved, so it is a second 65 run. Test 14 is the first saved 60. Tests 10 and 11 are solo practice on the new controller profile (dead zone 0 then 25). Tests 6 to 9 are races with traffic, so their medians are not like for like with the practice runs. The Best lap line and dot are now the Test 9 15.571 lap (Grok, lanes about +/-0.5 car width, many knots read, 4 of 18 carried from L35). You (typical) is still Test 3 L51 and the Target dot is illustrative. Lines for the 15.648 laps and Test 6 R8 are low confidence and not shown.','wedge':{'rows':[['Wedge 47.5 (practice)',4,16.084,15.883],['Wedge 48 (test 4)',16,15.942,15.753],['Wedge 48 (test 5)',13,15.94,15.71],['Wedge 48 (test 6 race)',6,15.91,15.669],['Practice 46.0 (test 11)',2,16.06,16.006],['Practice 46.5 (test 11)',17,16.089,15.732],['Practice 47.0 (test 11)',9,16.046,15.726],['Practice 47.0 (test 10)',12,16.27,16.107],['Practice 47.0 (test 15)',14,16.001,15.679],['Race 45.0',8,16.069,15.636],['Race 45.5',26,16.193,15.61],['Race 46.0',15,16.035,15.769],['Race 46.5',16,16.138,15.75],['Race 47.0',26,16.024,15.571],['Race 47.5',8,15.978,15.779],['Race 48.0',7,16.026,15.745],['Race 49.0',19,16.189,15.798],['Race 50.0',28,16.114,15.833],['Race 50.5',27,16.125,15.654]],'note':'Practice rows are clean laps only. Tests 10 and 11 use the new controller profile, test 10 with Steering Dead Zone 0. Race rows (tests 7 to 9) are all timed laps with traffic and 2x tire wear, so they run about 0.1 to 0.2 s slower. Wedge from 45 to 50.5 did not move the median: 15.98 to 16.19 in every stint. Wedge is not the lever. The best lap of the whole run, 15.571, was at 47.0. The loose exits off T2 and T4 showed up at every wedge value.'}}

# ---------- controller and per-run setup notes (Brandon's words, Dec 1 to 3) ----------
TNL={'B1':'70','B2':'70','B3':'70','B4':'80','B5':'80','B6':'80','B7':'80','B8':'80','B9':'65','B10':'65','B11':'65','B12':'65','B13':'65','B14':'60','B15':'60','B16':'60','HOT-1':'60'}
SU={'B1':'Throttle Non Linear 70','B2':'Throttle Non Linear 70','B3':'Throttle Non Linear 70, wedge 47.5 late','B4':'Throttle Non Linear 80, wedge 47.5 then 48','B5':'Throttle Non Linear 80, wedge 48, AI cars off',
 'B6':'Throttle Non Linear 80, wedge 48 (Brandon, no screen). Online race, 2x wear, traffic','B7':'25% Loose preset, Throttle Non Linear 80, wedge 48 to 50.5 in the pits. Online race, 2x wear','B8':'25% Loose preset, Throttle Non Linear 80, wedge 49 (heard) to 49.0 (pit screen). Same race continued','B9':'Throttle Non Linear 65 (Brandon), wedge 48 down to 45 in the pits. Online race, 2x wear','B10':'Profile 1: documented baseline controller plus Throttle Non Linear 65 and Steering Dead Zone 0 (Brandon, not on a screen). Wedge 47.0, 15 psi all around, solo practice','B11':'Profile 1 with Steering Dead Zone 25 (Brandon), Throttle Non Linear 65 (Brandon). Wedge 47.0, then 46.0, then 46.5, 15 psi all around, solo practice','B12':'Profile 1, Throttle Non Linear 65 (screen seen at 2:40). A 65 to 60 edit was NOT saved, so this was not a 60 against 65 test. Wedge 47.0, 15 psi all around, solo practice, two stints','B13':'Throttle Non Linear 65 (Brandon). Wedge 47.0, 15 psi all around, solo practice, two stints, 47 laps','B14':'Throttle Non Linear 60, SAVED (controller screen seen after the change). Wedge 47.0, 15 psi all around, solo practice, one stint'}
SU.update({'B15':'Test 15: Profile 1 with the brake block (Dead Zone 0, Non Linear 50, Overshoot 50, Strength 60), Throttle Non Linear 60, Steering Dead Zone 25. Wedge 47.0, 15 psi all four. Solo practice',
 'B16':'AI 103 race, 200 laps, traffic and cautions. Started on Quick Setup neutral (seen). Custom pressures and wedge not shown in the video; you said the fast stint was 15 psi all four, wedge 47. Whether the brake block was on is unknown. Clean laps only',
 'HOT-1':'Hot lap clip, one lap. Left 15, right 17.5, wedge 47 (your word, not shown in the clip)'})
for r in bt['tc']['runs']: r['setup']=SU.get(r['id'])
bt['tc']['all']['setup']='Tests 1 to 3 at Throttle Non Linear 70, tests 4 to 8 at 80, tests 9 to 13 at 65, tests 14 to 16 at 60. A later neutral run at 90 had no video and is not logged.'
ct=bt['controller']
BASE={'Steering Non Linear':'15','Steering Dead Zone':'25','Steering Overshoot':'0','Speed Sensitive Range':'25','Speed Sensitive Non Linear':'100','Reduce Dampening':'60','Braking Rate':'35','Braking Non Linear':'35','Braking Dead Zone':'20','Braking Overshoot':'0','Braking Strength':'100','Throttle Rate':'100','Throttle Non Linear':'65','Throttle Dead Zone':'0','Throttle Overshoot':'0'}
for row in ct['rows']:
    row[1]=('60 (chosen after test 14)' if row[0]=='Throttle Non Linear' else BASE.get(row[0],'not read'))
BR={'Braking Non Linear':'50 (Test 15, was 35)','Braking Dead Zone':'0 (Test 15, was 20)','Braking Overshoot':'50 (Test 15, was 0)','Braking Strength':'60 (Test 15, was 100)'}
for row in ct['rows']:
    if row[0] in BR: row[1]=BR[row[0]]
ct['status']='Profile 1. Brake block seen on the controller screen in Test 15 (Grok): Dead Zone 0, Non Linear 50, Overshoot 50, Strength 60. Throttle Non Linear 60, Steering Dead Zone 25. No controller screen in the AI race, so whether the block stayed on is unknown'
ct['note']="Brandon loaded the documented baseline from your COTA screenshots, plus Throttle Non Linear 65. Steering Dead Zone was 0 in Test 10 and 25 from Test 11 on (his word). Throttle Non Linear is now 60, chosen after Test 14 (first six median 15.745 against 16.00 to 16.14 at 65). Brandon made the call and is not rerunning the test. Grok read these values off his photos of the controller screen, taken after Test 11, so they match Test 11 and the dead zone 0 of Test 10 is still his word. Dead zone 25 ran about 0.2 s a lap faster than 0 at wedge 47 (median 16.046 against 16.270) with no spin, one run each. Throttle Non Linear history, all his words: 70 (tests 1 to 3), 80 (tests 4 to 8), 65 (tests 9 to 11). Bristol and COTA will not want the same settings."
bt['next_obj']="Next test: left 15 and right 17.5 psi, wedge 47, brake block on, 15 to 20 clean laps in one stint, recorded, with the garage screen shown, Save confirmed and the four tire wear percentages at the end. Grok compares it with Test 15. Tires are the pace problem: every stint loses 0.2 to 0.6 s, so fresh tires beat any setup change so far. Drive for speed through the middle of T1 and T2 (109 to 113 mph) and a clean T4 exit, not for an early throttle pickup. Keep Throttle Non Linear 60, dead zone 25, wedge 47."

# ---------- setups: tests 4 to 9 (Grokbot app outputs v2; Throttle Non Linear is Brandon's word) ----------
VALS="Springs 1410 / 1680 / 1087.5 / 1425, camber +5.0 / -6.0 / -2.0 / -2.0, sways F 1.00 R 0.750, wheel lock 7.50, brake bias 58%, RER 5.200, left 53.0%, nose 50.0%, Throttle Non Linear 80"
D['setups']=[x for x in D['setups'] if x.get('id') not in('BRI-05','BRI-06','BRI-07','BRI-08','BRI-09','BRI-10','BRI-11','BRI-12','BRI-13','BRI-14','BRI-15','BRI-16','BRI-17','BRI-18','BRI-19')]
D['setups'].append({'track':'Bristol','id':'BRI-05','lf':17.5,'rf':17.5,'lr':15.0,'rr':15.0,'wedge':'48.0','preset':None,'best_lap':15.753,'vals':VALS+' (seen in the garage at 0:50 of Test 4, with wedge 47.5 then; wedge 48.0 saved at 3:31)',
 'handling':"Test 4 stints B to D, wedge 47.5 to 48.0 at 3:31 (who changed it: can't tell). Throttle Non Linear 80 (Brandon). The loose backstretch moments off T2 stopped after the change. 3 wall contacts, all loose off T4 exit down to the inside pit wall (L19, L25, L32). RF wears about 1.0 to 1.1% a lap and runs far the hottest.",
 'status':'tested','band':'best 15.753 (L24), clean median 15.942 over 16 laps, stints B to D','verdict':'Best setup so far on the median, about 0.14 s better than wedge 47.5. T4 exit is still loose.'})
D['setups'].append({'track':'Bristol','id':'BRI-06','lf':17.5,'rf':17.5,'lr':15.0,'rr':15.0,'wedge':'48.0','preset':None,'best_lap':15.669,'vals':'Same as BRI-05 (Test 5: no setup screen opened, so a guess). Test 6 audio heard "48 wedge 17 front 15 back". Throttle Non Linear 80 (Brandon).',
 'handling':'Tests 5 and 6, same setup (Brandon: Test 6 was just the next run). Test 5: 22 timed laps, 13 clean, 3 contact incidents off T4 exit. Test 6 race: 6 clean laps, best 15.669, clean median 15.91, tight in the middle and slow off the exits, then a snap off T2 into the backstretch wall (R19). Mid-corner speeds 4 mph above Tests 4 and 5, exits 3 to 5 mph under the Pro Line.',
 'status':'tested','band':'best 15.669 (Test 6 R8), Test 5 best 15.710, clean median 15.91 to 15.94','verdict':'Fast mid-corner, no exit speed, still loose when the gas goes down.'})
D['setups'].append({'track':'Bristol','id':'BRI-07','lf':15.0,'rf':15.0,'lr':15.0,'rr':15.0,'wedge':'49.0','preset':'25% Loose','best_lap':15.648,'vals':"Online lobby: MY SETUP 25% LOOSE (seen), the preset's own values were never on screen. Wedge by pit screen: 48.0, 48.5, 50.5, 49.0, 50.0, then 49.0 at the Test 8 stop. Pressures are Brandon's word (49 wedge, 15 psi all around); Grok heard 17.5 right and 15 left at the first stop. Throttle Non Linear 80.",
 'handling':"Tests 7 and 8, one long race, wedge changed in the pits 48.0 to 50.5 and back. Median lap 16.11 to 16.19 at every wedge value, no clear trend. A 15.648 lap is listed in both Test 7 (stint 7B, wedge 48.5 seen on the pit screen) and Test 8 (stint 8F at 12:25, wedge not on a screen, 49 heard), plus a 15.651 in 8F; Grok's lap list and its stint table disagree on Test 8's best (15.743), so which wedge the 15.648 was on is not settled. Brandon says it was 49 to 50. Brandon said he is so loose off the corner from over driving, and the car wants to drive on the apron when he gets on the gas.",
 'status':'tested','band':'best 15.648 (Tests 7 and 8, wedge not settled), median 16.11 to 16.19, 25% Loose preset','verdict':'Wedge moves did not change the pace. The loose exit stayed.'})
D['setups'].append({'track':'Bristol','id':'BRI-08','lf':None,'rf':None,'lr':None,'rr':None,'wedge':'47.0','preset':None,'best_lap':15.571,'vals':"Online race, race-time setup label never shown. Wedge by pit screen: 48.0, 47.5, 47.0, 46.5, 46.0, 45.5, 45.0. Pressures partly heard at the start ('15 with a 17.5 right'), not on a screen. Throttle Non Linear 65 (Brandon).",
 'handling':"Test 9, 106 timed laps. Best lap 15.571 at wedge 47.0 (S2 as fast as the Pro Line, T3-T4 +0.17 s). Median 15.98 to 16.19 at every wedge from 45.0 to 48.0. Heard: tight in the middle of the turn, looser out of the corners, tapping the pit wall.",
 'status':'tested','band':'best 15.571 at wedge 47.0, stint median 16.02 over 26 laps, Throttle Non Linear 65','verdict':'Best lap of all nine tests, but the typical lap is still 16.0. The gap between best and typical is consistency, not wedge.'})
D['setups'].append({'track':'Bristol','id':'BRI-09','lf':15.0,'rf':15.0,'lr':15.0,'rr':15.0,'wedge':'47.0','preset':None,'best_lap':16.107,'vals':"Garage screen at 0:00 of Test 10 (seen): SETUP 1 (CUSTOM), wedge 47.0, 15.0 psi all four, sways F 1.00 R 0.750, wheel lock 7.50, brake bias 58%, rear end 5.200, left 53.0%, nose 50.0%. Controller Profile 1 with Steering Dead Zone 0 and Throttle Non Linear 65 (Brandon).",
 'handling':'Test 10, solo daylight practice, 14 timed laps, 12 clean. One spin at the T2 exit on L2 with throttle on the exit. Lift to throttle after T1 about 3.7 s. Slow exits at 101 to 113 mph on three laps.',
 'status':'tested','band':'best 16.107, clean median 16.270 over 12 laps','verdict':'Slowest practice of the project. Controller reset plus Steering Dead Zone 0 did not help.'})
D['setups'].append({'track':'Bristol','id':'BRI-10','lf':15.0,'rf':15.0,'lr':15.0,'rr':15.0,'wedge':'47.0','preset':None,'best_lap':15.726,'vals':"Garage screens read 3 times in Test 11 (seen): wedge 47.0, then 46.0, then 46.5, 15.0 psi all four every time, everything else unchanged as in BRI-09. Controller Profile 1 with Steering Dead Zone 25 and Throttle Non Linear 65 (Brandon).",
 'handling':'Test 11, solo daylight practice, 30 timed laps, 28 clean. No spin, no pit wall hit. One scrape of the outside wall on the first lap after a restart (L12). Median 16.046 at wedge 47.0, 16.089 at 46.5, 16.060 at 46.0 (2 laps): no wedge effect. Both long stints faded 0.2 to 0.3 s after about six laps. Lift to throttle after T1 about 3.8 s.',
 'status':'tested','band':'best 15.726, clean median 16.078 over 28 laps','verdict':'Steering Dead Zone 25 beat 0 by about 0.2 s at the same wedge. Still 0.5 s off the 15.571 lap. Keep 25.'})
def _sp(sel,keys):
    v=[]
    for i,l in sel:
        a=l.get('atlas_speeds_mph') or {}
        for k in keys:
            x=a.get(k) if a.get(k) is not None else l.get(k)
            if x:v.append(x);break
    return round(st.median(v),1) if v else None
def _grp(ids,clean):
    sel=[(s_['id'],l) for s_ in T['sessions'] if s_['id'] in ids for l in s_['laps'] if l.get('lap_time_s') and (okl(l) if clean else True)]
    t=[l['lap_time_s'] for i,l in sel]
    return [len(t),round(st.median(t),3),round(min(t),3),_sp(sel,['S2_min','min_S2_mph']),_sp(sel,['T2_exit_gate','T2exit_mph']),_sp(sel,['T4_exit_gate','T4exit_mph'])]
CTL=[('Throttle NL 70 (tests 1 to 3)',['B1','B2','B3'],True),('Throttle NL 80 (tests 4, 5)',['B4','B5'],True),('Throttle NL 80, race (tests 6 to 8)',['B6','B7','B8'],False),('Throttle NL 65, race (test 9)',['B9'],False),('NL 65, dead zone 0 (test 10)',['B10'],True),('NL 65, dead zone 25 (test 11)',['B11'],True),('NL 65, dead zone 25 (test 12)',['B12'],True),('NL 65, dead zone 25 (test 13)',['B13'],True),('NL 60, dead zone 25 (test 14)',['B14'],True),('NL 60 plus brake block (test 15)',['B15'],True),('NL 60, AI 103 race, clean laps (test 16)',['B16'],True),('NL 60 hot lap, left 15 right 17.5 (one lap)',['HOT-1'],True)]
ctl=[[n]+_grp(ids,c) for n,ids,c in CTL]
for r in ctl:
    if r[0].startswith('NL 65, dead zone 0'): r[5],r[6]=117.6,121.9
# ---------- telemetry from DALE HUD speed reader (estimated) ----------
import csv
FB=os.path.dirname(os.path.abspath(sys.argv[1]))
_tl={}
for _r in csv.DictReader(open(os.path.join(FB,'2026-12-07_bristol_race_laps_hud_speed.csv'))):
    _tl.setdefault(_r['lap_time'],[]).append((float(_r['t_in_lap']),float(_r['mph'])))
def _tel_lap(pts):
    d=[0.0]
    for (t0,v0),(t1,v1) in zip(pts[:-1],pts[1:]): d.append(d[-1]+(v0+v1)/2*(t1-t0))
    f=[x/d[-1] for x in d];v=[p[1] for p in pts]
    def at(x):
        for i in range(1,len(f)):
            if f[i]>=x:
                w=(x-f[i-1])/(f[i]-f[i-1]) if f[i]>f[i-1] else 0
                return v[i-1]+w*(v[i]-v[i-1])
        return v[-1]
    curve=[round(at(i/100),1) for i in range(101)]
    seg=lambda a,b:[at(a+(b-a)*k/40) for k in range(41)]
    wrap=seg(0.84,1.0)+seg(0.0,0.10)
    m={'fs':round(max(wrap)),'t1':round(at(0.10)),'min12':round(min(seg(0.10,0.34))),'x2':round(at(0.34)),'bs':round(max(seg(0.34,0.58))),'t3':round(at(0.58)),'min34':round(min(seg(0.58,0.84))),'x4':round(at(0.84))}
    return curve,m
_TL=[('15.363','Best, 15.363','#ffd23f',0),('15.379','15.379','#2fe07f',1),('16.211','Slow, 16.211','#ff4d5a',5)]
tel_laps=[]
for k,lab,col,rl in _TL:
    cv,m=_tel_lap(_tl[k]);m['rl']=rl
    tel_laps.append({'id':k,'label':lab,'col':col,'pts':cv,'m':m})
print('TEL',[(x['id'],x['m']) for x in tel_laps])
bt['tc']['tel']={'laps':tel_laps,'marks':[[0.10,'T1'],[0.34,'T2 exit'],[0.58,'T3'],[0.84,'T4 exit']],'zones':[[0.10,0.34,'T1-2'],[0.58,0.84,'T3-4']],
 'peak':[['Reference',115,125,117,125],['Your lap 7',109,113,108,116],['Your lap 8',108,115,104,111]],
 'notes':['Estimated from the speedometer in the video (DALE). The game sends no telemetry, so this is read from the picture, about 10 readings a second.','Race laps from the 50% race against 102 AI on Dec 6, in traffic and the draft. The speedometer reads about 3 mph higher than the game own trace, so compare laps with each other, not with other numbers.','The best lap is the only one with no lifts on the straights. The slow lap is 4 to 5 mph down at both corner minimums, lifts 5 times, and never gets back to 130 off turn 4.','Peak Performance, game trace units: you are 7 to 13 mph under the reference at the corner minimums. Brakes match the reference. The time goes on the throttle: a lift before turn 1, part throttle off turn 2, and lifts on the backstretch.']}
bt['tc']['ctl']={'rows':ctl,'note':"Practice rows are clean laps only. Race rows are all timed laps with traffic and 2x wear, so they run 0.1 to 0.2 s slower. First six clean laps after a restart, Grok: the 65 stints are 16.00 to 16.14, the 60 stint is 15.745. Speeds are medians of gate reads (seen on the HUD) where Grok read them: slowest speed in T1-T2, T2 exit, T4 exit. Test 10 exit speeds are Grok's medians; tests 7 to 9 have no speed reads yet, shown as a dash. The controller values themselves are Brandon's words, not on screen. Pro Line: 106 to 110 slowest, 126 T2 exit, 130 T4 exit."}
D['setups'].append({'track':'Bristol','id':'BRI-11','lf':15.0,'rf':15.0,'lr':15.0,'rr':15.0,'wedge':'47.0','preset':None,'best_lap':15.712,'vals':"Same car as BRI-09 and BRI-10 (seen on the garage screen). Controller Profile 1, Steering Dead Zone 25, Throttle Non Linear 65 (Brandon).",
 'handling':'Test 13, two stints, 47 laps. First six clean median 16.06 and 16.00. No contact on a timed lap. Loses 0.3 to 0.5 s from the first six to the last six, minimum corner speeds fall 3 to 9 mph. Lift to throttle after T1 3.1 to 3.4 s.',
 'status':'tested','band':'best 15.712, stint medians 16.332 and 16.203','verdict':'Repeatable 65 pace of about 16.0 on the first six laps, then it fades.'})
D['setups'].append({'track':'Bristol','id':'BRI-12','lf':15.0,'rf':15.0,'lr':15.0,'rr':15.0,'wedge':'47.0','preset':None,'best_lap':15.699,'vals':"Same car as BRI-11. Throttle Non Linear 60, saved, controller screen seen after the change. Everything else unchanged.",
 'handling':'Test 14, one stint, 22 clean laps. First six clean median 15.745, first five 15.699 to 15.777. Lift to throttle after T1 2.83 s on the first six. Faded 0.6 s by the last six like the 65 stints. A backstretch slide off T2 exit on L12, caught. One stint, the last run of the day, so learning is a rival explanation.',
 'status':'tested','band':'best 15.699, clean median 16.181, first six 15.745','verdict':'Promising. Throttle Non Linear 60 is now the setting (your call).'})
D['setups'].append({'track':'Bristol','id':'BRI-13','lf':15.0,'rf':15.0,'lr':15.0,'rr':15.0,'wedge':'47.0','preset':None,'best_lap':15.679,'vals':"Car identical to BRI-12 (garage seen at 0:42 to 0:45 of Test 15). Controller seen: braking Non Linear 50, Dead Zone 0, Overshoot 50, Strength 60 (was 35 / 20 / 0 / 100), Throttle Non Linear 60, steering unchanged. Save not shown.",
 'handling':'Test 15, solo practice, 14 clean laps, two spins in untimed spans. First six median 15.808 (Test 14: 15.745). Whole session clean median 16.001 (Test 14: 16.181, but only 14 laps with 9 in one run). S2 5.23 and S4 5.19 against 5.29 and 5.31 in Test 14, S4 minimum speed 111 against 108. You said you barely noticed the brakes.',
 'status':'tested','band':'best 15.679, clean median 16.001 over 14 laps, first six 15.808','verdict':'Neutral to slightly positive. Turns 3 and 4 are about 0.1 s better, the first six laps are not. One session, not proven. Keep for now.'})
D['setups'].append({'track':'Bristol','id':'BRI-14','lf':None,'rf':None,'lr':None,'rr':None,'wedge':None,'preset':'Neutral start','best_lap':15.551,'vals':"AI 103 race. Quick Setup moved from 25% loose to NEUTRAL and saved at the start (seen). Custom pressures and wedge were not shown. Your word: the fast stint was 15 psi all four, wedge 47, switched at a pit stop. Brake block: unknown.",
 'handling':'Test 16, 200 lap race, 77 clean laps. Best 15.551 (HUD read, you said 15.546) right after a caution on what looks like fresh tires: 15.589, 15.584, 15.551. That stint lost 0.6 s over 17 laps. Every stint lost 0.2 to 0.6 s, mostly in S2 and S4. The quick laps are the first four after a stop.',
 'status':'tested','band':'best 15.551, clean median 16.145 over 77 laps','verdict':'Best lap of the project, but in traffic and the draft. Fresh tires matter more than any setup change so far.'})
D['setups'].append({'track':'Bristol','id':'BRI-15','lf':15.0,'rf':17.5,'lr':15.0,'rr':17.5,'wedge':'47.0','preset':None,'best_lap':15.638,'vals':"Your word: left 15, right 17.5, wedge 47. Not shown in the clip.",
 'handling':'One hot lap clip. S2 5.12 and S4 5.09, minimum speeds 113 to 114 (5 to 9 mph above the 105 to 109 of Tests 13 to 15), T2 exit 118.8. It matches fresh tire laps in the race, so the pressure cannot be separated from fresh tires.',
 'status':'tested','band':'best 15.638, one lap','verdict':'Open. The test is a 15 to 20 lap stint with the four tire wear percentages at the end.'})
D['setups'].append({'track':'Bristol','id':'BRI-16','lf':15.0,'rf':17.5,'lr':15.0,'rr':17.5,'wedge':'47.0','preset':None,'best_lap':15.660,'vals':"B17, Dec 6 (DALE, seen on setup screen): left 15, right 17.5, wedge 47.",
 'handling':'Practice stint. First six laps avg 15.896, median 16.054, last six 16.203. Two spins (T4 lap 6, T2 lap 30), no wall hit. Fewest wall hits of the three stints.',
 'status':'tested','band':'best 15.660 (HUD)','verdict':'Fastest of B17 to B19. Right 17.5 did not reduce the fade versus 15 all. Tire wear percentages not captured.'})
D['setups'].append({'track':'Bristol','id':'BRI-17','lf':15.0,'rf':15.0,'lr':15.0,'rr':15.0,'wedge':'47.0','preset':None,'best_lap':15.870,'vals':"B18, Dec 6 (DALE, seen): 15 all four, wedge 47.",
 'handling':'Practice stint. First six avg 15.979, median 16.181, last six 16.192. One spin into the inside wall and two T4 outside wall hits.',
 'status':'tested','band':'best 15.870 (HUD)','verdict':'Slower than B17 by 0.21 s on best lap, inside the 0.2 s session noise.'})
D['setups'].append({'track':'Bristol','id':'BRI-18','lf':17.5,'rf':20.0,'lr':15.0,'rr':22.5,'wedge':'47.0','preset':None,'best_lap':15.835,'vals':"B19 cross setup, Dec 6 (DALE, seen): LF 17.5, LR 15.0, RF 20.0, RR 22.5, wedge 47, BB 58%, RER 5.200.",
 'handling':'Loose from about lap 18, spun early in run 1, RR on the T2 wall late. Tire wear after lap 36: LF 79%, RF 65%, LR 83%, RR 75%. RF most worn and hottest.',
 'status':'tested','band':'best 15.835 (HUD)','verdict':'Slower and looser late than B17. High RF pressure did not protect the RF.'})
D['setups'].append({'track':'Bristol','id':'BRI-19','lf':15.0,'rf':17.5,'lr':15.0,'rr':17.5,'wedge':'47.0','preset':None,'best_lap':15.363,'vals':"50% race vs 102 AI, Dec 6 (DALE, seen on setup and pit screens): left 15, right 17.5, wedge 47, no changes at any stop.",
 'handling':'P14 on the lead lap, 8.076 s behind the winner. 15.4 to 15.6 on fresh tires, 16.0 to 16.5 mid run, 16.5 to 17.0 on a long run. Tight early in a run, loose on entry and throttle late. Wear at lap 227: LF 50%, RF 22%, LR 57%, RR 39%.',
 'status':'tested','band':'race best 15.363 (HUD)','verdict':'Fastest lap logged so far. RF wear limits every long run.'})
bt['tc']['two']={'rows':[['Top lane (seam off frame)',TOP['top']['n'],TOP['top']['median'],TOP['top']['mean_min_S2'],TOP['top']['mean_T2exit']],['Read as bottom',TOP['read_bottom']['n'],TOP['read_bottom']['median'],TOP['read_bottom']['mean_min_S2'],TOP['read_bottom']['mean_T2exit']],['All other laps',TOP['others_all']['n'],TOP['others_all']['median'],TOP['others_all']['mean_min_S2'],TOP['others_all']['mean_T2exit']]],
 'note':'Grok, Test 9 stints at wedge 45.5 and 45.0, Throttle Non Linear 65. Four laps only, picked by a lane read on night frames, so this is a signal, not a result. The top laps are also your fastest. None of the four has a contact or a tap, and the loose off the top is only in your words. The top line carries about 5 mph more through T1-T2 and exits T2 at about 125. Tests 1 to 5 have no clean top lane lap.',
 'pp':"Peak Performance ride-along (goal 14.783, you have not tested it): the guide runs the top lane through T1-T2 and the middle of the track through T3-T4, and gets back on the throttle about 1 s after the T1 lift. Your 15.571 lap is back on it 2.5 s after the lift, but Grok checked 66 laps (DE-55) and pickup time does not decide lap time: the 15.638 lap picked up the latest and was the fastest. Minimum speed through T1-T2 is the target. It is a cockpit view, so no lateral numbers."}
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
print([ (r['id'],r['med'],r['best'],r['sm']) for r in runs],allr['sm'],pro,[len(v['l']['you']) for v in cv.values()],[ (k,len(v['dots']['you']),len(v['dots']['pro'])) for k,v in cv.items()],os.path.getsize('maps.json')//1000,'KB')
