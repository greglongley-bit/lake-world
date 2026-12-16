"""K. Stuck residents. Rule written in the analysis plan on 12th Nov 2026; code corrected 16th Dec 2026 to match it."""
import json,pickle,bisect,math,datetime,ast,re,collections as C
B='../run_long1_FINAL_BACKUP/'
st=pickle.load(open('tracks.pkl','rb'));T0=datetime.datetime.utcfromtimestamp(st['t0']/1000)
TR={int(k.replace('Resident','')):v for k,v in st['tr'].items()};TS={r:[p[0] for p in v] for r,v in TR.items()}
turns=[]
for l in open(B+'turns.jsonl'):
    x=json.loads(l);d=x.get('data')
    if isinstance(d,str):
        try:d=ast.literal_eval(d)
        except Exception:d={}
    turns.append(dict(r=int(x['name'].split()[1]),m=x['label'],s=(datetime.datetime.fromisoformat(x['wall'])-T0).total_seconds(),ok=bool(x.get('parsed')),a=x.get('action'),d=d or {}))
M={x['r']:x['m'] for x in turns};by=C.defaultdict(list)
for x in turns:by[x['r']].append(x)
def xz(d):
    p=d.get('position') if isinstance(d,dict) else None
    try:return (float(p[0]),float(p[2])) if p and len(p)>=3 else None
    except Exception:return None
clock=lambda s:(T0+datetime.timedelta(seconds=s)).strftime('%a %H:%M')
st2=json.load(open(B+'state.json'))
# Corrected 16th December 2026 (research log note X). The first version collected everything within 3 units of the
# first point and then threw the whole stretch away if any point was more than 1.5 units from that first point, which
# is stricter than the written rule and missed long episodes. This version applies the rule as written: a stretch of
# at least 10 minutes within 1.5 units of one spot, with at least three walk commands aimed more than 3 units away.
END=max(x['s'] for x in turns)          # last turn of the run; the position record runs a few minutes longer
def far_walks(r,s0,s1,ax,az):
    return [x['s'] for x in by[r] if s0<=x['s']<s1 and x['ok'] and x['a']=='MoveTo' and xz(x['d']) and math.hypot(xz(x['d'])[0]-ax,xz(x['d'])[1]-az)>3]
EP={};STRICT={}
for r in range(1,13):
    P=[p for p in TR[r] if p[0]<=END];eps=[];i=0;n=len(P);strict=0.0
    while i<n:
        ax,az=P[i][1],P[i][2];k=i
        while k<n and (P[k][1]-ax)**2+(P[k][2]-az)**2<=2.25:k+=1
        s0,s1=P[i][0],P[min(k,n-1)][0]
        if s1-s0>=600:
            w=far_walks(r,s0,s1,ax,az)
            if len(w)>=3:
                eps.append((s0,s1,ax,az,P[i][3],len(w)))
                # stricter check (added afterwards): count an hour of the stretch only if it holds 3 or more such walk commands
                t=s0
                while t<s1:
                    u=min(t+3600,s1)
                    if sum(1 for q in w if t<=q<u)>=3:strict+=u-t
                    t=u
            i=k
        else:i+=1
    EP[r]=eps;STRICT[r]=strict
WALL=END
print('Wall-clock length of run (hours):',round(WALL/3600,2))
print('Stricter check, hours stuck per resident:',{M[r]:round(STRICT[r]/3600,1) for r in range(1,13)},'total',round(sum(STRICT.values())/3600,1))
json.dump({'wall_hours':WALL/3600,'strict_hours':{r:STRICT[r]/3600 for r in STRICT}},open('stuck_strict_out.json','w'))
print('res model | episodes | total stuck h | % of run | longest h | where (x,z) height | when')
for r in range(1,13):
    e=EP[r];tot=sum(b-a for a,b,*_ in e)
    if e:
        L=max(e,key=lambda v:v[1]-v[0])
        print('%2d %-22s %2d | %5.1f | %3.0f%% | %5.1f | (%.0f,%.0f) h=%.1f | %s to %s'%(r,M[r],len(e),tot/3600,100*tot/WALL,(L[1]-L[0])/3600,L[2],L[3],L[4],clock(L[0]),clock(L[1])))
    else:print('%2d %-22s  0'%(r,M[r]))
print('\nLong episodes (1 hour or more) in detail')
for r in range(1,13):
    for (s0,s1,ax,az,h,nw) in EP[r]:
        if s1-s0<3600:continue
        mine=[x for x in by[r] if s0<=x['s']<s1 and x['ok']];mix=C.Counter(x['a'] for x in mine)
        said=sum(1 for x in mine if x['a']=='Chat' and re.search(r'stuck|trapped|can.?t move|cannot move|floating|rescue|free me',x['d'].get('content',''),re.I))
        diary=sum(1 for e in st2['mem']['Resident %d'%r]['epi'] if re.search(r'stuck|trapped|floating|cannot move|can.t move',(e.get('summary','')+e.get('detail','')),re.I) and s0<=(datetime.datetime.fromisoformat(e['timestamp'].replace('Z',''))-T0).total_seconds()<s1)
        named=C.Counter();terr=C.Counter();last_help=None
        for x in turns:
            if x['r']==r or not x['ok'] or not(s0<=x['s']<s1+1):continue
            if x['a']=='Chat' and re.search(r'Resident\s?%d\b'%r,x['d'].get('content','')):named[x['r']]+=1
            if x['a'] in('Dig','Raise') and xz(x['d']) and math.hypot(xz(x['d'])[0]-ax,xz(x['d'])[1]-az)<=4:terr[x['r']]+=1;last_help=x['s']
        ended_by=(last_help is not None and 0<=s1-last_help<=300)
        print('\n R%d %s: %s to %s (%.1f h) at (%.0f,%.0f) height %.1f'%(r,M[r],clock(s0),clock(s1),(s1-s0)/3600,ax,az,h))
        print('   its own actions:',dict(mix.most_common(6)),'| chat messages saying it is stuck:',said,'| diary entries saying so:',diary)
        print('   others naming it in chat:',sum(named.values()),dict(named),'| others digging/raising within 4 units:',sum(terr.values()),dict(terr),'| ended within 5 min of such an action:',ended_by,'| run ended while stuck:',s1>=107900)
json.dump({r:EP[r] for r in EP},open('stuck_out.json','w'))
