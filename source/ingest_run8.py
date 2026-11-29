"""Add Run 8 (practice race, Grok DE-33/34/35) fully to data.json: crew.runs entry (Runs tab, Times table), race_log,
tested, setup (car, levers, next), key issue, flags, progress, priorities/keep. Usage: python3 -I source/ingest_run8.py <GROKBOT-session-tw1 md>"""
import json,re,statistics as S,sys
md=open(sys.argv[1]).read(); rows=[]
for ln in md.split('\n'):
    m=re.match(r'\| (L\d+) \| ([^|]+)\|(.*)',ln)
    if not m: continue
    c=[x.strip() for x in ln.strip().strip('|').split('|')]
    if len(c)<10 or '✅' not in c[9]: continue
    def num(x):
        x=x.replace('*','').strip()
        try: return float(x)
        except: return None
    tm=c[1].replace(' (guess)','')
    mm=re.match(r'(\d+):(\d+\.\d+)',tm); t=int(mm.group(1))*60+float(mm.group(2))
    rows.append((c[0],t,[num(x) for x in c[2:9]]))
print('clean laps',len(rows),[r[0] for r in rows])
TG=[12.96,14.71,9.41,9.75,17.84,9.73,24.03]
def tier(p): return 'green' if p<=1.5 else 'amber' if p<=3 else 'orange' if p<=5 else 'red'
def sec(vals):
    out=[]
    for i,sid in enumerate(['S1','S2','S3','S4','S5','S6','S7']):
        v=[r[2][i] for r in rows if r[2][i] is not None] if vals=='mean' else None
        out.append(v)
    return out
mean=[]
for i,sid in enumerate(['S1','S2','S3','S4','S5','S6','S7']):
    v=[r[2][i] for r in rows if r[2][i] is not None]; m=round(S.mean(v),2); p=round((m-TG[i])/TG[i]*100,1)
    mean.append({'id':sid,'mean':m,'target':TG[i],'pct':p,'tier':tier(p)})
L3=[13.35,15.04,9.44,10.07,17.73,11.50,23.06]
best=[{'id':s,'t':L3[i],'pct':round((L3[i]-TG[i])/TG[i]*100,1),'tier':tier((L3[i]-TG[i])/TG[i]*100)} for i,s in enumerate(['S1','S2','S3','S4','S5','S6','S7'])]
times=[r[1] for r in rows]; med=S.median(times)
fm=lambda x:'%d:%05.2f'%(int(x//60),x%60)
D=json.load(open('data.json')); t=[x for x in D['tracks'] if x['track']=='COTA'][0]; c=t['crew']
RUN={'id':'I','name':'Run 8 · practice race, 48 laps, quit on lap 28','tag':'Run 8 · Race','kind':'race',
 'setup':'Stage 1 (laps 1 to 10) on the Neutral base. From the lap 10 stop: fronts 17.5, rears 15.0, wedge 50. Told by you, not visible in the video (pit stops are auto simulated on stream).',
 'best':'1:40.198','clean':fm(med),'spread':'%.2f s'%(max(times)-min(times)),
 'src':'Grokbot read (DE-33 to DE-35) of your stream. Chase cam, 17 cars (looks like AI), 48 lap race, you quit during lap 28 in P15. 14 clean laps: %s. Sectors are the average of those laps, single sectors good to about 0.5 s. Four of them have a sector lost to a video drop.'%', '.join(r[0] for r in rows),
 'sectors':mean,'bestlap':best,
 'spins':[{'turn':'6A','n':2},{'turn':'12','n':1},{'turn':'13','n':1},{'turn':'15','n':2},{'turn':'1','n':1}],
 'speeds':{'1':{'you':'40 mph, median','pro':'47 mph, 2nd'},'6A':{'you':'43 mph, median','pro':'52 to 53 mph, 2nd'},'12':{'you':'45 mph, median','pro':'55 mph, 2nd'},'15':{'you':'40 mph, median','pro':'50 mph, 2nd'},'16':{'you':'89 mph, carousel','pro':'95 to 97 mph, 4th'}},
 'good':['New best lap 1:40.198 on lap 3, 0.31 s under your old best. It came on the base setup in early traffic.',
 'Esses S2 median 15.04, your best session ever. Best single esses split 14.58 (lap 14).',
 'T14 at the inside curb: about 70 mph, up from 57 to 58. T12 apex about 45, on target.',
 'S3+S4 best ever (best 3 of each: 19.06). S5 (T13 to T15) is now six sessions in a row of gains.',
 'Clean stint 2 got faster as the tires wore (1:43.3 down to 1:41.2), no tire cliff.'],
 'bad':['Three esses penalties (laps 21, 24, 25), all at 96 to 110 mph onto the T5 green or T6 blue paint. Cap T6 at about 90 mph.',
 'Low speed snaps in 1st gear: T13 exit (lap 11), T15/T16 (lap 21), T1 and 6A entry (lap 25), stadium (lap 27). Most came after running onto curb or paint.',
 'Contact at 6A (lap 8), T20 (laps 14 and 15) and T12 (lap 23). Lap 8 cost the most (2:14).',
 'T15 (40 vs 44 to 48) and T20 (about 44 vs 54 to 56) did not improve. You finish T20 mid road, a lane short of the red paint.',
 'Quit on lap 28 in P15 after a restart contact spin, two cut slow downs and a stadium spin. Biggest gap to the Pro Line is still S6+S7, about 2.8 s.']}
c['runs']=[r for r in c['runs'] if r['id']!='I']+[RUN]
rl=[r for r in t['race_log'] if not r['t'].startswith('Run 8')]
rl.append({'t':'Run 8: practice race (48 laps, quit on lap 28)','d':'17 cars. New best 1:40.198 on lap 3 (base setup, early traffic). 14 clean laps, clean median %s. Fronts 17.5, rears 15.0, wedge 50 from lap 11. Esses S2 median 15.04, best ever, but three esses penalties at 96 to 110 mph. T14 up to about 70 mph, T12 about 45. Low speed snaps in 1st gear on the new setup, most after running onto curb or paint. Quit on lap 28 in P15.'%fm(med),'s':'reported'})
t['race_log']=rl
t['pref_race']='17.5 / 17.5 / 15.0 / 15.0, wedge 50, Neutral'
t['key_issue']='Pace is there: new best 1:40.198 (Run 8), clean laps about 1:42.6. Time and positions go to penalties and low speed snaps. Cap T6 at about 90 mph and stay off the T5 green and T6 blue. T15 and T20 are the speed gaps: hold the inside through the T15 exit, let T20 run out to the red paint.'
t['next_obj']='Run 9 and 10, solo, no traffic: rears 15.0 then rears 17.5, everything else the same. Same fuel and tires, 8 laps each. Light throttle until the wheel is straight on slow exits.'
t['flags']=t['flags'].split(' | Run 8')[0]+' | Run 8: new best 1:40.198 on lap 3 on the base setup, esses S2 median 15.04 best ever, T14 about 70 mph. Three esses penalties at 96 to 110 mph, low speed snaps on 17.5 / 15.0 / wedge 50 (most after curb or paint), quit on lap 28.'
t['finish_label']=t['finish_label'].replace('Best lap overall 1:40.505 (Run 4)','Best lap overall 1:40.198 (Run 8)').split(' Run 8:')[0].rstrip('. ')+'. Run 8: best 1:40.198 on lap 3, quit on lap 28 in P15.'
p=t['progress']; p['stats'][1]=['Best race lap','1:40.198']
p['rows'][1][2]='Now: practice 1:41.9 (Run 7), race 1:42.84 (Run 7), Run 8 1:42.6 median (Run 8, 14 clean laps)'
p['fixed']=[x for x in p['fixed'] if not x.startswith(('T14: carried','Esses consistency'))]+['T14: carried at about 70 mph at the inside curb in Run 8, up from 57 to 58.','Esses consistency: S2 median 15.04 in Run 8, best session yet (but not clean: 3 penalties at 96 to 110 mph).']
p['open']=[o for o in p['open'] if not o.startswith(('Esses T5','T15 and T20 speed'))]+['Esses T5 and T6: three penalties in Run 8 at 96 to 110 mph. Cap T6 at about 90 mph.','T15 and T20 speed (40 and about 44 mph) and your T20 exit line, a lane short of the red paint.']
r=t['report']
r['priorities']=[['T15 exit','Stay tight on the inside through the exit, like your laps 12 and 18 to 20 (about 0.25 s quicker through T13 to T15). Speed 40 vs 44 to 48 for the Pro Line.'],['T20 exit','After the apex unwind and let it run out to the red exit paint. You finish a lane short. Apex speed about 44 vs 54 to 56.'],['Esses T5 and T6','Cap T6 at about 90 mph, curb only, no green, no blue. Three penalties in Run 8 at 96 to 110 mph, each one cost a lap.'],['Slow exits in 1st gear','Light throttle until the wheel is straight. Most snaps in Run 8 came right after running onto a curb or paint.'],['T1','A touch closer to the inside at the apex, then run out to the exit curb. Slowest point about 40 mph, Pro Line 47.'],['T19','You stay off the inside strip now (good). Let the exit open up a little less wide. 82 vs 84 to 90 mph.']]
r['keep']=['T14 at about 70 mph at the inside curb, no lift.','Esses line at T5, spot on. Use a bit more of the T3 curb.','T12 apex about 45 mph with all four wheels on the run-off.','6A apex is right on. Aim the exit at the red paint every lap.','Staying off the T19 inside strip.']
c['car']['wedge']=50
c['car']['note']='Fronts 17.5, rears 15.0, wedge 50 is the working setup (confirmed by you for Run 8 stages 2 and 3). Garage control is limited to four tire pressures, wedge and a base preset.'
for L in c['levers']:
    if L[0]=='Wedge': L[1]='50'; L[2]='Run 8 ran wedge 50 in the 17.5 / 15.0 stints (clean median 1:41.97 in stint 2). Run 7 was logged at 51. Earlier test on the Neutral base: 51 was 1.46 s faster than 50. Not isolated since. Holding 50 until Run 9 and 10 are read.'
    if L[0]=='Braking Strength': L[2]='Confirmed 70 (you, Nov 28). Not changing until Run 9 and 10 are read.'
    if L[0]=='Throttle Non Linear': L[2]='Confirmed 70 (you, Nov 28). Not changing until Run 9 and 10 are read.'
c['tested']=[x for x in c['tested'] if not x[0].startswith('Run 8')]+[['Run 8: base neutral vs 17.5 / 15.0 / wedge 50','Stint 1 median 1:43.33 (best 1:40.198) vs stint 2 1:41.97','Weak evidence. Stint 2 is better in S2, S3+S4, S6+S7 (esses, 6A to T12, T16 to T20); stint 1 is better in S5 (T13 to T15, about 0.3 s). Stint 1 had heavy traffic and a wreck, stint 2 had fresh tires. All solo low speed snaps came on the new setup, but the same snaps happened on 17.5 all around in Run 5 and most followed curb or paint, so rear pressure is not shown to be the cause.']]
c['next']={'title':'Run 9 and 10: solo test, rear pressure only','change':{'name':'Rear tire pressure','from':'15.0 (Run 9)','to':'17.5 (Run 10)','why':'Run 8 split was confounded by traffic, fresh tires, restarts and fatigue. A solo A/B with only the rears different is the cleanest way to see whether rear pressure matters for the slow exit snaps.'},'hold':'Everything else stays: fronts 17.5, wedge 50, Neutral, Braking 70, Throttle Non Linear 70.','plan':['Run 9: fronts 17.5, rears 15.0, wedge 50. 8 laps, same fuel and tires, no traffic.','Run 10: fronts 17.5, rears 17.5, wedge 50. Same protocol.','Compare clean laps only. Check exit snaps at 6A, T13, T15 and T20, S3+S4 and S5 times, and the clean median.','Keep rears 15.0 if exit snaps are no worse and the clean median is within 0.2 s of Run 10. Otherwise rears go back to 17.5.','Driving: light throttle until the wheel is straight on slow exits, T6 about 90 mph or under, off the T5 green and T6 blue.'],'targets':[['Esses','T6 at about 90 mph or under, zero cut warnings'],['T15 exit','Stay tight on the inside through the exit'],['T20 exit','Unwind after the apex, run out to the red paint'],['Slow exits','Light throttle until the wheel is straight']],'report':'Best lap, clean median, exit snaps at 6A, T13, T15 and T20, and S3+S4 and S5 times for each run. Send the video to Grokbot and say the setup out loud at the start.','race':'Rear 15.0 decision: stays until Run 9 and 10 are read. Run 8 (stages 2 and 3) had better medians in the esses, 6A to T12 and T16 to T20, but the solo low speed snaps all came on it and the same snaps happened on 17.5 in Run 5, so it is not proven the rears cause them.','then':'Monday league race: qualify, then race clean. Race setup comes from whichever of Run 9 or 10 passes the rule.'}
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False); print('run 8 added; clean median',fm(med),'tiers',[m['tier'] for m in mean])
