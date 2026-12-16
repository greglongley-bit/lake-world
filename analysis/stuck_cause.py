"""K2. Why were residents stuck? Looks at the position record around the long episodes."""
import json,struct,zlib,pickle,datetime,ast,math,collections as C,sys
B='../run_long1_FINAL_BACKUP/'
st=pickle.load(open('tracks.pkl','rb'));T0ms=st['t0'];T0=datetime.datetime.utcfromtimestamp(T0ms/1000)
defs=json.load(open(B+'world_defs.json'))
turns=[]
for l in open(B+'turns.jsonl'):
    x=json.loads(l);d=x.get('data')
    if isinstance(d,str):
        try:d=ast.literal_eval(d)
        except Exception:d={}
    turns.append(dict(r=int(x['name'].split()[1]),s=(datetime.datetime.fromisoformat(x['wall'])-T0).total_seconds(),ok=bool(x.get('parsed')),a=x.get('action'),d=d or {}))
clock=lambda s:(T0+datetime.timedelta(seconds=s)).strftime('%a %H:%M:%S')
CASES=[(11,'Mon 20:55'),(5,'Mon 19:09'),(5,'Tue 13:41'),(12,'Tue 17:28'),(8,'Tue 00:23'),(2,'Tue 06:16')]
EP=json.load(open('stuck_out.json'))
want=[]
for r,lab in CASES:
    for e in EP[str(r)]:
        if clock(e[0])[:9]==lab:want.append((r,e))
# sample frames: 3 min before onset .. 20 min after, and mid-episode
need=[]
for r,e in want:need.append((r,e,e[0]-180,e[0]+900));
snaps=C.defaultdict(list);states=C.defaultdict(C.Counter)
with open(B+'world_history.bin','rb') as f:
    i=0
    while True:
        h=f.read(4)
        if len(h)<4:break
        n=struct.unpack('>I',h)[0];b=f.read(n);i+=1
        s=TS=None
        # cheap time lookup from tracks of resident 1
        s=st['tr']['Resident1'][min(i-1,len(st['tr']['Resident1'])-1)][0]
        if s>108000:break
        hit=[(r,e) for r,e,a,z in need if a<=s<=z];mid=[(r,e) for r,e in want if e[0]<=s<=e[1] and i%600==0]
        if not hit and not mid:continue
        fr=json.loads(zlib.decompress(b))
        for r,e in set(map(lambda v:(v[0],tuple(v[1])),hit+mid)):
            p=[q for q in fr['pl'] if q['name']=='Resident%d'%r]
            if not p:continue
            p=p[0];states[(r,e[0])][p.get('humanoid_state')]+=1
            if (r,e) in [(a,tuple(b)) for a,b in hit] and (len(snaps[(r,e[0])])==0 or s-snaps[(r,e[0])][-1][0]>=60):
                near=[]
                for ent in fr['e']:
                    q=ent[1]
                    if q and abs(q[0]-e[2])<=3 and abs(q[2]-e[3])<=3:
                        d=defs.get(str(ent[0]),{});near.append((d.get('name') or (d.get('render') or {}).get('role') or ent[0],[round(v,1) for v in q],[round(v,1) for v in d.get('size',[])]))
                snaps[(r,e[0])].append((s,[round(v,2) for v in p['position']],p.get('humanoid_state'),p.get('attributes'),near[:14]))
for r,e in want:
    print('\n######## R%d stuck from %s for %.1f h at (%.1f, %.1f)'%(r,clock(e[0]),(e[1]-e[0])/3600,e[2],e[3]))
    print(' body state during episode (sampled):',dict(states[(r,e[0])]))
    print(' actions by anyone within 5 units in the 15 min before and 10 min after onset:')
    for x in turns:
        if e[0]-900<=x['s']<=e[0]+600 and x['ok']:
            p=x['d'].get('position') if isinstance(x['d'],dict) else None
            try:near=p and math.hypot(float(p[0])-e[2],float(p[2])-e[3])<=5
            except Exception:near=False
            if (x['r']==r and x['a']!='Chat') or (near and x['a'] in('Raise','Dig','Place','Plant')):
                print('   ',clock(x['s'])[4:],'R%d'%x['r'],x['a'],p if p else '')
    for s,pos,hs,at,near in snaps[(r,e[0])][::3][:6]:
        print('  @',clock(s)[4:],'pos',pos,hs,at)
    if snaps[(r,e[0])]:
        print('  things within 3 units at onset+:',snaps[(r,e[0])][min(4,len(snaps[(r,e[0])])-1)][4])
