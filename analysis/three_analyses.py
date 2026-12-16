"""Analyses H (learning curves, descriptive), I (territory) and J (division of labour).
Methods fixed in the analysis plan on 12th Nov 2026 before running. Needs tracks.pkl (from extract_tracks.py)."""
# Corrected 16th Dec 2026 (research log note AB): the world's verdict on an action is now read one second before the
# resident's next turn. It was read 15 s after the request, which for slow models picked up the previous action's verdict.
import json,pickle,bisect,math,random,datetime,ast,collections as C,sys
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
M={x['r']:x['m'] for x in turns};RS=range(1,13)
by=C.defaultdict(list)
for x in turns:by[x['r']].append(x)
def xz(d):
    p=d.get('position') if isinstance(d,dict) else None
    try:return (float(p[0]),float(p[2])) if p and len(p)>=3 else None
    except Exception:return None
third=lambda s:min(2,int(s//36000))
out={}
if 'H' in sys.argv or len(sys.argv)==1:
    print('=== H. LEARNING CURVES (descriptive only). Columns are hours 0-10 | 10-20 | 20-30')
    st2=json.load(open(B+'state.json'))
    H={}
    for r in RS:
        L=by[r];walk=[[0,0] for _ in range(3)];rep=[[0,0] for _ in range(3)];fail=[[0,0] for _ in range(3)];prev=None
        for i,x in enumerate(L):
            if not x['ok']:continue
            k=third(x['s']);nxt=L[i+1]['s'] if i+1<len(L) else x['s']+80
            if x['a']=='MoveTo' and xz(x['d']):
                tx,tz=xz(x['d']);a=bisect.bisect_left(TS[r],x['s']);b=bisect.bisect_left(TS[r],nxt)
                ok=any((p[1]-tx)**2+(p[2]-tz)**2<=4 for p in TR[r][a:b+1]);walk[k][0]+=ok;walk[k][1]+=1
            if x['a'] in('MoveTo','Pickup','Place','Dig','Raise','Plant'):
                key=(x['a'],json.dumps(x['d'],sort_keys=True));rep[k][0]+=(key==prev);rep[k][1]+=1;prev=key
            else:prev=None
            if x['a'] in('Pickup','Place','Dig','Raise','Plant','Fish','Read','Throw'):
                j=bisect.bisect_left(TS[r],nxt-1);res=TR[r][min(j,len(TR[r])-1)][5] or ''
                pre={'Pickup':('Pickup',),'Place':('Place',),'Dig':('Dig','FilledPond'),'Raise':('Raise',),'Plant':('Plant',),'Fish':('Fish',),'Read':('Read',),'Throw':('Throw',)}[x['a']]
                if res.startswith(pre) or res=='InvalidAction':
                    fail[k][0]+=('Failed' in res or res=='InvalidAction');fail[k][1]+=1
        epi=[0,0,0]
        for e in st2['mem']['Resident %d'%r]['epi']:
            try:epi[third((datetime.datetime.fromisoformat(e['timestamp'].replace('Z',''))-T0).total_seconds())]+=1
            except Exception:pass
        H[r]=dict(walk=walk,rep=rep,fail=fail,diary=epi,notes=len(st2['mem']['Resident %d'%r]['sem']))
    f=lambda v:' | '.join(('%3.0f%% (%d)'%(100*a/b,b) if b else '   -    ') for a,b in v)
    for nm,k in (('A. Walks that reached the target (n walks)','walk'),('B. Coordinate actions that exactly repeat the previous one (n)','rep'),('C. World actions the world rejected, from its own result record (n actions)','fail')):
        print('\n'+nm)
        for r in RS:print(' %2d %-22s %s'%(r,M[r],f(H[r][k])))
        tot=[[sum(H[r][k][i][0] for r in RS),sum(H[r][k][i][1] for r in RS)] for i in range(3)];print('    %-22s %s'%('ALL',f(tot)))
    print('\nDiary entries per third, and length of final notes (characters)')
    for r in RS:print(' %2d %-22s %s | notes %d'%(r,M[r],' | '.join('%4d'%v for v in H[r]['diary']),H[r]['notes']))
    out['H']=H
def home_stats(R,AW):
    lo,hi=36000,108000;res={}
    pts={r:[(p[1],p[2]) for p in TR[r][bisect.bisect_left(TS[r],lo):bisect.bisect_left(TS[r],hi)]] for r in RS}
    home={}
    for r in RS:
        c=C.Counter((math.floor(x/R),math.floor(z/R)) for x,z in pts[r]);(cx,cz),_=c.most_common(1)[0];home[r]=((cx+.5)*R,(cz+.5)*R)
    def meas(r,h):
        P=pts[r];inn=0;away=False;ret=0
        for x,z in P:
            d2=(x-h[0])**2+(z-h[1])**2
            if d2<=R*R:
                inn+=1
                if away:ret+=1;away=False
            elif d2>AW*AW:away=True
        acts=[xz(x['d']) for x in by[r] if x['ok'] and x['a'] in('Place','Raise','Dig','Plant') and lo<=x['s']<hi];acts=[a for a in acts if a]
        nb=sum((a[0]-h[0])**2+(a[1]-h[1])**2<=R*R for a in acts)
        return inn/len(P),ret,(nb,len(acts))
    for r in RS:
        own=meas(r,home[r]);oth=[meas(r,home[q]) for q in RS if q!=r]
        res[r]=dict(home=home[r],time=own[0],ret=own[1],build=own[2],b_time=sum(o[0] for o in oth)/11,b_ret=sum(o[1] for o in oth)/11,b_build=(sum(o[2][0] for o in oth)/11,own[2][1]))
    return res
if 'I' in sys.argv or len(sys.argv)==1:
    print('\n=== I. TERRITORY (hours 10-30). own value [average against the other 11 residents\' home points]')
    for R,AW in ((8,16),(6,12),(12,24)):
        res=home_stats(R,AW);print('\nSquare/radius %d units, away beyond %d'%(R,AW))
        print(' res model                  home point    time at home      returns        build actions at home')
        for r in RS:
            v=res[r];bb=v['build']
            print(' %2d %-22s (%5.0f,%5.0f)  %3.0f%% [%2.0f%%]   %4d [%5.1f]   %s [%s]'%(r,M[r],v['home'][0],v['home'][1],100*v['time'],100*v['b_time'],v['ret'],v['b_ret'],('%d/%d = %.0f%%'%(bb[0],bb[1],100*bb[0]/bb[1]) if bb[1] else 'none'),('%.0f%%'%(100*v['b_build'][0]/bb[1]) if bb[1] else '-')))
        if R==8:out['I']=res
        dist={r:sum(math.hypot(b[1]-a[1],b[2]-a[2]) for a,b in zip(TR[r][bisect.bisect_left(TS[r],36000):bisect.bisect_left(TS[r],108000)-1],TR[r][bisect.bisect_left(TS[r],36000)+1:bisect.bisect_left(TS[r],108000)])) for r in RS} if R==8 else None
        if dist:print(' distance walked, hours 10-30 (units):',{r:round(d) for r,d in dist.items()})
def H2(c):
    n=sum(c.values());return -sum(v/n*math.log2(v/n) for v in c.values() if v) if n else 0
def jsd(p,q):
    ks=set(p)|set(q);sp,sq=sum(p.values()),sum(q.values())
    if not sp or not sq:return float('nan')
    d=0
    for k in ks:
        a,b=p.get(k,0)/sp,q.get(k,0)/sq;m=(a+b)/2
        if a:d+=.5*a*math.log2(a/m)
        if b:d+=.5*b*math.log2(b/m)
    return math.sqrt(max(d,0))
def dol(pairs):
    rc=C.Counter(r for r,a in pairs);ac=C.Counter(a for r,a in pairs);j=C.Counter(pairs);n=len(pairs)
    mi=sum(v/n*math.log2((v/n)/((rc[r]/n)*(ac[a]/n))) for (r,a),v in j.items());return mi/H2(ac)
if 'J' in sys.argv or len(sys.argv)==1:
    for label,drop in (('ALL ACTIONS',()),('WITHOUT WALKING',('MoveTo',))):
        P=[(x['r'],x['a'],x['s']) for x in turns if x['ok'] and x['a'] and x['a']!='semantic_memory' and x['a'] not in drop]
        print('\n=== J. DIVISION OF LABOUR,',label,'(n=%d working turns)'%len(P))
        cnt={r:C.Counter(a for q,a,s in P if q==r) for r in RS};acts=[a for a,_ in C.Counter(a for _,a,_ in P).most_common()]
        print(' res model                  n    '+' '.join('%6s'%a[:6] for a in acts)+'   special.  self(1st vs 2nd half) [vs others]')
        for r in RS:
            n=sum(cnt[r].values());oth=C.Counter()
            for q in RS:
                if q!=r:oth.update(cnt[q])
            h1=C.Counter(a for q,a,s in P if q==r and s<54000);h2=C.Counter(a for q,a,s in P if q==r and s>=54000)
            cross=[jsd(h1,C.Counter(a for q,a,s in P if q==o and s>=54000)) for o in RS if o!=r]
            print(' %2d %-22s %4d '%(r,M[r],n)+' '.join('%5.0f%%'%(100*cnt[r][a]/n) for a in acts)+'   %.2f      %.2f [%.2f]'%(jsd(cnt[r],oth),jsd(h1,h2),sum(cross)/len(cross)))
        pairs=[(r,a) for r,a,s in P];obs=dol(pairs);rng=random.Random(1);rs=[r for r,a in pairs];as_=[a for r,a in pairs];sh=[]
        for _ in range(5000):
            rng.shuffle(rs);sh.append(dol(list(zip(rs,as_))))
        sh.sort();print(' Group division-of-labour index: %.3f. By chance (5,000 shuffles): mean %.4f, highest %.4f. Shuffles reaching the observed value: %d of 5000'%(obs,sum(sh)/len(sh),sh[-1],sum(v>=obs for v in sh)))
        out['J_'+label]=dict(dol=obs,chance_mean=sum(sh)/len(sh),chance_max=sh[-1])
json.dump(out,open('three_analyses_out_%s.json'%('_'.join(sys.argv[1:]) or 'all'),'w'),default=str)
