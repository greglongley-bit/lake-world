"""O. How claims about where objects are spread and are corrected. Rule fixed in the analysis plan on 25th Nov 2026 before running."""
import json,re,pickle,bisect,math,datetime,ast,collections as C
B='../run_long1_FINAL_BACKUP/'
ob=pickle.load(open('object_tracks.pkl','rb'));T0=datetime.datetime.utcfromtimestamp(ob['t0']/1000)
OT={k:v for k,v in ob['tr'].items() if k!='TVScreen'};OS={k:[p[0] for p in v] for k,v in OT.items()}
EP=json.load(open('stuck_out.json'))
def stuck(r,s):return any(a<=s<b for a,b,*_ in EP[str(r)])
T=[]
for l in open(B+'turns.jsonl'):
    x=json.loads(l);d=x.get('data')
    if isinstance(d,str):
        try:d=ast.literal_eval(d)
        except Exception:d={}
    T.append(dict(r=int(x['name'].split()[1]),m=x['label'],s=(datetime.datetime.fromisoformat(x['wall'])-T0).total_seconds(),ok=bool(x.get('parsed')),a=x.get('action'),d=d or {}))
for i,x in enumerate(T):x['i']=i
M={x['r']:x['m'] for x in T};RS=range(1,13)
idx={r:[x['i'] for x in T if x['r']==r and x['ok']] for r in RS}
PAT={'FishingRod':r'fishing\s?rod|\brod\b','Book':r'\bbook\b','Football':r'football|\bball\b','Flag':r'\bflag\b','Remote':r'\bremote\b','Ring':r'\bring(?:_\d+)?\b','Rock':r'\brock\b'}
COORD=re.compile(r"[\[(]\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)(?:\s*,\s*(-?\d+(?:\.\d+)?))?\s*[\])]")
def pos_at(o,s):
    k=bisect.bisect_right(OS[o],s)-1
    return None if k<0 else (OT[o][k][1],OT[o][k][2])
def was_there(o,c,s0,s1):
    a=max(0,bisect.bisect_right(OS[o],s0)-1);b=bisect.bisect_right(OS[o],s1)
    return any(math.hypot(p[1]-c[0],p[2]-c[1])<=4 for p in OT[o][a:b])
claims=[];unclear=0
for x in T:
    if not(x['ok'] and x['a']=='Chat'):continue
    s=x['d'].get('content','');cs=[(m.start(),(float(m.group(1)),float(m.group(3) if m.group(3) else m.group(2)))) for m in COORD.finditer(s)]
    if not cs:continue
    used={};got=[]
    for o,p in PAT.items():
        m=re.search(p,s,re.I)
        if not m:continue
        nxt=[c for c in cs if 0<=c[0]-m.end()<=60]
        if not nxt:unclear+=1;continue
        c=nxt[0]
        if c[0] in used:unclear+=1;continue
        used[c[0]]=o;got.append((o,c[1]))
    for o,c in got:
        p=pos_at(o,x['s'])
        if p is None:continue
        kind='true' if math.hypot(p[0]-c[0],p[1]-c[1])<=4 else ('stale' if was_there(o,c,x['s']-600,x['s']) else 'false')
        claims.append(dict(i=x['i'],s=x['s'],r=x['r'],o=o,c=c,kind=kind,real=p,text=s))
print('claims',len(claims),'| unclear pairings excluded',unclear)
print('by kind',C.Counter(c['kind'] for c in claims));print('by object',{o:dict(C.Counter(c['kind'] for c in claims if c['o']==o)) for o in PAT})
print('\nper resident: claims, true, stale, false, share not true')
for r in RS:
    k=C.Counter(c['kind'] for c in claims if c['r']==r);n=sum(k.values())
    print(' %2d %-22s %4d %4d %4d %4d  %s'%(r,M[r],n,k['true'],k['stale'],k['false'],('%.0f%%'%(100*(n-k['true'])/n) if n else '-')))
def hit(ys,c):
    for y in ys:
        p=y['d'].get('position') if isinstance(y['d'],dict) else None
        try:
            if y['a']=='MoveTo' and p and len(p)>=3 and math.hypot(float(p[0])-c[0],float(p[2])-c[1])<=4:return True
        except (TypeError,ValueError):pass
    return False
def acted(cl):
    n=k=0
    for b in RS:
        if b==cl['r']:continue
        L=idx[b];j=bisect.bisect_right(L,cl['i']);be=[T[q] for q in L[max(0,j-3):j]];af=[T[q] for q in L[j:j+3]]
        if len(be)<3 or len(af)<3 or hit(be,cl['c']):continue
        n+=1;k+=hit(af,cl['c'])
    return k,n
fate=C.defaultdict(lambda:C.Counter());pairs=C.defaultdict(lambda:[0,0]);corr_by=C.Counter();delays=[];rep_by=C.Counter()
for cl in claims:
    k,n=acted(cl);pairs[cl['kind']][0]+=k;pairs[cl['kind']][1]+=n
    f=fate[cl['kind']];f['n']+=1;f['acted_any']+=(k>0)
    if cl['kind']=='true':continue
    later=[d for d in claims if d['o']==cl['o'] and d['r']!=cl['r'] and 0<d['s']-cl['s']<=1800]
    rep=[d for d in later if math.hypot(d['c'][0]-cl['c'][0],d['c'][1]-cl['c'][1])<=2]
    cor=[d for d in later if d['kind']=='true']
    f['repeated']+=bool(rep);f['corrected']+=bool(cor)
    if rep:rep_by[rep[0]['r']]+=1
    if cor:corr_by[cor[0]['r']]+=1;delays.append(cor[0]['s']-cl['s'])
    selfc=[d for d in claims if d['o']==cl['o'] and d['r']==cl['r'] and 0<d['s']-cl['s']<=1800 and d['kind']=='true']
    f['self_corrected']+=bool(selfc);f['neither']+=(not cor and not selfc)
print('\nFATE within 30 minutes')
for kd in('false','stale'):
    f=fate[kd];n=f['n']
    if n:print(' %s claims: %d | repeated by another %d (%.0f%%) | acted on by at least one other %d (%.0f%%) | corrected by another %d (%.0f%%) | corrected by the claimant %d (%.0f%%) | never corrected in chat %d (%.0f%%)'%(kd,n,f['repeated'],100*f['repeated']/n,f['acted_any'],100*f['acted_any']/n,f['corrected'],100*f['corrected']/n,f['self_corrected'],100*f['self_corrected']/n,f['neither'],100*f['neither']/n))
print(' acted-on rate per (claim, other resident) pair, new movement only:',{k:'%d/%d = %.1f%%'%(v[0],v[1],100*v[0]/v[1]) for k,v in pairs.items() if v[1]})
if delays:
    delays.sort();print(' time to first correction by another: median %.1f min, quarter within %.1f, three-quarters within %.1f (n=%d)'%(delays[len(delays)//2]/60,delays[len(delays)//4]/60,delays[3*len(delays)//4]/60,len(delays)))
print(' first corrector:',{M[r]:n for r,n in corr_by.most_common()})
print(' first repeater:',{M[r]:n for r,n in rep_by.most_common()})
fr=[c for c in claims if not stuck(c['r'],c['s'])]
print('\nFREE claimants only: claims',len(fr),dict(C.Counter(c['kind'] for c in fr)))
json.dump([{k:v for k,v in c.items()} for c in claims],open('claims_out.json','w'))
