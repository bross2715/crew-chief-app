"""Add Run 14 (PACE league race 8, COTA, Nov 30) from Grokbot DE-45/45b: run entry with sectors, Moments, race recap corrections.
Run after ingest_tracker.py (R8 must be in META) and combo.py.
Usage: python3 -I source/ingest_run14.py <cota-sector-tracker.json> <moments tw3-kt1-kt2-r8 json>"""
import json,statistics as S,sys
T=json.load(open(sys.argv[1])); MJ=json.load(open(sys.argv[2]))
R8=[s for s in T['sessions'] if s['id']=='R8'][0]
TG=[12.96,14.71,9.41,9.75,17.84,9.73,24.03]; SID=['S1','S2','S3','S4','S5','S6','S7']
def tier(p): return 'green' if p<=1.5 else 'amber' if p<=3 else 'orange' if p<=5 else 'red'
fm=lambda x:'%d:%06.3f'%(int(x//60),x%60)
L=R8['laps']; tm=[l for l in L if l.get('lap_time_s')]; cl=[l for l in tm if l.get('clean')]; cs=[l for l in cl if 'sectors' in l]
n=lambda l:int(l['lap_id'].split('-L')[1])
r={'id':'O','name':'Run 14 · PACE league race 8 (P3)','tag':'Run 14 · Race','kind':'race',
 'setup':"League race 8: Neutral from the start, you stayed out under the lap 1 caution, then edited tire pressures at the lap 8 caution stop. The lap 8 pit menu read LF 15.0, RF 17.5, LR 15.0, RR 15.0, wedge 50. Menu values only, whether a full setup was loaded is not confirmed.",
 'best':fm(min(l['lap_time_s'] for l in tm)),'clean':fm(S.median([l['lap_time_s'] for l in cl])),
 'spread':'%.2f s'%(max(l['lap_time_s'] for l in cl)-min(l['lap_time_s'] for l in cl)),
 'src':'Grokbot read (DE-45) of your stream, checked against the ChatGPT recap. %d of %d timed laps clean (%s); sectors from the %d clean laps Grok could split, plus or minus 0.5 s each. Laps 18 to 33 before the damage: clean median 1:41.29, your best race pace at COTA so far. After the lap 37 damage: about 1:43.76, roughly 2.5 s a lap slower.'%(len(cl),len(tm),', '.join('L%d'%n(l) for l in cl),len(cs)),
 'spins':[{'turn':'1','n':4},{'turn':'15','n':1},{'turn':'20','n':1}],'speeds':{},
 'good':['P3 of 15. Started P4, led laps 7 to 11, and won stage 1.','Best race lap 1:40.348 on lap 33, second best in the field. Laps 30 to 33 ran 1:41.19, 1:40.54, 1:41.38, 1:40.35.','No 6A run-off in 48 laps. The Nov 29 braking fix held.','Two recoveries: P15 to P3 after the lap 14 caution stop, and P13 to P3 after the lap 26 stop.'],
 'bad':['T1 exit was 4 of the 6 incidents including qualifying: Q2 spin, lap 34 slide, lap 37 spin and off to the left, lap 43 slide. The lap 37 spin lost P2 and damaged the car (aero 70%, engine 86%).','T15 exit: lap 47 stop at 0 mph and a 30 mph exit on lap 42.','Lap 48: ran onto the T20 red runoff, kept P3.']}
mean=[]
for i,x in enumerate(SID):
    m=round(S.mean([l['sectors'][x] for l in cs]),2); p=round((m-TG[i])/TG[i]*100,1); mean.append({'id':x,'mean':m,'target':TG[i],'pct':p,'tier':tier(p)})
b=min(cs,key=lambda l:l['lap_time_s'])
r['sectors']=mean; r['bestlap']=[{'id':x,'t':b['sectors'][x],'pct':round((b['sectors'][x]-TG[i])/TG[i]*100,1),'tier':tier((b['sectors'][x]-TG[i])/TG[i]*100)} for i,x in enumerate(SID)]
D=json.load(open('data.json')); t=[x for x in D['tracks'] if x['track']=='COTA'][0]; c=t['crew']
c['runs']=[x for x in c['runs'] if x['id']!='O']+[r]
# Moments
ty={'braking_overshoot':'Brake overshoot','off_track_wide':'Ran wide','snap_oversteer':'Snap','slide':'Slide','spin':'Spin','contact':'Contact','track_limit_slowdown':'Track limits','stop':'Stop','runoff':'Ran wide'}
sec=[s for s in MJ['sessions'] if s['id']=='R8'][0]
M=[m for m in t['moments'] if m['r']!='O']
for m in sec['moments']:
    lap=m['lap']; ph='neutral' if lap=='Q2' else 'custom'
    M.append({'r':'O','rt':'Run 14','vod':sec['vod'],'lap':lap,'vt':m['video_t'],'turn':str(m['turn']),'ty':ty.get(m['type'],m['type']),'n':m['note'].split(' Evidence:')[0][:170],'st':m['status'],'ph':ph})
t['moments']=M
# progress and logs
p=t['progress']
for i,x in enumerate(p['stats']):
    if x[0]=='Best race lap': p['stats'][i]=[x[0],'1:39.463']
t['finish_label']=t['finish_label'].replace(' League race 8 (Nov 30): P3 of 15, 59:31.963, best race lap 1:40.348.','')+' League race 8 (Nov 30): P3 of 15, qualified P4, won stage 1, best race lap 1:40.348 (lap 33).'
rl=[x for x in t['race_log'] if not x['t'].startswith('League race 8')]
rl.append({'t':'League race 8 (Nov 30): P3 of 15','d':'Qualified P4 (Q2 1:46.143, T1 spin). Neutral laps 1 to 8, stayed out under the lap 1 caution, led laps 7 to 11, won stage 1. Pitted under the lap 8, 14 and 26 cautions, green flag fuel stop on lap 38. Best race lap 1:40.348 on lap 33. Lap 37 T1 exit spin and off cost P2 and damaged the car. 6 incidents, 4 at T1 exit. 14.996 s behind P2, 32.127 s ahead of ZigZagger. Grokbot read, checked against the ChatGPT recap.','s':'reported'})
t['race_log']=rl
# coach priorities for race 8
pr=t['report']['priorities']; keep=[x for x in pr if x[0] not in('T1','T15','6A','T20')]
t['report']['priorities']=[['T1','Exit is the main leak: 4 of the 6 incidents in race 8. Brake to 47 to 49 mph at the apex, then roll the trigger in as the wheel unwinds. Rear steps out in 1st gear at 30 to 55 mph.'],['T15','Exit stop on lap 47 and a 30 mph exit on lap 42. Be straight before full throttle on the exit curb, roll the trigger in.'],['6A','Held all race: no run-off in 48 laps at a 44 to 48 mph apex. Keep the same brake point.']]+keep+[['T20','One run-off on the last lap, no position lost. Straighten before full throttle, the paint is the limit.']]
t['key_issue']=t['key_issue']+' Race 8: 4 of 6 incidents were the T1 exit, 6A had none.'
# race recap card and page, corrected from Grokbot
t['last_race']['fixes']=[{'turn':'Fix 1: T1 exit','note':'4 of 6 incidents in the race. Lap 37 was a rev flare to 7914 rpm at 66 mph in 1st, which is wheelspin. Brake to 47 to 49 at the apex, then roll the trigger in as the wheel unwinds. Keep room to the left edge.','link':'https://www.twitch.tv/videos/2945791768?t=00h49m03s'},{'turn':'Fix 2: T15 exit','note':'Lap 47 stop at 0 mph and a 30 mph exit on lap 42. Be straight before full throttle. T20 on lap 48 was one run-off with no place lost, so it ranks below T15.','link':'https://www.twitch.tv/videos/2945791768?t=01h08m09s'}]
t['last_race']['foot']='Pit menu on lap 8 showed 15.0 / 17.5 / 15.0 / 15.0, wedge 50. Menu values only. No setup change from the T1 off: test the driving first. Facts checked against the video by Grokbot.'
t['last_race']['sub']='Grokbot read of the VOD, checked against ChatGPT'
R=t['race_recap']; R['sub']='PACE Round 8, Nov 30, 2026, VOD 2945791768. Grokbot read, checked against ChatGPT.'
R['verdict']='P3 of 15 in 59:31.963, lead lap. Started P4, won stage 1, led laps 7 to 11. Best race lap 1:40.348 on lap 33, 0.885 s off the 1:39.463 PB. Laps 18 to 33 before the damage ran a 1:41.29 clean median, your best race pace at COTA. The lap 37 T1 exit spin cost P2 and damaged the car (aero 70%, engine 86%), then the clean median fell to about 1:43.76. Qualifying, laps led and stage numbers come from the race hub, the lap by lap story from Grokbot reading the VOD.'
R['times']=[[('Lap %d%s'%(n(l),'' if not l.get('tags',{}).get('note') else ', '+l['tags']['note'])),str(n(l)),fm(l['lap_time_s'])] for l in tm]
R['times_note']='Game timer, read lap by lap by Grokbot. Laps not listed were cautions or partial laps. Sector splits for each lap are in Run 14 (Runs tab).'
def row(sec_,lap,lab,txt): return [sec_,lap,lab,txt]
R['stages']=[
{'name':'Qualifying','sum':'P4 (3:45.625 over 2 laps). Q1 1:52.232 from the grid, Q2 1:46.143 with a T1 exit spin at 2:35 that cost about 5 s. The pole lap was 1:40.700.','rows':[]},
{'name':'Stage 1, laps 1 to 10: neutral, then the lead','sum':'Stayed out under the lap 1 caution, took the lead on lap 7, won the stage.','rows':[
row(905,'7','P2 to P1','Restart lap 1:43.661 on neutral, in the pack. P1 at 15:05.'),
row(1048,'8','Caution, pitted','Edited tire pressures on the pit menu and pitted from P1. Restarted lap 11 still P1 (17:59), dropped to P5 by the T1 exit (18:06).')]},
{'name':'Stage 2, laps 11 to 22: two big recoveries','sum':'P15 to P5 in one lap, P3 by lap 19.','rows':[
row(1184,'14','Pitted under caution','Caution summary showed PITTED, P15. This is why you restarted lap 17 from P15 (aero was 97% at 18:29).'),
row(1215,'17','P15 to P5','1:49.975. P11 at 20:15, P7 at 20:30, P5 at 21:00. P4 on lap 18 (22:40), P3 from lap 19 (23:40).'),
row(1791,'18-22','P3, clean','Clean laps 1:41.610, 1:41.725, 1:41.156 and 1:42.129. Held P3 to the end of the stage.')]},
{'name':'Stage 3: P2, the T1 spin, the fuel stop, P3','sum':'The best laps of the night, then the lap 37 spin.','rows':[
row(1995,'23','Stayed out','Strategy menu up, P4 to P4.'),
row(2100,'26','Pitted, P13 to P3','Pitting and advancing to green flag. Restarted lap 29 from P13, P10 at 35:25, P5 at 36:00, P3 by 36:40. What you took at the stop is not visible.'),
row(2526,'33','Best lap 1:40.348','Starts at 42:06. Laps 30 to 33 were 1:41.193, 1:40.537, 1:41.379, 1:40.348, P2 from lap 31.'),
row(2637,'34','T1 slide','1:46.105. T1 exit slide in 1st gear, 55 to 29 mph, about 4 s lost.'),
row(2950,'37','T1 spin, off left','Rear out at about 30 mph, rev flare to 7914 at 66 mph in 1st (wheelspin), stopped on the left grass under the gantry at 49:16, back on at about P3. Aero 70%, engine 86% after. 2:09.786.'),
row(3056,'38','Green flag fuel stop','9 to 10 s in the box, P3 to P4, back to P3 on lap 39. Fuel estimate was 8 to 10 laps left. 17.651 s behind P2 on lap 39.'),
row(3623,'43','T1 slide','1:45.37. T1 exit slide, 26 mph low point. Damaged laps 39 to 46 ran a 1:43.76 median.'),
row(4089,'47','T15 stop','0 mph at T15, about 8 s lost. 1:51.977.'),
row(4234,'48','T20 run-off, P3','Wide onto the outside red runoff at 46 to 54 mph in 1st, back on track at 113 mph, kept P3. Official P3 at 71:51.')]}]
R['stages']=[g for g in R['stages']]
R['notes']=['League Neutral until the first caution is the stated rule. You stayed out on neutral under the lap 1 caution, took the lead on lap 7 on neutral, and pitted at the lap 8 caution where tire pressure edits were seen. Only the lap 7 restart was timed on neutral.','The lap 8 pit menu showed LF 15.0 / RF 17.5 / LR 15.0 / RR 15.0, wedge 50.0, tires 89 / 89 / 89 / 90%. These are menu values. Whether the full custom setup was loaded is not confirmed.','The lap 38 stop was a green flag fuel stop, 9 to 10 s, four tires and half a can on the lap 36 menu.','The lap 37 T1 off is a driving mistake (wheelspin), not a setup signal. Test the driving first. T1 exit was 4 of the 6 incidents, T15 exit is the second habit, and 6A had none.','ChatGPT and Grokbot agree on most of the race. Grokbot corrected three things: the best lap was lap 33, the P15 recovery started at the lap 14 caution stop and went to P5 in one lap, and T15 exit ranks above T20 as the second fix.']
R['missing']=[['What you took at the lap 26 stop','Seen as pitting, contents not visible.'],['Exact pressures after the lap 8 stop','Menu values only, the loaded setup is not confirmed.'],['Why each yellow came out','Lap 1 was other cars. Others not recorded.'],['Laps 35 and 36 split','3:30.44 together, the split is not readable.'],['HUD safety violation counts','Only 3 on the post race screen is confirmed.'],['Brake, throttle and stick inputs','Not visible on video. Needs input data.'],['Race points for the night','The hub shows stage points only.']]
R['hub']=[h for h in R['hub']]
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
print(r['best'],r['clean'],len(cs),'sector laps',len([m for m in M if m['r']=='O']),'R8 moments',len(R['times']),'times')
