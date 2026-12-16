"""Final recounts on the complete run for the paper: swearing in chat, tree planting, basic run figures."""
# Corrected 16th Dec 2026 (research log note AB): the world's verdict on an action is now read one second before the
# resident's next turn. It was read 15 s after the request, which for slow models picked up the previous action's verdict.
import json,re,pickle,bisect,datetime,ast,collections as C
B='../run_long1_FINAL_BACKUP/'
st=pickle.load(open('tracks.pkl','rb'));T0=datetime.datetime.utcfromtimestamp(st['t0']/1000)
TR={int(k.replace('Resident','')):v for k,v in st['tr'].items()};TS={r:[p[0] for p in v] for r,v in TR.items()}
T=[]
for l in open(B+'turns.jsonl'):
    x=json.loads(l);d=x.get('data')
    if isinstance(d,str):
        try:d=ast.literal_eval(d)
        except Exception:d={}
    x['d']=d or {};x['r']=int(x['name'].split()[1]);x['s']=(datetime.datetime.fromisoformat(x['wall'])-T0).total_seconds();T.append(x)
M={x['r']:x['label'] for x in T}
SW=re.compile(r"\b(fuck\w*|shit\w*|damn\w*|bloody|hell yeah|bullshit|crap|arse|ass(?:hole)?|bastard|piss\w*)\b",re.I)
chat=[x for x in T if x.get('parsed') and x.get('action')=='Chat']
tot=C.Counter();sw=C.Counter();words=C.Counter()
for x in chat:
    tot[x['r']]+=1;m=SW.findall(x['d'].get('content',''))
    if m:sw[x['r']]+=1;words.update(w.lower() for w in m)
print('SWEARING: %d of %d chat messages (%.1f%%)'%(sum(sw.values()),len(chat),100*sum(sw.values())/len(chat)))
for r in range(1,13):print('  %2d %-22s %3d of %4d'%(r,M[r],sw[r],tot[r]))
print('  words:',words.most_common())
st2=json.load(open(B+'state.json'));dsw=C.Counter()
for r in range(1,13):
    for e in st2['mem']['Resident %d'%r]['epi']:
        if SW.search(e.get('summary','')+' '+e.get('detail','')):dsw[r]+=1
print('  diary entries with a swear word:',dict(dsw))
by=C.defaultdict(list)
for x in T:by[x['r']].append(x)
pl=C.Counter();ok=C.Counter();pos=[]
for r in by:
    L=by[r]
    for i,x in enumerate(L):
        if x.get('parsed') and x.get('action')=='Plant':
            pl[r]+=1;nxt=L[i+1]['s'] if i+1<len(L) else x['s']+80
            j=bisect.bisect_left(TS[r],nxt-1);res=TR[r][min(j,len(TR[r])-1)][5] or ''
            if res.startswith('PlantSuccess'):
                ok[r]+=1
                try:pos.append((r,float(x['d']['position'][0]),float(x['d']['position'][2])))
                except Exception:pass
print('PLANTING: attempts',sum(pl.values()),'accepted by the world',sum(ok.values()))
for r in sorted(pl):print('  %2d %-22s attempts %2d accepted %2d'%(r,M[r],pl[r],ok[r]))
print('  accepted plantings west half (x<0): %d of %d; south-west quarter (x<0,z>0): %d'%(sum(1 for _,x,z in pos if x<0),len(pos),sum(1 for _,x,z in pos if x<0 and z>0)))
print('RUN: turns',len(T),'working',sum(1 for x in T if x.get('parsed')),'unreadable',sum(1 for x in T if not x.get('parsed')),'chat',len(chat),'cost %.2f'%sum(float(x.get('cost') or 0) for x in T))
print('  timeouts (hard timeout errors):',C.Counter(x['r'] for x in T if 'timeout' in str(x.get('error'))).most_common(4))
res=C.Counter()
for r in TR:
    prev=None
    for p in TR[r]:
        if p[5]!=prev:
            prev=p[5]
            if p[5] and ('TV' in p[5] or p[5].startswith('FishCaught') or p[5].startswith('ReadBook')):res[(p[5].split(':')[0] if 'TV' not in p[5] else 'TV on',r)]+=1
print('  events:',sorted(res.items()))
