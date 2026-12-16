"""Play signs: one human scorer (Greg, 60 segments) against each AI judge, plus judge figures over all 730 segments.
Human answers are typed in below from the Google Sheet 'Lake World play check - Greg (60 segments)' as it stood on
25th November 2026 20:42 (final), with the first-pass sign 1 answers from the frozen snapshot copy.
Cohen's kappa with bootstrap 95% interval (2,000 resamples, seed 1). Output: play_out/human_vs_judges.json"""
import json,random,collections,csv
FINAL={'s1':[16,20,29,30,40],'s2':[1,8],'s3':[8,11,16,30,40],'s4':[4,16,30,38]}
S1_FIRST=[p for p in range(1,61) if p not in (1,4,5,6,7,14,17,31,37,46)]
MODEL={1:'Haiku 5.5',2:'GPT-6 Luna',3:'DeepSeek V4 Flash',4:'Qwen3.8 Flash',5:'Gemini 3.5 Flash-Lite',6:'GLM 5.3 Flash',7:'Sonnet 5.5',8:'GPT-6.1 Sol',9:'DeepSeek V4 Pro',10:'Qwen3.8 Max',11:'Gemini 3.8 Flash',12:'GLM 5.3'}
def load(j):
    d={}
    for l in open(f'play_out/{j}.jsonl'):
        r=json.loads(l)
        if r['ok']:d[r['id']]=r
    return d
J={j:load(j) for j in('grok','mistral')}
def kappa(a,b):
    n=len(a);po=sum(x==y for x,y in zip(a,b))/n;pa=sum(a)/n;pb=sum(b)/n;pe=pa*pb+(1-pa)*(1-pb)
    return None if pe>=1 else (po-pe)/(1-pe)
def boot(a,b):
    random.seed(1);v=[]
    for _ in range(2000):
        ix=[random.randrange(len(a)) for _ in a];k=kappa([a[i] for i in ix],[b[i] for i in ix])
        if k is not None:v.append(k)
    v.sort();return [round(v[int(.025*len(v))],2),round(v[int(.975*len(v))-1],2)] if len(v)>100 else None
out={'human_vs_judge':{},'all730':{}}
segid={}
for j in J:
    for i,r in J[j].items():
        if r.get('seg'):segid[int(r['seg'][1:])]=i
assert len(segid)==60
def cmp(name,hy):
    for j in J:
        for k in([name] if name!='s1_first' else ['s1_first']):
            sign='s1' if name=='s1_first' else name
            a=[int(p in hy) for p in range(1,61)];b=[int(J[j][segid[p]]['signs'][sign]['counted']) for p in range(1,61)]
            kk=kappa(a,b)
            out['human_vs_judge'][f'{name}|{j}']=dict(human_yes=sum(a),judge_yes=sum(b),both_yes=sum(x&y for x,y in zip(a,b)),agree_pct=round(100*sum(x==y for x,y in zip(a,b))/60),kappa=None if kk is None else round(kk,2),ci=boot(a,b))
for s in('s1','s2','s3','s4'):cmp(s,set(FINAL[s]))
cmp('s1_first',set(S1_FIRST))
ids=sorted(set(J['grok'])&set(J['mistral']))
nseg=collections.Counter(i.split('|')[0] for i in ids)
for s in('s1','s2','s3','s4'):
    a=[int(J['grok'][i]['signs'][s]['counted']) for i in ids];b=[int(J['mistral'][i]['signs'][s]['counted']) for i in ids]
    kk=kappa(a,b)
    both=collections.Counter(i.split('|')[0] for i,x,y in zip(ids,a,b) if x and y)
    out['all730'][s]=dict(grok_yes=sum(a),mistral_yes=sum(b),both_yes=sum(x&y for x,y in zip(a,b)),agree_pct=round(100*sum(x==y for x,y in zip(a,b))/len(ids),1),kappa=None if kk is None else round(kk,2),ci=boot(a,b),
        both_by_model={MODEL[int(r.split()[1])]:f'{n} of {nseg[r]}' for r,n in both.most_common()})
out['n']=len(ids)
json.dump(out,open('play_out/human_vs_judges.json','w'),indent=1);print(json.dumps(out,indent=0))
