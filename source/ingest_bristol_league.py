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
N=D['recaps']['Bristol']['narrative']
N['flow']='Almost all green. One full course yellow near lap 103 and two simulated stage breaks. With 2x wear, tire age set the pace and the leaders were on fresher tires than you most of the night. You ran conserve and stay consistent: about 0.1 s a lap off the leader over 177 read laps, no caution caused, steady stint to stint. Pit timing against the leaders likely cost more than raw pace (DALE guess).'
N['stints']=['S1 L1 to 62, about 62 laps: one full stage, times fell from 15.7 to 17.4 to 17.9','S2 L62 to 103, about 41 laps: pinned to the wall and damaged, tires gone','S3 L103 to 125, about 22 laps: 4 tires and repair at the yellow','S4 L125 to 182, about 57 laps: best lap 15.601 early, gap grew to +0.19 a lap','S5 L182 to 250, about 68 laps: green stop (4 tires, 1 can), then one set to the finish']
N['for_setup']='Next Bristol race: look after the right front over a 60+ lap run before chasing speed on new tires. It ended at 19% and the car went tight on worn tires, then snapped loose once at lap 168.'
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
print('league ok')
