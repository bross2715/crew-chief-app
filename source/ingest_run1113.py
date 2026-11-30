"""Add Run 11 (RF 15 practice, TW3), Run 12 and Run 13 (Kahuna races KT1, KT2, neutral then custom) plus Moments from Grok DE-43/44.
Run after ingest_run910.py. Usage: python3 -I source/ingest_run1113.py <cota-sector-tracker.json> <moments tw1 tw2 json>"""
import json,re,statistics as S,sys
T=json.load(open(sys.argv[1])); MJ=json.load(open(sys.argv[2])); SS={x['id']:x for x in T['sessions']}
TG=[12.96,14.71,9.41,9.75,17.84,9.73,24.03]; SID=['S1','S2','S3','S4','S5','S6','S7']
def tier(p): return 'green' if p<=1.5 else 'amber' if p<=3 else 'orange' if p<=5 else 'red'
fm=lambda x:'%d:%06.3f'%(int(x//60),x%60)
def lapn(l): return int(l['lap_id'].split('-L')[1])
def build(sid,rid,name,tag,kind,setup,src,good,badl,spins):
    L=SS[sid]['laps']; tm=[l for l in L if l.get('lap_time_s')]; cl=[l for l in tm if l.get('clean')]
    cs=[l for l in cl if 'sectors' in l]; r={'id':rid,'name':name,'tag':tag,'kind':kind,'setup':setup,
      'best':fm(min(l['lap_time_s'] for l in tm)),'clean':fm(S.median([l['lap_time_s'] for l in cl])),
      'spread':'%.2f s'%(max(l['lap_time_s'] for l in tm)-min(l['lap_time_s'] for l in tm)),
      'src':src+' %d of %d timed laps clean (%s); sectors come from the %d clean laps that Grok could split (%s), plus or minus 0.5 s each.'%(len(cl),len(tm),', '.join('L%d'%lapn(l) for l in cl),len(cs),', '.join('L%d'%lapn(l) for l in cs)),
      'spins':spins,'speeds':{},'good':good,'bad':badl}
    if cs:
        mean=[]
        for i,x in enumerate(SID):
            m=round(S.mean([l['sectors'][x] for l in cs]),2); p=round((m-TG[i])/TG[i]*100,1); mean.append({'id':x,'mean':m,'target':TG[i],'pct':p,'tier':tier(p)})
        b=min(cs,key=lambda l:l['lap_time_s'])
        r['sectors']=mean; r['bestlap']=[{'id':x,'t':b['sectors'][x],'pct':round((b['sectors'][x]-TG[i])/TG[i]*100,1),'tier':tier((b['sectors'][x]-TG[i])/TG[i]*100)} for i,x in enumerate(SID)]
    return r
def ph(laps,best,cmed,nc,inc): return {'n':laps,'nc':nc,'best':best,'cmed':cmed,'inc':inc}
R11=build('TW3','L','Run 11 · practice, right front 15.0','Run 11 · Practice','practice',"RF 15.0 per your word (LF 17.5, rears 15.0, wedge 50). The setup screen is not in the video, so the values are not confirmed.",'Grokbot read (DE-43) of your stream.',
 ['Lap 2: 1:40.415, clean, 0.09 s off your old Run 9 best. T1 at 45 mph, inside your 40 to 45 target.','S5 (T13 to T15) was 0.28 s better than your Run 9 clean median.'],
 ['9 incidents in about 6 attempts: T1 snap, T12 ran wide, two T15 slides, 6A spin and an out-lap overshoot, 6B tire wall.','First T3 wreck on record: right wheels in the grass at the T2 exit at 107 to 114 mph, then the rear stepped out at T3 turn-in.'],
 [{'turn':'6A','n':2},{'turn':'6B','n':2},{'turn':'15','n':2},{'turn':'1','n':1},{'turn':'12','n':1},{'turn':'3','n':1}])
R11['phases']={'custom':ph(3,100.415,100.415,1,9)}
bs=lambda k:SS[k]['summary']['by_stint']
def phs(k):
    b=bs(k); o={}
    for a,z in (('neutral','neutral'),('latest','custom')):
        x=b[a]; o[z]=ph(len(x['laps']),x['best_s'],x['clean_median_s'],x['clean_n'],x['incidents'])
    return o
R12=build('KT1','M','Run 12 · Kahuna race 1 (neutral, then your setup)','Run 12 · Race','race',"Online 2-car race vs Big-Kahuna-5_, 12 laps, P1. Neutral setup from the start, then your latest setup after the pit stop (laps 6 to 12). The switch lap is a guess and the setup values are not confirmed.",'Grokbot read (DE-43) of your stream.',
 ['New best lap 1:39.463 on lap 7, 0.735 s under your old best. S2 esses and S5 (T13 to T15) were the gains.','Neutral laps 2 to 4 ran 1:40.885, 1:40.965 and 1:40.817 back to back.'],
 ['6A overshoot on lap 5 and a stop before 6A on lap 9.','T1 spin and a T19 off on lap 9 cost about 18 s.'],
 [{'turn':'6A','n':2},{'turn':'1','n':1},{'turn':'19','n':1}])
R12['phases']=phs('KT1')
R13=build('KT2','N','Run 13 · Kahuna race 2 (neutral, then your setup)','Run 13 · Race','race',"Online 2-car race vs Big-Kahuna-5_, 12 laps, P1 at the line. Neutral setup from the start, then your latest setup after the pit stop (laps 5 to 12). The switch lap is a guess and the setup values are not confirmed.",'Grokbot read (DE-43) of your stream.',
 ['You came back from a messy first half to clean 1:40.989, 1:41.820 and 1:41.058 and held the lead.'],
 ['Neutral stint had no clean lap: 5 incidents at 6A, T19, T12, T1 (contact is a guess) and T15.','6A spin on lap 5 and a T6 stop on lap 9.'],
 [{'turn':'6A','n':2},{'turn':'19','n':1},{'turn':'12','n':1},{'turn':'1','n':1},{'turn':'15','n':1},{'turn':'6','n':1}])
R13['phases']=phs('KT2')
# Moments
ty={'braking_overshoot':'Brake overshoot','off_track_wide':'Ran wide','snap_oversteer':'Snap','slide':'Slide','spin':'Spin','contact':'Contact','track_limit_slowdown':'Track limits'}
M=[]
for s in MJ['sessions']:
    for m in s['moments']:
        rid='I' if s['id']=='TW1' else {'Run 9':'J','Run 10':'K'}[m['run']]
        M.append({'r':rid,'rt':m.get('run','Run 8'),'vod':s['vod'],'lap':m['lap'],'vt':m['video_t'],'turn':str(m['turn']),'ty':ty.get(m['type'],m['type']),'n':m['note'].split(' Evidence:')[0][:150],'st':m['status'],'ph':None})
def add(rid,rt,vod,lst,phase):
    for lap,vt,turn,tyk,note,st,p in lst: M.append({'r':rid,'rt':rt,'vod':vod,'lap':lap,'vt':vt,'turn':turn,'ty':ty.get(tyk,tyk),'n':note,'st':st,'ph':p})
add('L','Run 11','2944977050',[(1,156.5,'6B','slide','rear stepped out on exit at about 75 mph, caught it','seen',None),(3,396.0,'1','snap_oversteer','exit snap, 43 down to 12 mph','seen',None),(3,434.0,'12','off_track_wide','braked late, ran wide into the run-off','seen',None),(3,448.0,'15','slide','exit slide at about 27 mph, held it','seen',None),(4,525.5,'6A','spin','spin with smoke in the run-off','seen',None),(4,530.5,'6B','contact','off left into the grass, hit the tire wall','seen',None),(5,701.5,'15','spin','spun into the grass, rejoined with a car passing','seen',None),(6,767.5,'3','spin','FIRST T3 WRECK: right wheels in the grass at the T2 exit at 107 to 114 mph, rear stepped out at T3 turn-in, slid into the grass','seen',None),('out',840.0,'6A','braking_overshoot','braking overshoot, 57 to 0 mph, stopped in the run-off','seen',None)],None)
add('M','Run 12','2944990579',[(5,439.5,'6A','braking_overshoot','overshot into the run-off and stopped, kahuna close behind','seen','neutral'),(9,863.5,'1','spin','spin with smoke','seen','custom'),(9,888.5,'6A','contact','stopped on track before 6A with a car alongside, cause unclear','guess','custom'),(9,951.0,'19','off_track_wide','off on the right and stopped','seen','custom')],None)
add('N','Run 13','2945005174',[(1,114.5,'6A','braking_overshoot','ran onto the run-off (spotter: you cannot cut the corner)','seen','neutral'),(2,297.0,'19','off_track_wide','blue and white run-off at 15 mph','seen','neutral'),(3,378.5,'12','spin','spin with smoke, stopped','seen','neutral'),(4,460.0,'1','contact','side by side with kahuna, contact is a guess','guess','neutral'),(4,512.5,'15','spin','stopped','seen','neutral'),(5,620.0,'6A','spin','spin','seen','custom'),(9,1036.0,'6','spin','stopped (turn read from the minimap, plus or minus 1 turn)','guess','custom')],None)
D=json.load(open('data.json')); t=[x for x in D['tracks'] if x['track']=='COTA'][0]; c=t['crew']
c['runs']=[r for r in c['runs'] if r['id'] not in('L','M','N')]+[R11,R12,R13]
t['moments']=M
t['pb']=99.463
t['pb_status']='Run 12 lap 7 (Kahuna race 1): neutral setup until the pit stop, then your latest setup. The switch lap is a guess and the setup is not confirmed.'
t['neutral_rule']='League rule (your word): the lobby, qualifying and the race up to the first caution all run on the game NEUTRAL setup. You switch to your own setup only after that caution.'
p=t['progress']
for i,x in enumerate(p['stats']):
    if x[0] in('Best lap','Best race lap'): p['stats'][i]=[x[0],'1:39.463']
    if x[0]=='Since baseline': p['stats'][i]=[x[0],'-4.024 s']
t['finish_label']=t['finish_label'].split(' Run 12:')[0].replace('Best lap overall 1:40.198 (Run 8)','Best lap overall 1:39.463 (Run 12)')+' Run 12: new best 1:39.463 in Kahuna race 1.'
rl=[r for r in t['race_log'] if not r['t'].startswith(('Run 11','Run 12 and 13'))]
rl.append({'t':'Run 11: practice, right front 15.0 (Nov 29)','d':'3 timed laps, 1 clean (1:40.415). 9 incidents in about 6 attempts, 4 garage resets, first T3 wreck on record. Not a clean read on RF 15.0.','s':'reported'})
rl.append({'t':'Run 12 and 13: Kahuna races, neutral then your setup (Nov 29)','d':'Two 12-lap online races vs Big-Kahuna-5_, P1 both. New best 1:39.463 (Run 12 lap 7). Neutral stints: 9 laps, 3 clean, best 1:40.817, 6 incidents. Your-setup stints: 15 laps, 7 clean, best 1:39.463, 5 incidents.','s':'reported'})
t['race_log']=rl
c['tested']=[x for x in c['tested'] if not x[0].startswith('Run 11')]+[['Run 11 to 13: RF 15.0 (practice) and neutral vs your setup (races)','Practice: 1 clean lap 1:40.415, 9 incidents in about 6 attempts. Races, your-setup stints: clean median 1:41.505 (7 clean of 15), 5 incidents in 15 laps. Run 9 for comparison: clean median 1:41.58, 3 incidents in 8 laps.','Inconclusive. Judged on your-setup stints only, pace passes (within 0.2 s) and incidents per lap are even (0.33 vs 0.38). Practice fails on snaps, but it was a rough session with traffic and 4 resets. The setup is not confirmed in any of the three videos.']]
c['next']={'title':'Run 14: confirm the setup, then repeat Run 11 clean','change':{'name':'Nothing new: confirm RF 15.0 on camera','from':'17.5','to':'15.0','why':'Run 11 and the races say RF 15.0, but no video shows the setup screen. We cannot judge a setup we cannot see.'},
 'hold':'Everything else stays: LF 17.5, rears 15.0, wedge 50, Braking 70, Throttle Non Linear 70.',
 'plan':['Open the garage on stream and show all four pressures and the wedge, and say the setup out loud.','Solo, 8 laps, same fuel and tires as Run 9 and Run 11.','Keep RF 15.0 if the clean median is within 0.2 s of Run 9 (1:41.58) and incidents are 3 or fewer in 8 laps. Otherwise RF goes back to 17.5.','Neutral work comes first: run a separate stint on the NEUTRAL setup and count clean laps, since that is how every league race starts.'],
 'targets':[['6A','Brake earlier at the gantry and stay on the brake to about 45 mph. Past the blue and white, do not try to make the corner.'],['T19','Do not cut the curb if the T18 exit was wide or on the curb.'],['T15','Be straight before full throttle on the exit curb. Roll the trigger in.'],['T2 to T3','If wheels drop at the T2 exit, lift and straighten before the T3 turn-in.']],
 'report':'Best lap, clean median, incidents per lap, and clean laps on neutral. Show the garage screen and say the setup out loud.',
 'race':'Race setup stays fronts 17.5, rears 15.0, wedge 50. Remember the league starts on NEUTRAL until the first caution.',
 'then':'After the first caution you switch to your own setup. Until then only your driving counts.'}
t['key_issue']='League races start on NEUTRAL until the first caution, so clean neutral laps decide the start. Neutral laps in your two races: 9 laps, 3 clean, 6 incidents. 6A is the main leak (11 incidents on record), then T19, T15 and T1.'
t['next_obj']='Run 14: show the setup screen, repeat the RF 15.0 test solo (8 laps), plus a separate neutral stint to count clean laps.'
t['report']['priorities']=[['6A','Brake earlier at the gantry and stay on the brake to about 45 mph. 11 incidents on record, 6 of them in one night. If you are past the blue and white, do not try to make the corner.'],['T19','Curb use. Skip the cut when the T18 exit is wide. Two neutral-start wrecks here.'],['T15','Be straight before full throttle on the exit curb. Three incidents on Nov 29.'],['T2 to T3','First T3 wreck on record. If wheels drop at the T2 exit, lift and straighten before turn-in.'],['T1','Snaps came back. Brake earlier, 40 to 45 mph at the apex, throttle as the wheel unwinds.']]
t['report']['head']=t['report']['head'].replace('Best 1:40.198 (Run 8, lap 3)','Best 1:39.463 (Run 12, lap 7)')
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
for r in (R11,R12,R13): print(r['id'],r['best'],r['clean'],'sectors' in r,r['phases'])
print(len(M),'moments')
