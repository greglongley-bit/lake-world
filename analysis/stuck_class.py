"""K3. Classify every stuck episode: was the resident standing in a ground tile that had been raised (and by whom)?"""
# Corrected 16th Dec 2026 (research log note AB): the world's verdict on an action is now read one second before the
# resident's next turn. It was read 15 s after the request, which for slow models picked up the previous action's verdict.
import json,pickle,bisect,datetime,ast,math,re,collections as C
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
M={x['r']:x['m'] for x in turns};by=C.defaultdict(list)
for x in turns:by[x['r']].append(x)
tile=lambda v:int(2*math.floor(v/2)+1)
# ground-height history per tile from the world's own results
hist=C.defaultdict(list)   # tile -> [(time,height,who)]
for r in by:
    L=by[r]
    for i,x in enumerate(L):
        if x['ok'] and x['a'] in('Raise','Dig'):
            p=x['d'].get('position')
            try:tx,tz=tile(float(p[0])),tile(float(p[2]))
            except Exception:continue
            nxt=L[i+1]['s'] if i+1<len(L) else x['s']+80
            j=bisect.bisect_left(TS[r],nxt-1);res=TR[r][min(j,len(TR[r])-1)][5] or ''
            m=re.search(r'now (\d+) high',res)
            if m and res.startswith(x['a']):hist[(tx,tz)].append((x['s'],int(m.group(1)),r))
            elif 'pond' in res.lower() or res.startswith('FilledPond'):hist[(tx,tz)].append((x['s'],0,r))
for k in hist:hist[k].sort()
def height(t,s):
    h=0;who=None
    for a,b,c in hist.get(t,[]):
        if a<=s:
            if b>h:who=c
            h=b
        else:break
    return h,who
EP=json.load(open('stuck_out.json'));tot=C.Counter();rows=[]
for r in range(1,13):
    for s0,s1,ax,az,y,nw in EP[str(r)]:
        t=(tile(ax),tile(az))
        hs=[height(t,s) for s in (s0-1,s0+300,(s0+s1)/2)]
        hmax=max(h for h,_ in hs);who=[w for h,w in hs if h==hmax and w][:1]
        # did anyone raise this tile within 5 min before onset or during the episode?
        ev=[(a,b,c) for a,b,c in hist.get(t,[]) if s0-300<=a<=s1]
        if hmax>0 or any(b>0 for a,b,c in ev):
            raisers=C.Counter(c for a,b,c in hist.get(t,[]) if a<=s1)
            cls='own tile raised by itself' if set(raisers)=={r} else ('own tile raised by others' if r not in raisers else 'own tile raised by itself and others')
        else:cls='tile never raised (flat ground)'
        tot[(r,cls)]+=s1-s0;rows.append((r,s0,s1,cls,hmax,y))
print('Stuck hours by resident and class')
for r in range(1,13):
    d={c:v for (q,c),v in tot.items() if q==r}
    if d:print(' %2d %-22s'%(r,M[r]),' | '.join('%s: %.1f h'%(c,v/3600) for c,v in sorted(d.items(),key=lambda z:-z[1])))
al=C.Counter()
for (q,c),v in tot.items():al[c]+=v
print('ALL:',{c:round(v/3600,1) for c,v in al.items()},'total',round(sum(al.values())/3600,1))
# for flat-ground episodes: were the walk targets reachable-looking? height asked for and distance
print('\nFlat-ground episodes of 30 min or more: walk targets during episode')
for r,s0,s1,cls,hmax,y in rows:
    if cls.startswith('tile never') and s1-s0>=1800:
        w=[x for x in by[r] if s0<=x['s']<s1 and x['ok'] and x['a']=='MoveTo' and isinstance(x['d'].get('position'),list) and len(x['d']['position'])>=3]
        ys=C.Counter(round(float(x['d']['position'][1]),1) for x in w if not isinstance(x['d']['position'][1],str))
        print(' R%d %s %.1fh body height %.1f | walks %d | target heights asked: %s'%(r,(T0+datetime.timedelta(seconds=s0)).strftime('%a %H:%M'),(s1-s0)/3600,y,len(w),dict(ys.most_common(4))))
json.dump(rows,open('stuck_class_out.json','w'))
# K4. flat-ground episodes: raised neighbours at onset, and whether start/end coincide with a restart of the world
import itertools
rl=open(B+'run.log',encoding='utf-8',errors='ignore').read()
rest=[]
for m in re.finditer(r'\[(\w{3}) (\d\d):(\d\d):(\d\d)\] READY',rl):
    day={'Mon':9,'Tue':10,'Wed':11}[m.group(1)];rest.append((datetime.datetime(2026,11,day,int(m.group(2)),int(m.group(3)),int(m.group(4)))-T0).total_seconds())
print('\nworld (re)starts during run:',[(T0+datetime.timedelta(seconds=s)).strftime('%a %H:%M') for s in rest])
nb=C.Counter();endr=0;startr=0;start0=0;n=0;hrs=0;hrs_boxed=0
for r,s0,s1,cls,hmax,y in rows:
    if not cls.startswith('tile never'):continue
    n+=1;hrs+=s1-s0
    P=TR[r][bisect.bisect_left(TS[r],s0)];t=(tile(P[1]),tile(P[2]))
    k=sum(1 for dx,dz in itertools.product((-2,0,2),repeat=2) if (dx or dz) and height((t[0]+dx,t[1]+dz),s0+300)[0]>0)
    nb[k]+=1
    if k>=6:hrs_boxed+=s1-s0
    endr+=any(abs(s1-q)<=180 for q in rest[1:]);startr+=any(0<=s0-q<=300 for q in rest[1:]);start0+=(0<=s0-rest[0]<=300)
print('flat-ground episodes:',n,'hours %.1f'%(hrs/3600),'| raised neighbouring tiles (of 8) at onset:',dict(sorted(nb.items())),'| hours with 6+ neighbours raised: %.1f'%(hrs_boxed/3600))
print('episodes ending within 3 min of a world restart:',endr,'| starting within 5 min after a restart:',startr,'| starting within 5 min of the start of the run (not a restart):',start0)
