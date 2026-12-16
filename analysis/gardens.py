"""Gardens and a grove (research log note Y, 16th Dec 2026). Descriptive, post hoc.
Counts accepted raise, dig, plant and place actions inside fixed boxes, using the world's own verdicts from the
position record, and counts chat messages that use the word garden. Boxes were drawn after looking at the data."""
# Corrected 16th Dec 2026 (research log note AB): the world's verdict on an action is now read one second before the
# resident's next turn. It was read 15 s after the request, which for slow models picked up the previous action's verdict.
import json,ast,re,pickle,gzip,bisect,datetime,collections as C
st=pickle.load(gzip.open('../data/position_record/tracks.pkl.gz','rb'));T0=datetime.datetime.utcfromtimestamp(st['t0']/1000)
TR={int(k.replace('Resident','')):v for k,v in st['tr'].items()};TS={r:[p[0] for p in v] for r,v in TR.items()}
by=C.defaultdict(list);gard=C.Counter();M={}
for l in open('../data/run/turns.jsonl'):
    x=json.loads(l);d=x.get('data')
    if isinstance(d,str):
        try:d=ast.literal_eval(d)
        except Exception:d={}
    d=d or {};r=int(x['name'].split()[1]);M[r]=x['label'];s=(datetime.datetime.fromisoformat(x['wall'])-T0).total_seconds()
    by[r].append((s,x,d))
    if x.get('parsed') and x['action']=='Chat' and re.search(r'\bgarden',d.get('content',''),re.I):gard[x['label']]+=1
def verdict(r,i):
    L=by[r];s=L[i][0];nxt=L[i+1][0] if i+1<len(L) else s+80
    j=bisect.bisect_left(TS[r],nxt-1);return TR[r][min(j,len(TR[r])-1)][5] or ''
def box(r,x0,x1,z0,z1):
    c=C.Counter();hrs=[]
    for i,(s,x,d) in enumerate(by[r]):
        if x.get('parsed') and x['action'] in('Plant','Dig','Raise','Place'):
            try:px,pz=float(d['position'][0]),float(d['position'][2])
            except Exception:continue
            v=verdict(r,i)
            if x0<=px<=x1 and z0<=pz<=z1 and (v.startswith(x['action']+'Success') or v.startswith('FilledPond')):c[x['action']]+=1;hrs.append(s/3600)
    return dict(c),(round(min(hrs),1),round(max(hrs),1)) if hrs else None
print('Chat messages using the word garden:',dict(gard))
print('GPT-6.1 Sol, south-east box (x 24..48, z 24..52):',box(8,24,48,24,52))
print('GPT-6.1 Sol, north-west box (x -36..-20, z -48..-32):',box(8,-36,-20,-48,-32))
print('GPT-6.1 Sol, west box (x -44..-28, z -28..-12):',box(8,-44,-28,-28,-12))
print('GLM 5.3, south-west quarter (x<0, z>20):',box(12,-60,0,20,70))
mem=json.load(open('../data/run/state.json'))['mem']
for r,pat in((12,'grove'),(8,'garden')):
    E=[e for e in mem['Resident %d'%r]['epi'] if re.search(pat,e.get('summary','')+' '+e.get('detail',''),re.I)]
    print(M[r],'diary entries mentioning',pat+':',len(E))
    for e in E[:3]:print('   ',e['timestamp'][5:16],e.get('summary','')[:200])
