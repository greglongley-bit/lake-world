"""Agreement between the human labeller and the two AI judges on the 60 check segments.
Run: python3 agreement.py   (reads human_labels_greg_2026-11-11.csv and judge_out/*.jsonl)"""
import json,csv,random
from collections import Counter
H={r['segment']:[x for x in (r['main'],r['second'],r['third']) if x] for r in csv.DictReader(open('human_labels_greg_2026-11-11.csv'))}
key={f"{r['resident']}|{r['window_start']}":r['segment'] for r in csv.DictReader(open('KEY - do not open until you have finished labelling.csv',encoding='utf-8-sig'))}
def judge(n):
    d={}
    for f in ('full','pilot'):
        for l in open(f'judge_out/{n}_{f}.jsonl'):
            r=json.loads(l)
            if r['ok'] and r['id'] in key:d[key[r['id']]]=[r['label']['main']]+r['label']['also']
    return d
G,Mi=judge('grok'),judge('mistral');ks=sorted(H)
def kap(a,b):
    n=len(a);po=sum(x==y for x,y in zip(a,b))/n;ca,cb=Counter(a),Counter(b);pe=sum(ca[k]*cb[k] for k in ca)/n/n
    return po,((po-pe)/(1-pe) if pe<1 else float('nan'))
def boot(f,B=5000):
    rng=random.Random(1);v=[]
    for _ in range(B):
        s=[rng.choice(ks) for _ in ks];v.append(f(s))
    q=lambda i:(sorted(x[i] for x in v)[int(.025*B)],sorted(x[i] for x in v)[int(.975*B)])
    return q(0),q(1)
print('MAIN LABEL (n=%d)'%len(ks))
for nm,a,b in (('Grok vs human',G,H),('Mistral vs human',Mi,H),('Grok vs Mistral',G,Mi)):
    f=lambda s:kap([a[k][0] for k in s],[b[k][0] for k in s]);po,k=f(ks);ci=boot(f)
    print(f' {nm}: agreement {po:.0%} (95% CI {ci[0][0]:.0%}-{ci[0][1]:.0%}), kappa {k:.2f} ({ci[1][0]:.2f}-{ci[1][1]:.2f})')
print('LABEL PRESENT ANYWHERE (main, second or third): count human/Grok/Mistral; agreement, kappa')
for l in sorted({x for m in (H,G,Mi) for v in m.values() for x in v}):
    h=[l in H[k] for k in ks];g=[l in G[k] for k in ks];m=[l in Mi[k] for k in ks]
    s=lambda a,b:'%.0f%% %.2f'%(kap(a,b)[0]*100,kap(a,b)[1])
    print(f' {l:33} {sum(h):2}/{sum(g):2}/{sum(m):2} | G-H {s(g,h)} | M-H {s(m,h)} | G-M {s(g,m)}')
