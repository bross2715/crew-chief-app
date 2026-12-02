"""Add Bristol (practice tests 1 to 3, Dec 1) to data.json from Grokbot DE-47/47b reads in crew-chief-hq/feedback.
Sources: GROKBOT-session-bristol-test1, GROKBOT-session-bristol-test2-3, GROKBOT-bristol-setup-change-log, the three transcripts.
Lap times are the game timer read by Grokbot from the HUD (reported). Setups for tests 1 and 2 are Brandon's word, test 3 garage values were read off the screen.
Usage: python3 -I source/ingest_bristol.py   (then python3 -I source/build.py)"""
import json

D = json.load(open('data.json'))

# (test, lap, time, flag) flag: None, 'inc' = incident lap, 'pack' = traffic alongside
T1 = [(1, 16.235), (2, 16.343), (3, 15.995), (4, 15.823), (5, 16.208), (6, 16.279), (7, 19.312, 'inc'), (8, 16.091),
      (9, 16.316), (10, 16.504), (11, 16.242), (12, 16.451, 'pack'), (13, 16.164)]
T2 = [(10, 16.231), (11, 16.248), (12, 16.182), (13, 16.377), (14, 16.277), (15, 16.409), (16, 16.125), (17, 16.123),
      (18, 16.236), (19, 17.316, 'inc'), (20, 16.086), (21, 18.278, 'inc'), (22, 16.384), (23, 16.090), (24, 16.363),
      (25, 16.312), (26, 16.434), (27, 16.099), (28, 16.063), (29, 16.297), (30, 16.640), (31, 16.406), (32, 16.430)]
T3 = [(35, 15.813, None, 'S3-A'), (36, 16.052, None, 'S3-A'), (37, 16.081, None, 'S3-A'),
      (40, 16.341, None, 'S3-B'), (41, 16.245, None, 'S3-B'), (42, 16.723, None, 'S3-B'), (43, 16.549, None, 'S3-B'),
      (44, 16.042, None, 'S3-B'), (45, 16.049, None, 'S3-B'), (46, 16.519, 'pack', 'S3-B'), (47, 16.272, None, 'S3-B'),
      (48, 16.191, None, 'S3-B'),
      (51, 15.914, None, 'S3-C'), (52, 16.778, None, 'S3-C'), (53, 16.255, None, 'S3-C')]
SET = {'S3-A': 'BRI-02', 'S3-B': 'BRI-03', 'S3-C': 'BRI-04'}

laps = [x for x in D['laps'] if x['track'] != 'Bristol']
seq = 0
def add(lap, label, flag):
    global seq
    seq += 1
    r = {'track': 'Bristol', 'seq': seq, 'lap': lap, 'label': label, 'status': 'reported', 'series': 'main'}
    if flag == 'pack': r['pack'] = True
    if flag == 'inc': r['label'] += ', incident lap'
    laps.append(r)
for t in T1:
    add(t[1], 'BRI-01 · test 1 lap %d' % t[0], t[2] if len(t) > 2 else None)
for t in T2:
    add(t[1], 'BRI-01 · test 2 lap %d' % t[0], t[2] if len(t) > 2 else None)
for t in T3:
    add(t[1], '%s · test 3 lap %d' % (SET[t[3]], t[0]), t[2])
D['laps'] = laps

NEU = '15 / 25 / 15 / 25, wedge 50'
setups = [x for x in D['setups'] if x['track'] != 'Bristol']
setups += [
 {'track': 'Bristol', 'id': 'BRI-01', 'lf': 15.0, 'rf': 25.0, 'lr': 15.0, 'rr': 25.0, 'wedge': '50.0', 'preset': 'Neutral',
  'best_lap': 15.823,
  'handling': 'Tests 1 and 2 (Brandon\'s word, no garage screen). Test 1: spin at the T2 exit on lap 7 right after a wall hit, two near-snaps in T1 to T2, 11 clean laps. Test 2: no spins, 21 clean laps, double lifts in T1 to T2 early on, on the T2 exit wall twice, two frontstretch inside wall hits. RF wore about 1.25% a lap, 71% by lap 33',
  'status': 'tested', 'band': 'best 15.823 (test 1), clean median 16.242 test 1 and 16.277 test 2',
  'verdict': 'Baseline. League races start on Neutral, so these laps decide the start. Loose on the T2 exit in test 1, milder in test 2'},
 {'track': 'Bristol', 'id': 'BRI-02', 'lf': 17.5, 'rf': 20.0, 'lr': 15.0, 'rr': 22.5, 'wedge': '48.5', 'preset': None,
  'best_lap': 15.813,
  'handling': 'Test 3 stint 1 (Brandon\'s own setup, garage screen seen). 3 laps, no snaps, no wall. Aero 71% and engine 82% from damage taken before the stream. T3 to T4 4.43 s, 113 mph minimum',
  'status': 'tested', 'band': 'best 15.813, 3 laps, median 16.052',
  'verdict': 'Best lap of the day but only 3 laps on damaged aero. Too few laps to rank the setup'},
 {'track': 'Bristol', 'id': 'BRI-03', 'lf': 17.5, 'rf': 20.0, 'lr': 15.0, 'rr': 22.5, 'wedge': '47.5', 'preset': None,
  'best_lap': 16.042,
  'handling': 'Test 3 stint 2 (Brandon, wedge down 1.0). 9 laps, 7 clean. T3 to T4 about 0.2 s slower (minimum 113 to 106 mph). No drive or a lift off T2 on laps 40, 42 and 43, cause not visible from the chase cam',
  'status': 'tested', 'band': 'best 16.042, clean median 16.245',
  'verdict': 'Slower in T3 to T4. Not isolated: the next stint kept wedge 47.5 and T3 to T4 came back'},
 {'track': 'Bristol', 'id': 'BRI-04', 'lf': 17.5, 'rf': 17.5, 'lr': 15.0, 'rr': 15.0, 'wedge': '47.5', 'preset': None,
  'best_lap': 15.914,
  'handling': 'Test 3 stint 3 (Claude\'s suggestion, RF down 2.5 and RR down 7.5). 3 laps, 2 clean. Best T3 to T4 of the day, 4.37 s on lap 51. T1 to T2 did not improve. Lap 52 flat 116 mph off T2 then a lift',
  'status': 'tested', 'band': 'best 15.914, clean median 16.084',
  'verdict': 'Promising, not proven. Fresh tires and repaired aero (100% and 99%) in the same stint. Needs 8 to 10 laps at the same fuel and tire wear as BRI-03'},
]
D['setups'] = setups

rows = [r[:] for r in [x for x in D['tracks'] if x['track'] == 'COTA'][0]['controller']['rows']]
for r in rows:
    if r[0] == 'Braking Strength': r[1] = 65
ctrl = {'device': 'DualSense, automatic', 'status': 'COTA custom, Braking Strength 65', 'rows': rows,
        'note': 'These are the COTA custom values with Braking Strength dropped to 65 (Brandon\'s word, the only change he made for Bristol). Throttle Non Linear 80 is the next test and is not loaded yet. An oval profile from a community guide (Steering Non Linear 50, Throttle and Brake Non Linear 100) is queued as a later A/B test. No Bristol specific controller values exist anywhere, so every value here is a test, not a recommendation.'}

FL = [
 'Best lap 15.813 is test 3 lap 35 on BRI-02, 3 laps only on a damaged car. Neutral best is 15.823 (test 1 lap 4) | ',
 'Lap times are the game timer read by Grokbot from the stream HUD. Tests 1 and 2 setup is Brandon\'s word, test 3 garage values were read off the screen | ',
 'Practice goal 14.976. The lobby leader ran 14.816. Best sectors from test 3 add up to about 15.59 (plus or minus 0.15), so line alone leaves about 0.6 s to find | ',
 'Test 1 incidents were all in T1 to T2. Lap 7: gas went in while still on the T2 exit wall, rear stepped out (rev flare to about 6600 at 87 mph), cost about 3.1 s | ',
 'Test 2 laps 19 and 21 hit the inside pit wall right after the line, cost about 1.1 s and 2.1 s | ',
 'T1 to T2 stayed at 4.54 to 4.58 s through every garage change against 4.62 on Neutral. That is line, not setup (Grokbot guess) | ',
 'BRI-04 pressure change is confounded: fresh tires and repaired aero in the same stint, only 3 laps | ',
 'Every tire reads cooler in the middle than at the edges. RF is the hot, fast wearing tire (308 degree edge, about 1.25% a lap on Neutral) | ',
 'Whether the T2 exit lifts in stint 2 are the rear stepping out is not visible from the chase cam (not confirmed) | ',
 'Test 3 camera was chase cam except hood and cockpit at 6:24 to 6:28. Fixed car values read off the garage screen: springs 1410 / 1680 / 1087.5 / 1425, brake bias 58%, rear end 5.200']
flags = ' | '.join(x.rstrip(' |') for x in FL)

race_log = [
 {'t': 'Test 1, Neutral (Dec 1)', 'd': '13 timed laps, best 15.823 on lap 4, clean median 16.242. One spin at the T2 exit on lap 7 (about 3.1 s), two near-snaps and a wall hug in T1 to T2. Tires at lap 11: LF 93, RF 86, LR 93, RR 90. Aero 86% after the wall hit. Grokbot read of the stream', 's': 'reported'},
 {'t': 'Test 2, Neutral (Dec 1)', 'd': '23 timed laps, 21 clean, best 16.063, clean median 16.277. No spins. Two frontstretch inside wall hits (laps 19 and 21) and the T2 exit wall on laps 12 and 31. RF 71% by lap 33. Fuel about 1 lap per lap', 's': 'reported'},
 {'t': 'Test 3, three setups (Dec 1)', 'd': '15 timed laps, 12 clean, best 15.813, clean median 16.136, the best median of the three tests. BRI-02 to BRI-03 (wedge 48.5 to 47.5) to BRI-04 (RF 17.5, RR 15.0). No spins and no T2 exit wall laps. Last change was Claude\'s suggestion', 's': 'reported'},
]

snaps = [
 {'label': 'Test 1 · lap 11 · Neutral', 'setup': NEU, 'aero': 86, 'engine': 100, 'radiator': 100, 'fuel': '79 laps', 'best': 15.823, 'prev': 16.504,
  'tires': {'lf': {'p': 93, 't': [196, 141, 165]}, 'rf': {'p': 86, 't': [308, 202, 231]}, 'lr': {'p': 93, 't': [182, 137, 175]}, 'rr': {'p': 90, 't': [230, 174, 212]}},
  'read': ['RF is the limiting tire: 86% against 90 to 93% on the others at about lap 11 (read off the game panel)',
           'RF edge is 308 degrees. Every tire is cooler in the middle than at the edges. Pressure or camber question, not settled',
           'Aero 86% after one T2 wall hit',
           'Practice wear setting was not visible, so the wear rate is a rough one reading number']},
 {'label': 'Test 3 · lap 38 · BRI-02', 'setup': '17.5 / 20.0 / 15.0 / 22.5, wedge 48.5', 'aero': 71, 'engine': 82, 'radiator': 100, 'fuel': '84 laps', 'best': 15.813, 'prev': 16.081,
  'tires': {'lf': {'p': 97, 't': [190, 143, 161]}, 'rf': {'p': 94, 't': [308, 191, 231]}, 'lr': {'p': 97, 't': [178, 135, 172]}, 'rr': {'p': 96, 't': [239, 173, 220]}},
  'read': ['Only 3 laps on these tires, so the wear is not comparable with test 1',
           'RF edge is still 308 degrees even at 20.0 psi',
           'Aero 71% and engine 82% from damage taken before the stream, so the best lap of the day came on a damaged car']},
]

entry = {
 'track': 'Bristol', 'link': 'bristol', 'active': True, 'ai': None, 'pb': 15.813,
 'pb_status': 'reported',
 'target': 14.976, 'comp_lap': None, 'long_run': None, 'finish': None,
 'pref_race': 'Not set yet. Neutral until the first caution (15.0 / 25.0 / 15.0 / 25.0, wedge 50), then your own setup. BRI-04 needs a longer run first',
 'key_issue': 'T1 to T2: every incident in test 1 was there and the sector never improved with any setup change (4.54 to 4.58 s). Fix the T2 exit (no gas while on the wall, drive off the corner, do not coast) and carry 110 mph or more through the middle on the lap 35 line. RF is the limiting tire.',
 'next_obj': 'Neutral, Throttle Non Linear 70 to 80, 15 laps, against test 2 (clean median 16.277). Then 10 laps on BRI-04 at the same fuel and tire wear. One change per run.',
 'flags': flags,
 'finish_label': 'Practice only, no league race yet. Online practice lobby with traffic, DualSense on automatic.',
 'controller': ctrl, 'race_log': race_log, 'snaps': snaps,
 'pace_note': 'Online practice lobby with traffic. Practice goal 14.976, lobby leader 14.816. Best sectors from test 3 add up to about 15.59, plus or minus 0.15. Neutral clean medians 16.242 and 16.277, test 3 clean median 16.136.',
}
D['tracks'] = [x for x in D['tracks'] if x['track'] != 'Bristol']
for x in D['tracks']:
    if x['track'] == 'COTA': x['active'] = False
D['tracks'].append(entry)
D['updated'] = '2026-12-01'
json.dump(D, open('data.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print('Bristol laps', len([x for x in D['laps'] if x['track'] == 'Bristol']), 'setups', len([x for x in D['setups'] if x['track'] == 'Bristol']))
