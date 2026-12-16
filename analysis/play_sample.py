"""Draws the 60 segments for the human check of play-like behaviour: the 36 drawn on 11th Nov (seed 20261112) plus 2 more
per resident (seed 20261125), none from the first human check. Order shuffled with seed 20261125. Saves the public text and a key."""
import json,random,sys,csv
sys.argv=['x'];import judge as J
segs=J.build();pids,_=J.pilot_ids()
first=json.load(open('second_check_sample.json'))['ids']
taken=set(pids)|set(first)
rng=random.Random(20261125);byres={}
for i in sorted(segs):
    if i not in taken:byres.setdefault(i.split('|')[0],[]).append(i)
extra=[i for r in sorted(byres,key=lambda x:int(x.split()[1])) for i in rng.sample(byres[r],2)]
ids=first+extra;rng.shuffle(ids)
assert len(ids)==60 and len(set(ids))==60
pub=[];key=[]
for n,i in enumerate(ids,1):
    s=segs[i];sid='P%02d'%n
    pub.append(dict(id=sid,resident=s['resident'],window=s['window'],turns=sum(1 for l in s['text'].split('\n') if l.strip() and 'Wrote a diary entry' not in l),text=s['text']))
    key.append([sid,i.split('|')[0],i.split('|')[1],s['resident']])
json.dump(pub,open('play_segments_public.json','w'))
w=csv.writer(open('KEY play - do not open until you have finished scoring.csv','w',newline=''));w.writerow(['segment','resident','window_start','code']);w.writerows(key)
json.dump(dict(first_seed=20261112,extra_seed=20261125,ids=ids),open('play_sample.json','w'),indent=1)
import collections
print(len(pub),collections.Counter(k[1] for k in key).most_common(3),sum(len(p['text']) for p in pub),max(len(p['text']) for p in pub))
