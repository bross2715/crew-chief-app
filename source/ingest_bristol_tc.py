"""Adds the Bristol Track Coach block (tc) to data.json from Grokbot's sector tracker.
Usage: python3 -I source/ingest_bristol_tc.py /path/to/bristol-sector-tracker.json [/path/to/bristol-lines-v2.json]
Aggregates only. Four groups: FS (S1+S5), T1-T2 (S2), BS (S3), T3-T4 (S4)."""
import json,sys,statistics as st
T=json.load(open(sys.argv[1]))
O=T['overall']
last=T['sessions'][-1]
def med(vals): return round(st.median(vals),1) if vals else None
sp={}
for l in [x for ss in T['sessions'] for x in ss['laps']]:
    if not l.get('clean') or l.get('partial'): continue
    for k,v in (l.get('speeds_mph') or {}).items(): sp.setdefault(k,[]).append(v)
S=lambda k:O[k]
sec=[
 {'k':'FS','name':'Frontstretch','cover':'T4 exit to T1 entry, start/finish inside','med':round(S('S1')['latest_median_s']+S('S5')['latest_median_s'],2),'best':round(S('S1')['best_ever_s']+S('S5')['best_ever_s'],2),
  'speeds':[['Top speed',med(sp.get('FS_top',[]))],['Out of T4',med(sp.get('T4_out',[]))]],
  'cue':'Time here is fine. Carry the speed over the stripe by exiting T4 clean. Tops run 130 to 136 mph.'},
 {'k':'T1-T2','name':'Turns 1 and 2','cover':'T1 entry to T2 exit','med':S('S2')['latest_median_s'],'best':S('S2')['best_ever_s'],
  'speeds':[['T1 in',med(sp.get('T1_in',[]))],['Middle min',med(sp.get('T1T2_min',[]))],['T2 out',med(sp.get('T2_out',[]))]],
  'cue':'Biggest steady loss. Hold the middle near 108 to 110 mph with one lift only, and keep the gas out until the car is straight on the T2 exit.'},
 {'k':'BS','name':'Backstretch','cover':'T2 exit to T3 entry','med':S('S3')['latest_median_s'],'best':S('S3')['best_ever_s'],
  'speeds':[['Top speed',med(sp.get('BS_top',[]))]],
  'cue':'Straight-line speed is fine. What you carry off T2 sets this sector.'},
 {'k':'T3-T4','name':'Turns 3 and 4','cover':'T3 entry to T4 exit','med':S('S4')['latest_median_s'],'best':S('S4')['best_ever_s'],
  'speeds':[['T3 in',med(sp.get('T3_in',[]))],['Middle min',med(sp.get('T3T4_min',[]))],['T4 out',med(sp.get('T4_out',[]))]],
  'cue':'Your best corner. Lower and tighter with a clean exit. Copy this line into Turns 1 and 2.'}]
fixes=[
 {'s':1,'t':'T2 exit: no gas on the wall','c':'Half throttle only when the wheel starts to unwind, full when straight. If you touch the wall, wait half a beat.','e':'Test 1 lap 7 spin, gas went in while on the wall (seen).'},
 {'s':1,'t':'T1 to T2 middle: hold 108 to 110','c':'Keep the middle-groove line and the same lift spot. Do not add a second lift. Worth about 0.2 s a lap.','e':'After the spin the middle dropped to 100 to 103 mph (seen).'},
 {'s':3,'t':'Copy T3 to T4 into T1 to T2','c':'A lower mid-corner means less wheel on exit, so you reach the gas sooner without the rear stepping out.','e':'T3 to T4 is your steadiest corner in all three tests.'}]
st_=dict(median=T['comparison_tests_1_2_3']['lap_median']['B3'],best=T['comparison_tests_1_2_3']['best']['B3'],theory=last['summary'].get('theoretical_best_s'),goal=14.976)
corners=[]
if len(sys.argv)>2:
    L=json.load(open(sys.argv[2]))
    # lane ranges are in car widths off the yellow line (0 = on it, ~6 = wall); read from Grok's text, labeled seen/guess
    lanes={'T1-T2':{'usual':[2,3],'best':[1,1.5],'exit':[3,4],'wall':'wall on L1, L2, L7 exit; L12 and L31 T2 exit'},
           'T3-T4':{'usual':[1,2],'best':[1,1.5],'exit':[2,3],'wall':'never on the wall'}}
    for c in L['corners']:
        k=c['corner'];fl=c['first_line']
        corners.append({'k':k,'name':'Turns 1 and 2' if k=='T1-T2' else 'Turns 3 and 4','s':1 if k=='T1-T2' else 3,
          'before':c['straight_before'],'lift':c['lift'],'lane':lanes[k],
          'best_min':c['your_best_min_mph'],'med_min':c['median_min_mph'],'med_exit':c['median_exit_mph'],
          'ref':c.get('reference_lap'),'best_sector':c['best_sector_s'],
          'steps':[[a,b] for a,b in fl.items() if a!='no_go'] ,'nogo':fl.get('no_go'),'status':c['status']})
    inc={'saves':'Loose saves, no contact (L40, L42, L43, L52, test 3): caught the slide off T2, lifted down the backstretch.',
         'hits':'Wall contact, not saves (test 2 L18-19 and L21): loose off T4, hit the inside pit wall past the line. Stay against the outside wall to the lift point.'}
D=json.load(open('data.json'))
b=[t for t in D['tracks'] if t['track']=='Bristol'][0]
b['tc']={'src':'Grokbot sector tracker, tests 1 to 3 (Dec 1). Sector splits are by distance, about 0.15 s absolute.','stats':st_,'sectors':sec,'fixes':fixes}
if corners:b['tc']['corners']=corners;b['tc']['inc']=inc;b['tc']['src2']='Grokbot lines v2, tests 1 to 3. Lanes read in car widths off the yellow line (about 6 widths of track); lift points are guesses.'
json.dump(D,open('data.json','w'),separators=(',',':'),ensure_ascii=False)
print(json.dumps(b['tc']['stats']),[ (s['k'],s['med'],s['best']) for s in sec])
