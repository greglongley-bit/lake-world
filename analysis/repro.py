import json,random,sys,time
sys.argv=['x'];import judge as J
from concurrent.futures import ThreadPoolExecutor
segs=J.build();pids,_=J.pilot_ids()
rng=random.Random(20261112)
pool=sorted(i for i in segs if i not in set(pids))
# second human-check sample: 3 per resident, not in first 60, saved with the seed
byres={}
for i in pool:byres.setdefault(i.split('|')[0],[]).append(i)
second=[i for r in sorted(byres,key=lambda x:int(x.split()[1])) for i in rng.sample(byres[r],3)]
json.dump(dict(seed=20261112,method='3 per resident, simple random from segments not in first 60',ids=second),open('second_check_sample.json','w'),indent=1)
# reproducibility: rerun Grok on 40 random segments already labelled
rng2=random.Random(7);rep=rng2.sample(sorted(segs),40)
old={}
for f in ['full','pilot']:
    for l in open(f'judge_out/grok_{f}.jsonl'):
        r=json.loads(l)
        if r['ok']:old[r['id']]=r['label']['main']
prompt=(J.H/'judge_prompt.txt').read_text()
def w(i):
    r=J.call(J.JUDGES['grok'],prompt,segs[i]['text'])
    try:p=J.parse(r['choices'][0]['message']['content'] or '')
    except Exception:p=None
    return i,(p['main'] if p and p['valid'] else None),(r.get('usage') or {}).get('cost') or 0
with ThreadPoolExecutor(16) as ex:res=list(ex.map(w,rep))
ok=[(i,n) for i,n,c in res if n]
same=sum(old[i]==n for i,n in ok)
print('rerun valid',len(ok),'same main label',same,f'{same/len(ok):.0%}','cost',round(sum(c for _,_,c in res),3))
json.dump(res,open('judge_out/repro_grok.json','w'))
