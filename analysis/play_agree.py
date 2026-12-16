"""Play signs: prevalence per judge, judge-judge agreement (Cohen's kappa, bootstrap 95% CI, seed 1),
and counts per resident code where both judges say yes. Uses 'counted' (yes with evidence found in text).
Output play_out/summary.json. Human comparison is added once the human sheets are complete."""
import json,random,collections
def load(j):
    d={}
    for l in open(f'play_out/{j}.jsonl'):
        r=json.loads(l)
        if r['ok']:d[r['id']]=r
    return d
g,m=load('grok'),load('mistral');ids=sorted(set(g)&set(m))
def kappa(a,b):
    n=len(a);po=sum(x==y for x,y in zip(a,b))/n;pa=sum(a)/n;pb=sum(b)/n;pe=pa*pb+(1-pa)*(1-pb)
    return (po-pe)/(1-pe) if pe<1 else float('nan')
out={'n':len(ids),'signs':{}}
random.seed(1)
for k in('s1','s2','s3','s4'):
    a=[int(g[i]['signs'][k]['counted']) for i in ids];b=[int(m[i]['signs'][k]['counted']) for i in ids]
    bs=[]
    for _ in range(2000):
        ix=[random.randrange(len(ids)) for _ in ids];x=kappa([a[i] for i in ix],[b[i] for i in ix])
        if x==x:bs.append(x)
    bs.sort()
    res=collections.Counter(g[i]['resident'] for i,x,y in zip(ids,a,b) if x and y)
    out['signs'][k]=dict(grok_yes=sum(a),mistral_yes=sum(b),both=sum(x&y for x,y in zip(a,b)),either=sum(x|y for x,y in zip(a,b)),
        raw_yes_not_counted=dict(grok=sum(g[i]['signs'][k]['raw']=='yes' and not g[i]['signs'][k]['counted'] for i in ids),mistral=sum(m[i]['signs'][k]['raw']=='yes' and not m[i]['signs'][k]['counted'] for i in ids)),
        agree=sum(x==y for x,y in zip(a,b))/len(ids),kappa=kappa(a,b),ci=[bs[50],bs[1949]] if len(bs)>1999 else None,both_by_resident=dict(res))
json.dump(out,open('play_out/summary.json','w'),indent=1);print(json.dumps(out))
