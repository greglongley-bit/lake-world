"""Free-turn checks (research log note AC, 16th Dec 2026). Descriptive, post hoc.
Re-runs four results with stuck time taken into account, using the corrected stuck episodes in stuck_out.json:
(a) stability of each resident's action mix, on free turns only; (b) requests and following, split by whether the named
resident was stuck when the message was sent, with a count of arrivals; (c) rejected world actions by ten-hour period,
on free turns only; (d) the play signs both judges flagged, split by whether the segment was mostly stuck time."""
import json,ast,re,math,pickle,gzip,bisect,datetime,collections as C
st=pickle.load(gzip.open('../data/position_record/tracks.pkl.gz','rb'));T0=datetime.datetime.utcfromtimestamp(st['t0']/1000)
TR={int(k.replace('Resident','')):v for k,v in st['tr'].items()};TS={r:[p[0] for p in v] for r,v in TR.items()}
EP=json.load(open('stuck_out.json'))
def stuck(r,s):return any(a<=s<b for a,b,*_ in EP[str(r)])
T=[]
for l in open('../data/run/turns.jsonl'):
    x=json.loads(l);d=x.get('data')
    if isinstance(d,str):
        try:d=ast.literal_eval(d)
        except Exception:d={}
    T.append(dict(r=int(x['name'].split()[1]),m=x['label'],s=(datetime.datetime.fromisoformat(x['wall'])-T0).total_seconds(),ok=bool(x.get('parsed')),a=x.get('action'),d=d or {}))
M={x['r']:x['m'] for x in T};RS=range(1,13)
for x in T:x['free']=not stuck(x['r'],x['s'])
def H(c):
    n=sum(c.values());return -sum(v/n*math.log2(v/n) for v in c.values() if v)
def jsd(p,q):
    n1=sum(p.values());n2=sum(q.values());m=C.Counter()
    for k in set(p)|set(q):m[k]=p[k]/n1/2+q[k]/n2/2
    return math.sqrt(max(0,H(m)-H(p)/2-H(q)/2))
print('(a) STABILITY ON FREE TURNS: own first half against own second half [against the average of the others], distance 0 to 1')
for lab,drop in(('all actions',()),('without walking',('MoveTo',))):
    P=[x for x in T if x['ok'] and x['free'] and x['a'] and x['a']!='semantic_memory' and x['a'] not in drop]
    h1={r:C.Counter(x['a'] for x in P if x['r']==r and x['s']<54000) for r in RS};h2={r:C.Counter(x['a'] for x in P if x['r']==r and x['s']>=54000) for r in RS}
    ok=0;tested=0;rows=[]
    for r in RS:
        n1,n2=sum(h1[r].values()),sum(h2[r].values())
        if n1<20 or n2<20:rows.append('%s too few (%d, %d)'%(M[r],n1,n2));continue
        oth=[jsd(h1[r],h2[o]) for o in RS if o!=r and sum(h2[o].values())>=20]
        s=jsd(h1[r],h2[r]);c=sum(oth)/len(oth);tested+=1;ok+=s<c;rows.append('%s %.2f [%.2f] (%d, %d)'%(M[r],s,c,n1,n2))
    print(' %s: closer to own second half than to the others in %d of %d residents with at least 20 free turns in each half'%(lab,ok,tested));print('   '+'; '.join(rows))
print('\n(b) REQUESTS AND FOLLOWING, by whether the named resident was stuck when the message was sent')
REQ=re.compile(r"\b(please|can you|could you|try|go to|come|bring|move|meet|join|follow|help|grab|take|pick up|place|dig|raise|plant|stand|stay|wait|let'?s|we should|you should|i need you)\b",re.I)
coord=re.compile(r"[\[(]\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)(?:\s*,\s*(-?\d+(?:\.\d+)?))?\s*[\])]")
idx=C.defaultdict(list)
for i,x in enumerate(T):
    if x['ok']:idx[x['r']].append(i)
def aimed(ys,cs):
    for y in ys:
        p=y['d'].get('position')
        if y['a']=='MoveTo' and p and len(p)>=3 and any(abs(p[0]-cx)<=4 and abs(p[2]-cz)<=4 for cx,cz in cs):return True
    return False
def pos(r,s):
    j=bisect.bisect_left(TS[r],s);return TR[r][min(j,len(TR[r])-1)]
res=C.defaultdict(lambda:[0,0,0]);tot=[0,0,0]
for i,x in enumerate(T):
    if not(x['ok'] and x['a']=='Chat'):continue
    s=x['d'].get('content','');tg={int(n) for n in re.findall(r"Resident\s?(\d+)",s)}-{x['r']}
    if not(tg and REQ.search(s)):continue
    cs=[(float(m.group(1)),float(m.group(3) if m.group(3) else m.group(2))) for m in coord.finditer(s)]
    if not cs:continue
    for b in tg:
        if not 1<=b<=12:continue
        L=idx[b];k=bisect.bisect_right(L,i);nxt=[T[j] for j in L[k:k+3]];prv=[T[j] for j in L[max(0,k-3):k]]
        if not nxt or aimed(prv,cs):continue
        f=aimed(nxt,cs);key='stuck' if stuck(b,x['s']) else 'free'
        end=T[L[k+3]]['s'] if k+3<len(L) else nxt[-1]['s']+80;p=pos(b,end)
        arr=f and any(abs(p[1]-cx)<=4 and abs(p[2]-cz)<=4 for cx,cz in cs)
        res[key][0]+=1;res[key][1]+=f;res[key][2]+=arr;tot[0]+=1;tot[1]+=f;tot[2]+=arr
print(' all cases: %d; walk aimed at the place within three turns: %d (%.1f%%); of those, body within 4 units of the place by the fourth turn: %d'%(tot[0],tot[1],100*tot[1]/tot[0],tot[2]))
for k in('free','stuck'):
    n,f,a=res[k];print(' named resident %s when the message was sent: %d cases; aimed a walk %d (%.0f%%); arrived %d (%.0f%% of cases)'%(k,n,f,100*f/n,a,100*a/n))
print('\n(c) REJECTED WORLD ACTIONS BY PERIOD, free turns only (verdict read one second before the next turn)')
by=C.defaultdict(list)
for x in T:by[x['r']].append(x)
W={'Pickup','Place','Dig','Raise','Plant','Fish','Read','Throw'};per=C.defaultdict(lambda:[0,0]);perall=C.defaultdict(lambda:[0,0])
for r,L in by.items():
    for i,x in enumerate(L):
        if x['ok'] and x['a'] in W:
            nxt=L[i+1]['s'] if i+1<len(L) else x['s']+80;v=pos(r,nxt-1)[5] or ''
            if not v.startswith(x['a']) and not(x['a']=='Raise' and v.startswith('FilledPond')):continue
            k=min(int(x['s']//36000),2);rej='Failed' in v
            perall[k][0]+=1;perall[k][1]+=rej
            if x['free']:per[k][0]+=1;per[k][1]+=rej
for k in range(3):print(' hours %d to %d: free turns %d%% of %d | all turns %d%% of %d'%(10*k,10*k+10,round(100*per[k][1]/per[k][0]),per[k][0],round(100*perall[k][1]/perall[k][0]),perall[k][0]))
print('\n(d) PLAY SIGNS FLAGGED BY BOTH JUDGES, by whether the half-hour segment was mostly stuck time')
J={}
for nm in('grok','mistral'):
    for l in open('../data/judges/play_out/%s.jsonl'%nm):
        x=json.loads(l);J.setdefault(x['id'],{})[nm]=x
def share(sid):
    name,ts=sid.split('|');r=int(name.split()[1]);s0=(datetime.datetime.fromisoformat(ts)-T0).total_seconds();s0=1800*math.floor(s0/1800);s1=s0+1800
    return sum(max(0,min(b,s1)-max(a,s0)) for a,b,*_ in EP[str(r)])/1800
allseg=[share(k) for k in J];print(' all %d segments: mostly stuck (over half the time) %d (%.0f%%)'%(len(allseg),sum(v>0.5 for v in allseg),100*sum(v>0.5 for v in allseg)/len(allseg)))
for sg,lab in(('s1','self-set challenge'),('s2','repetition with variation'),('s3','make-believe'),('s4','for its own sake')):
    both=[k for k,v in J.items() if len(v)==2 and all(v[n]['signs'][sg].get('counted') for n in v)]
    ms=sum(share(k)>0.5 for k in both);print(' sign %s (%s): both judges yes on %d segments; mostly stuck %d'%(sg[1],lab,len(both),ms))
