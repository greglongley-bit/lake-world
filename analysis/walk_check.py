"""Rule-free check on stuck time (research log note Z, 16th Dec 2026). Descriptive, post hoc.
(1) Of readable walk commands aimed more than 3 units away, how many moved the body less than 0.5 units by the next turn.
(2) Share of 10-minute windows in which a resident's position changed by less than 1.5 units on both axes."""
import json,ast,pickle,gzip,bisect,datetime,math,collections as C
st=pickle.load(gzip.open('../data/position_record/tracks.pkl.gz','rb'));T0=datetime.datetime.utcfromtimestamp(st['t0']/1000)
TR={int(k.replace('Resident','')):v for k,v in st['tr'].items()};TS={r:[p[0] for p in v] for r,v in TR.items()}
by=C.defaultdict(list);M={}
for l in open('../data/run/turns.jsonl'):
    x=json.loads(l);d=x.get('data')
    if isinstance(d,str):
        try:d=ast.literal_eval(d)
        except Exception:d={}
    r=int(x['name'].split()[1]);M[r]=x['label'];by[r].append(((datetime.datetime.fromisoformat(x['wall'])-T0).total_seconds(),x,d or {}))
def pos(r,s):
    j=bisect.bisect_left(TS[r],s);return TR[r][min(j,len(TR[r])-1)]
tot=[0,0]
for r in range(1,13):
    L=by[r];n=0;z=0
    for i,(s,x,d) in enumerate(L):
        if not(x.get('parsed') and x['action']=='MoveTo'):continue
        nxt=L[i+1][0] if i+1<len(L) else s+80;p0=pos(r,s);p1=pos(r,nxt-1)
        try:tg=math.hypot(float(d['position'][0])-p0[1],float(d['position'][2])-p0[2])
        except Exception:continue
        if tg>3:n+=1;z+=math.hypot(p1[1]-p0[1],p1[2]-p0[2])<0.5
    tot[0]+=n;tot[1]+=z;W=S=S0=0;t=0
    while t<108000:
        seg=TR[r][bisect.bisect_left(TS[r],t):bisect.bisect_left(TS[r],t+600)]
        if len(seg)>100:
            W+=1;xs=[p[1] for p in seg];zs=[p[2] for p in seg]
            if max(xs)-min(xs)<1.5 and max(zs)-min(zs)<1.5:
                S+=1;S0+=not any(t<=s<t+600 and x.get('parsed') and x['action']=='MoveTo' for s,x,d in L)
        t+=600
    print('%-22s far walk commands %4d, no movement %3.0f%% | still 10-minute windows %3.0f%% (with no walk command %3.0f%%)'%(M[r],n,100*z/max(n,1),100*S/W,100*S0/W))
print('All far walk commands %d, no movement %d (%.0f%%)'%(tot[0],tot[1],100*tot[1]/tot[0]))
