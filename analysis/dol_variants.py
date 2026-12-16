"""Division-of-labour index under the three normalisations in Gorelick and Bertram (2007): mutual entropy divided by
the entropy of tasks, of individuals, or their geometric mean. Same data and shuffle baseline as three_analyses.py."""
import json,math,random,collections as C
T=[json.loads(l) for l in open('../run_long1_FINAL_BACKUP/turns.jsonl')]
def H(c):
    n=sum(c.values());return -sum(v/n*math.log2(v/n) for v in c.values() if v)
def parts(P):
    rc=C.Counter(r for r,a in P);ac=C.Counter(a for r,a in P);j=C.Counter(P);n=len(P)
    I=sum(v/n*math.log2((v/n)/((rc[r]/n)*(ac[a]/n))) for (r,a),v in j.items())
    return I,H(ac),H(rc)
for lab,drop in(('all actions',()),('without walking',('MoveTo',))):
    P=[(x['name'],x['action']) for x in T if x.get('parsed') and x.get('action') and x['action']!='semantic_memory' and x['action'] not in drop]
    I,Ht,Hi=parts(P)
    obs=(I/Ht,I/Hi,I/math.sqrt(Ht*Hi))
    rng=random.Random(1);rs=[r for r,a in P];as_=[a for r,a in P];mx=[0,0,0]
    for _ in range(5000):
        rng.shuffle(rs);i2,ht,hi=parts(list(zip(rs,as_)))
        for k,v in enumerate((i2/ht,i2/hi,i2/math.sqrt(ht*hi))):mx[k]=max(mx[k],v)
    print('%s: n=%d residents=%d actions=%d | I=%.3f bits, H(actions)=%.3f, H(residents)=%.3f'%(lab,len(P),len({r for r,a in P}),len({a for r,a in P}),I,Ht,Hi))
    for nm,o,m in zip(('divided by entropy of actions','divided by entropy of residents (main figure in the paper)','divided by geometric mean'),obs,mx):
        print('   %-52s %.3f   highest of 5,000 shuffles %.4f'%(nm,o,m))
