#!/usr/bin/env python3
# Bristol league race (R9, Dec 7) from DALE review. Run after ingest_bristol_xy.py.
import json
D=json.load(open('data.json'))
bt=[t for t in D['tracks'] if t['track']=='Bristol'][0]
bt['league']={'qual':5,'fin':4,'laps':250,'field':12,'qlap':15.539,'lap':15.601,'pole':15.430,'fl_field':15.403,'led':None,'bro':{'qual':3,'fin':5,'lap':15.587}}
bt['finish_label']='League race 9: qualified P5 (15.539), finished 4th, one lap down. Best race lap 15.601.'
D['recaps']['Bristol']={'n':9,'hub':{'qual':5,'fin':4,'qlap':15.539,'lap':15.601,'field':12,'laps':250,'fl_field':15.403,'median':None,'lap_rank':None,'lap_of':None},'src':'stream read, hub not checked 🟡',
'narrative':{'tag':'🟡 read from the stream by DALE (not the PACE hub). Qualifying and best laps are from the lobby screens. Lap rank is among the five best laps DALE listed, not the full field.',
'setup':'Wedge 47.5 at both stops (pit screen). Pit menu shows no pressures, and no garage screens are in the video, so tire pressures are unknown. Brother (car 15) qualified P3 on 15.498, won stage 2, led laps 63 to 125, best 15.587, finished 5th, two laps down.',
'bridge':'Practice best 15.363 was a race lap vs AI. League qualifying 15.539 was your first flying lap and you never beat it. Race best 15.601 (stint 4, fresh tires). Leaders ran 15.4 to 15.5 on fresh tires.',
'chain':'Stage 1 P3. Damage before lap 103 (2 s repair) after a wall and contact. Green stop at about lap 182 while P4, then even with the leader to the finish. Tires at the end: LF 45%, RF 19%, LR 55%, RR 38%. Aero 73%.',
'worked':['Qualified P5, 0.109 off pole','Finished 4th (one lap down) and stage 1 P3, no spin that brought a caution','Held about 0.09 s per lap off the leader over 177 read laps','Last stint was about even with the leader','Saved a loose rotation at lap 168 without contact (cost about 1.4 s)'],
'cost':['Top speed 138 on the 15.601 lap vs 143 on your 15.363 lap: lifting early into T1 and T3','Not back to full throttle at the white wall off T2 and the blue line off T4','Right front at 19%, the limiter again','Gap to the leader doubled to about 0.19 s per lap on fresh tires in stage 3','Pinned against the wall and damaged before lap 103 (2 s repair), then tight with no front grip on worn tires'],
'drills':['Stay flat longer into T1 and T3: lift at the yellow wall marker, not before','Full throttle at the white wall off T2 and the blue line off T4, no feathering','Smooth turn-in and no early slide on the exit, to save the right front early in a run','Next test stays the 15 to 20 lap pressure stint with wear percentages'],
'next':'Next race is The Rock.'}}
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
print('league ok')

# ---- history: laps, setup, race log, personal best ----
import csv,os,statistics as st
D=json.load(open('data.json'))
bt=[t for t in D['tracks'] if t['track']=='Bristol'][0]
fb=os.environ.get('FB','/home/claude/crew-chief-hq/feedback')
rows=[(float(r['vod_s']),float(r['brandon_prev'])) for r in csv.DictReader(open(os.path.join(fb,'2026-12-07_bristol_league_brandon_laps_vs_leader.csv')))]
D['laps']=[l for l in D['laps'] if not(l['track']=='Bristol' and str(l.get('label','')).startswith('R9 league'))]
seq=max([l['seq'] for l in D['laps'] if l['track']=='Bristol'])
seen=None;n=0;vals=[]
for v,t in rows:
    if (v,t)==seen: continue
    seen=(v,t);n+=1;seq+=1;vals.append(t)
    D['laps'].append({'track':'Bristol','seq':seq,'lap':t,'label':'R9 league race, lap read %d (stream %d s)'%(n,int(v)),'status':'approx','series':'main'})
print('R9 laps',n,'median',round(st.median(vals),3),'best',min(vals))
D['setups']=[x for x in D['setups'] if x.get('id')!='BRI-20']
D['setups'].append({'track':'Bristol','id':'BRI-20','lf':None,'rf':None,'lr':None,'rr':None,'wedge':'47.5','preset':'Neutral start','best_lap':15.601,'vals':"League race 9, Dec 7 (DALE): wedge 47.5 at both stops (seen). Pressures not seen: the pit menu has no pressure options and the video has no garage screens.",
 'handling':'Stage 1 good on fresh tires, tight with no front grip on worn tires, one loose rotation at lap 168. Wear at the end: LF 45%, RF 19%, LR 55%, RR 38%. Aero 73%.',
 'status':'reported','band':'race best 15.601 (HUD), qualifying 15.539','verdict':'Race result 4th, one lap down. About 0.09 s per lap off the leader over 177 read laps.'})
rl=bt['race_log']
add=[('Test 16, AI 103 race (Dec 4)','200 laps vs 103 AI started on Quick Setup neutral, 15 all four at wedge 47 after the switch. Best 15.551 on the HUD (you said 15.546), right after a caution on fresh tires. Gap-to-pace shrinks in the first four laps after a stop, fades 0.2 to 0.6 s per stint.','reported'),
('B17 to B19 tire tests (Dec 6)','B17 left 15 right 17.5 best 15.660, B18 15 all best 15.870, B19 cross setup best 15.835 with RF at 65% after 36 laps. Right 17.5 did not reduce fade and the high RF pressure did not protect the RF.','reported'),
('50% race vs 102 AI (Dec 6)','Left 15 right 17.5 wedge 47, no setup changes at any stop. P14 on the lead lap, best 15.363 on the HUD (your fastest lap so far). RF 22% at lap 227. About 6 spins in the first 85 laps, mostly loose on throttle at the T2 or T4 exit.','verified'),
('League race 9 (Dec 7)','Qualified P5 on 15.539, finished 4th one lap down, stage 1 P3. Race best 15.601, about 0.09 s per lap off the leader. Wedge 47.5, pressures not seen. RF 19% at the end. Brother qualified P3, finished 5th.','reported')]
rl[:]=[x for x in rl if x['t'] not in [a[0] for a in add]]+[{'t':a,'d':b,'s':c} for a,b,c in add]
bt['pb']=15.363;bt['pb_status']='verified'
tc=bt['tc']
tc['all']['setup']=tc['all'].get('setup','')+' Races since then (B17 to B19, the 102 AI race, league race 9) are in the setups and race log, not in this sector table, because they have no sector splits.'
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
print('history ok')
