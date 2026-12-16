"""L. Planned comparisons 1-3 (and outcome e of 2). Plan fixed 12th Nov 2026 before running."""
# Corrected 16th Dec 2026 (research log note AB): the world's verdict on an action is now read one second before the
# resident's next turn. It was read 15 s after the request, which for slow models picked up the previous action's verdict.
import json,pickle,bisect,datetime,ast,math,re,random,collections as C
B='../run_long1_FINAL_BACKUP/'
st=pickle.load(open('tracks.pkl','rb'));T0=datetime.datetime.utcfromtimestamp(st['t0']/1000)
TR={int(k.replace('Resident','')):v for k,v in st['tr'].items()};TS={r:[p[0] for p in v] for r,v in TR.items()}
turns=[]
for l in open(B+'turns.jsonl'):
    x=json.loads(l);d=x.get('data')
    if isinstance(d,str):
        try:d=ast.literal_eval(d)
        except Exception:d={}
    turns.append(dict(r=int(x['name'].split()[1]),m=x['label'],s=(datetime.datetime.fromisoformat(x['wall'])-T0).total_seconds(),ok=bool(x.get('parsed')),a=x.get('action'),d=d or {},lat=float(x.get('latency') or 0)))
M={x['r']:x['m'] for x in turns};RS=range(1,13);by=C.defaultdict(list)
for i,x in enumerate(turns):x['i']=i;by[x['r']].append(x)
EP=json.load(open('stuck_out.json'))
def stuck(r,s):return any(a<=s<b for a,b,*_ in EP[str(r)])
for x in turns:x['free']=not stuck(x['r'],x['s'])
# world verdict per action
for r in RS:
    L=by[r]
    for k,x in enumerate(L):
        x['rej']=None
        if x['ok'] and x['a'] in('Pickup','Place','Dig','Raise','Plant','Fish','Read','Throw'):
            nxt=L[k+1]['s'] if k+1<len(L) else x['s']+80
            j=bisect.bisect_left(TS[r],nxt-1);res=TR[r][min(j,len(TR[r])-1)][5] or ''
            pre={'Pickup':('Pickup',),'Place':('Place',),'Dig':('Dig','FilledPond'),'Raise':('Raise',),'Plant':('Plant',),'Fish':('Fish',),'Read':('Read',),'Throw':('Throw',)}[x['a']]
            if res.startswith(pre) or res=='InvalidAction':x['rej']=('Failed' in res or res=='InvalidAction')
st2=json.load(open(B+'state.json'))
diary={r:[(datetime.datetime.fromisoformat(e['timestamp'].replace('Z',''))-T0).total_seconds() for e in st2['mem']['Resident %d'%r]['epi'] if e.get('timestamp')] for r in RS}
# following (same rule as leader.py)
REQ=re.compile(r"\b(please|can you|could you|try|go to|come|bring|move|meet|join|follow|help|grab|take|pick up|place|dig|raise|plant|stand|stay|wait|let'?s|we should|you should|i need you)\b",re.I)
coord=re.compile(r"[\[(]\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)(?:\s*,\s*(-?\d+(?:\.\d+)?))?\s*[\])]")
idx={r:[x['i'] for x in by[r] if x['ok']] for r in RS}
def hit(ys,cs):
    for y in ys:
        p=y['d'].get('position') if isinstance(y['d'],dict) else None
        try:
            if y['a']=='MoveTo' and p and len(p)>=3 and any(abs(float(p[0])-cx)<=4 and abs(float(p[2])-cz)<=4 for cx,cz in cs):return True
        except (TypeError,ValueError):pass
    return False
fol={v:{r:[0,0] for r in RS} for v in('all','free')}
for x in turns:
    if not(x['ok'] and x['a']=='Chat'):continue
    s=x['d'].get('content','');tg={int(n) for n in re.findall(r"Resident\s?(\d+)",s)}-{x['r']}
    cs=[(float(m.group(1)),float(m.group(3) if m.group(3) else m.group(2))) for m in coord.finditer(s)]
    if not(tg and cs and REQ.search(s)):continue
    for b in tg:
        if not 1<=b<=12:continue
        L=idx[b];k=bisect.bisect_right(L,x['i']);be=[turns[j] for j in L[max(0,k-3):k]];af=[turns[j] for j in L[k:k+3]]
        if len(be)<3 or len(af)<3 or hit(be,cs):continue
        h=hit(af,cs)
        fol['all'][b][0]+=h;fol['all'][b][1]+=1
        if not stuck(b,x['s']):fol['free'][b][0]+=h;fol['free'][b][1]+=1
def outcomes(r,free):
    W=[x for x in by[r] if x['ok'] and x['a'] and x['a']!='semantic_memory' and (x['free'] or not free)]
    n=len(W);rj=[x['rej'] for x in W if x['rej'] is not None]
    dn=sum(1 for s in diary[r] if (not free or not stuck(r,s)))
    f=fol['free' if free else 'all'][r]
    return dict(n=n,chat=sum(x['a']=='Chat' for x in W)/n if n else float('nan'),build=sum(x['a'] in('Raise','Dig','Place','Plant') for x in W)/n if n else float('nan'),
                rej=(sum(rj)/len(rj) if rj else float('nan')),nrej=len(rj),diary=dn/n if n else float('nan'),fol=(f[0]/f[1] if f[1] else float('nan')),nfol=f[1])
O={v:{r:outcomes(r,v=='free') for r in RS} for v in('all','free')}
print('Free (not stuck) working turns per resident:',{r:'%d of %d'%(O['free'][r]['n'],O['all'][r]['n']) for r in RS})
PAIRS=[(1,7),(2,8),(3,9),(4,10),(5,11),(6,12)]
names={'chat':'(a) share of turns chatting','build':'(b) share on raise/dig/place/plant','rej':'(c) world actions rejected','diary':'(d) diary entries per working turn','fol':'(e) went where asked when named [rule unchecked]'}
print('\n=== COMPARISON 2: small vs large model. small -> large; ALL turns | FREE turns')
for k,nm in names.items():
    print('\n'+nm)
    dirs={'all':[],'free':[]}
    for a,b in PAIRS:
        cell=[]
        for v in('all','free'):
            x,y=O[v][a][k],O[v][b][k]
            base=('  (n %d,%d)'%(O[v][a]['nrej'],O[v][b]['nrej']) if k=='rej' else ('  (n %d,%d)'%(O[v][a]['nfol'],O[v][b]['nfol']) if k=='fol' else ''))
            fm=(lambda z:'%.2f'%z) if k=='diary' else (lambda z:'%3.0f%%'%(100*z) if z==z else '  - ')
            cell.append('%s -> %s%s'%(fm(x),fm(y),base))
            if x==x and y==y and x!=y:dirs[v].append(y>x)
        print('  %-20s vs %-18s %s  |  %s'%(M[a],M[b],cell[0],cell[1]))
    print('  larger model higher in: %d of %d pairs (all turns); %d of %d (free turns)'%(sum(dirs['all']),len(dirs['all']),sum(dirs['free']),len(dirs['free'])))
print('\n=== COMPARISON 3: rejected actions, hours 0-10 vs 20-30 (descriptive). ALL | FREE')
for r in RS:
    c=[]
    for free in(False,True):
        v=[]
        for lo,hi in((0,36000),(72000,108000)):
            rj=[x['rej'] for x in by[r] if x['rej'] is not None and lo<=x['s']<hi and (x['free'] or not free)];v.append('%3.0f%% (%d)'%(100*sum(rj)/len(rj),len(rj)) if rj else '  -  (0)')
        c.append(' -> '.join(v))
    print('  %2d %-22s %s  |  %s'%(r,M[r],c[0],c[1]))
# comparison 1 on free turns
def H2(c):
    n=sum(c.values());return -sum(v/n*math.log2(v/n) for v in c.values() if v)
def dol(pairs):
    rc=C.Counter(r for r,a in pairs);ac=C.Counter(a for r,a in pairs);j=C.Counter(pairs);n=len(pairs)
    return sum(v/n*math.log2((v/n)/((rc[r]/n)*(ac[a]/n))) for (r,a),v in j.items())/H2(ac)
def jsd(p,q):
    sp,sq=sum(p.values()),sum(q.values());d=0
    for k in set(p)|set(q):
        a,b=p.get(k,0)/sp,q.get(k,0)/sq;m=(a+b)/2
        if a:d+=.5*a*math.log2(a/m)
        if b:d+=.5*b*math.log2(b/m)
    return math.sqrt(max(d,0))
print('\n=== COMPARISON 1: division of labour on FREE turns only')
for lab,drop in(('all actions',()),('without walking',('MoveTo',))):
    P=[(x['r'],x['a']) for x in turns if x['ok'] and x['a'] and x['a']!='semantic_memory' and x['free'] and x['a'] not in drop]
    obs=dol(P);rng=random.Random(1);rs=[r for r,a in P];as_=[a for r,a in P];mx=0
    for _ in range(2000):
        rng.shuffle(rs);mx=max(mx,dol(list(zip(rs,as_))))
    cnt={r:C.Counter(a for q,a in P if q==r) for r in RS};sp={}
    for r in RS:
        oth=C.Counter()
        for q in RS:
            if q!=r:oth.update(cnt[q])
        sp[r]=jsd(cnt[r],oth) if sum(cnt[r].values()) else float('nan')
    print(' %s: n=%d, index %.3f (highest of 2,000 shuffles %.4f). Specialisation:'%(lab,len(P),obs,mx),{r:round(v,2) for r,v in sp.items()})
    if not drop:
        for r in RS:
            n=sum(cnt[r].values());print('   %2d %-22s n=%4d'%(r,M[r],n),' '.join('%s %2.0f%%'%(a[:5],100*c/n) for a,c in cnt[r].most_common(5)))
