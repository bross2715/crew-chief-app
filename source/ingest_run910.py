"""Add Run 9 (stint 1, rears 15.0) and Run 10 (stint 2, all 17.5) from Grok DE-40 (TW2 in the sector tracker) to data.json.
Run after ingest_run8.py. Usage: python3 -I source/ingest_run910.py <cota-sector-tracker.json>"""
import json,re,statistics as S,sys
T=json.load(open(sys.argv[1])); s2=[x for x in T['sessions'] if x['id']=='TW2'][0]
TG=[12.96,14.71,9.41,9.75,17.84,9.73,24.03]; SID=['S1','S2','S3','S4','S5','S6','S7']
def tier(p): return 'green' if p<=1.5 else 'amber' if p<=3 else 'orange' if p<=5 else 'red'
fm=lambda x:'%d:%06.3f'%(int(x//60),x%60)
def lapn(l): return int(l['lap_id'].split('-L')[1])
def bad(l):
    o=set()
    for m in re.finditer(r"sectors ((?:S\d,?)+) CAN'T TELL",' '.join(l['events'])): o|=set(re.findall(r'S\d',m.group(1)))
    return o
def build(ids,rid,name,tag,setup,src,good,badl,spins,bestlap_id):
    L=[l for l in s2['laps'] if lapn(l) in ids]; cl=[l for l in L if l['clean']]; times=[l['lap_time_s'] for l in cl]
    mean=[]
    for i,sid in enumerate(SID):
        v=[l['sectors'][sid] for l in cl if sid not in bad(l)]; m=round(S.mean(v),2); p=round((m-TG[i])/TG[i]*100,1)
        mean.append({'id':sid,'mean':m,'target':TG[i],'pct':p,'tier':tier(p)})
    b=[l for l in L if lapn(l)==bestlap_id][0]
    best=[{'id':sid,'t':b['sectors'][sid],'pct':round((b['sectors'][sid]-TG[i])/TG[i]*100,1),'tier':tier((b['sectors'][sid]-TG[i])/TG[i]*100)} for i,sid in enumerate(SID)]
    allt=[l['lap_time_s'] for l in L]
    return {'id':rid,'name':name,'tag':tag,'kind':'practice','setup':setup,'best':fm(min(allt)),'clean':fm(S.median(times)),'spread':'%.2f s'%(max(allt)-min(allt)),
      'src':src+' %d of %d laps clean (%s). Sectors are clean-lap averages from video timing, plus or minus 0.5 s each, with sectors lost to stream dropouts left out.'%(len(cl),len(L),', '.join('L%d'%lapn(l) for l in cl)),
      'sectors':mean,'bestlap':best,'spins':spins,'speeds':{},'good':good,'bad':badl}
R9=build(range(1,8),'J','Run 9 · practice, stint 1, rears 15.0','Run 9 · Practice','Fronts 17.5, rears 15.0, wedge 50, Neutral base. Laps 1 to 7 of your Nov 29 stream practice (other cars on track).','Grokbot read (DE-40) of your stream.',
 ['Clean median 1:41.58, your best clean median so far.','Lap 4: 1:40.323, clean, 0.13 s off your PB, on rears 15.0.','Lap 6 had your best T1 exit (S1 12.59), with the lowest minimum speed.'],
 ['Two T19 spins (laps 2 and 5). Both came after a wide T18 exit onto the curb, so the car arrived unsettled.','Lap 3: overshot the 6A brakes onto the blue run-off and hit a car (1:51.9).','Into T3 at 127 to 137 mph, then down to 87 to 99 by T5 and T6.'],
 [{'turn':'19','n':2},{'turn':'6A','n':1}],4)
R10=build(range(9,18),'K','Run 10 · practice, stint 2, all four 17.5','Run 10 · Practice','All four tires 17.5 (you set LR then RR to 17.5 in the garage), wedge 50, Neutral base. Laps 9 to 17 of your Nov 29 stream practice.','Grokbot read (DE-40) of your stream.',
 ['Lap 13: 1:40.401, clean. Clean median 1:41.82.','S5 (T13 to T15) was about 0.6 s better than in Run 9 (guess level).','T19 cut worked on laps 13 and 17: two wheels on the inside curb with the car straight.'],
 ['T1 exit snap in 1st gear on lap 11 (52 down to 14 mph). Lap 17 entered T1 hot and exited slow.','Lap 15: spun on the curb at T15 exit.','Lap 9: overshot the 6A brakes. Lap 16: wide onto the white run-off at T12 exit.'],
 [{'turn':'1','n':1},{'turn':'15','n':1},{'turn':'6A','n':1},{'turn':'12','n':1}],13)
D=json.load(open('data.json')); t=[x for x in D['tracks'] if x['track']=='COTA'][0]; c=t['crew']
c['runs']=[r for r in c['runs'] if r['id'] not in('J','K')]+[R9,R10]
t['race_log']=[r for r in t['race_log'] if not r['t'].startswith('Run 9')]+[{'t':'Run 9 and 10: practice, rear pressure test (Nov 29)','d':'16 timed laps in one stream session. Stint 1 (Run 9): fronts 17.5, rears 15.0, wedge 50, best 1:40.323, clean median 1:41.58, 3 incidents. Stint 2 (Run 10): all four 17.5, best 1:40.401, clean median 1:41.82, 4 incidents. Pace is the same. Wrecks cost 4 to 11 s each; clean laps cost 1.8 s at most.','s':'reported'}]
c['tested']=[x for x in c['tested'] if not x[0].startswith('Run 9')]+[['Run 9 and 10: rears 15.0 vs 17.5 (fronts 17.5, wedge 50)','Clean median 1:41.58 (rears 15.0) vs 1:41.82 (all 17.5). Best 1:40.323 vs 1:40.401.','Weak evidence, keep rears 15.0. Pace is the same within the noise (splits plus or minus 0.3 to 0.5 s). Both T19 spins came on 15.0, but after a wide T18 exit, not from depth. The T1 snap and T15 spin came on 17.5. You were also learning the track and pushing harder in stint 2.']]
c['next']={'title':'Run 11: right front pressure only','change':{'name':'Right front tire pressure','from':'17.5','to':'15.0','why':"Cheesy's lap 40 panel shows LF 17.5 and the other three 15.0. Your Run 9 differs from that on one tire, the RF. COTA is mostly left turns, so the RF works hardest. Whether this game models it that way is not known from video."},
 'hold':'Everything else stays: LF 17.5, rears 15.0, wedge 50, Neutral, Braking 70, Throttle Non Linear 70.',
 'plan':['Run 11: LF 17.5, RF 15.0, LR 15.0, RR 15.0, wedge 50. Solo, 8 laps, same fuel and tires.','Compare with Run 9 (clean median 1:41.58): clean median, exit snaps at T1, T15, T19 and T20.','Keep RF 15.0 if the clean median is within 0.2 s or better and snaps are no worse. Otherwise RF goes back to 17.5.','Driving: skip the T19 cut if T18 was wide. Brake earlier at T1 and finish the downshifts before turn-in. Enter T3 a few mph slower. No time to win on the 6A brakes.'],
 'targets':[['T19','Skip the cut that lap if the T18 exit was wide or on the curb'],['T1','Brake earlier, downshift before turn-in, aim 64+ mph three seconds later'],['Esses','Enter T3 a few mph slower, on the throttle again before 6A'],['6A','Do not try to win time on the brakes']],
 'report':'Best lap, clean median, exit snaps at T1, T15, T19 and T20, and S5 and S6+S7 times. Send the video to Grokbot and say the setup out loud at the start.',
 'race':'Rear decision: keep 15.0. Run 9 clean median 1:41.58 vs 1:41.82 on 17.5, and the exit snaps were not worse on 15.0. Weak evidence, small samples.',
 'then':'Race setup: fronts 17.5, rears 15.0, wedge 50 unless Run 11 shows RF 15.0 is faster and clean.'}
t['pref_race']='17.5 / 17.5 / 15.0 / 15.0, wedge 50, Neutral'
t['key_issue']='Clean laps are fast (clean median 1:41.58 in Run 9, best so far). Wrecks are the gap: each spin or overshoot costs 4 to 11 s, 7 of 16 laps in Run 9 and 10. Fix the T18 exit before T19, T1 entry speed and the T3 entry speed.'
t['next_obj']='Run 11 solo: RF 15.0 only (LF 17.5, rears 15.0, wedge 50). Same fuel and tires, 8 laps.'
r=t['report']
r['priorities']=[['T19','Skip the curb cut when the T18 exit is wide or on the curb. Both Run 9 spins came from an unsettled car, not from the cut.'],['T1','Brake earlier in a straight line and finish the downshifts before turn-in. Your best T1 exit had the lowest minimum speed. Judge it by speed 3 to 4 s later (64+).'],['Esses','Enter T3 at 127 to 137 and you fall to 87 to 99 by T5. Enter a few mph slower and be on the throttle before 6A.'],['6A','Two brake overshoots onto the blue run-off in one session. Do not win time on the brakes there.'],['T15 exit','Unwind before power. One spin on the curb in Run 10.']]
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
print('run 9',R9['best'],R9['clean'],[m['tier'] for m in R9['sectors']]); print('run 10',R10['best'],R10['clean'],[m['tier'] for m in R10['sectors']])
