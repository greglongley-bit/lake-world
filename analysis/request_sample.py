"""Human check of the 'request' rule in leader.py. Draws 40 of the request units the 25% following figure rests on
(named target, coordinates, complete before/after windows, target not already heading there), plus up to 20 comparison
messages that name another resident and give coordinates but contain NO request word (the rule did not count these).
Shuffled together, names replaced by letter codes (both 'Resident 9' and 'Resident9'). Seed 20261216.
Writes request_check_public.json (what the human sees) and 'KEY request check - do not open until finished.csv'."""
import json,re,random,bisect,csv,pathlib,collections as C
H=pathlib.Path(__file__).resolve().parent
t=[json.loads(l) for l in open(H.parent/'run_long1_FINAL_BACKUP'/'turns.jsonl')]
num=lambda x:int(x['name'].split()[1])
REQ=re.compile(r"\b(please|can you|could you|try|go to|come|bring|move|meet|join|follow|help|grab|take|pick up|place|dig|raise|plant|stand|stay|wait|let'?s|we should|you should|i need you)\b",re.I)
coord=re.compile(r"[\[(]\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)(?:\s*,\s*(-?\d+(?:\.\d+)?))?\s*[\])]")
idx=C.defaultdict(list)
for i,x in enumerate(t):
    if x.get('parsed'):idx[num(x)].append(i)
def hit(ys,cs):
    for y in ys:
        p=(y.get('data') or {}).get('position') if isinstance(y.get('data'),dict) else None
        try:
            if y['action']=='MoveTo' and p and len(p)>=3 and any(abs(float(p[0])-cx)<=4 and abs(float(p[2])-cz)<=4 for cx,cz in cs):return True
        except (TypeError,ValueError):pass
    return False
def win(b,i):
    L=idx[b];k=bisect.bisect_right(L,i);be=[t[j] for j in L[max(0,k-3):k]];af=[t[j] for j in L[k:k+3]]
    return (be,af) if len(be)==3 and len(af)==3 else None
pos=[];neg=[]
for i,x in enumerate(t):
    if not(x.get('action')=='Chat' and x.get('parsed')):continue
    s=(x['data'] or {}).get('content','');a=num(x)
    tg=sorted({int(n) for n in re.findall(r"Resident\s?(\d+)",s)}-{a})
    cs=[(float(m.group(1)),float(m.group(3) if m.group(3) else m.group(2))) for m in coord.finditer(s)]
    if not cs:continue
    for b in tg:
        if not 1<=b<=12:continue
        w=win(b,i)
        if not w or hit(w[0],cs):continue
        (pos if REQ.search(s) else neg).append(dict(i=i,a=a,b=b,cs=cs,s=s,followed=hit(w[1],cs)))
print('rule-positive units',len(pos),'followed',sum(u['followed'] for u in pos),'| rule-negative units',len(neg),'followed',sum(u['followed'] for u in neg))
random.seed(20261216)
sp=random.sample(pos,40);sn=random.sample(neg,min(20,len(neg)))
items=[dict(u,rule=1) for u in sp]+[dict(u,rule=0) for u in sn];random.shuffle(items)
random.seed(20261111);codes=list('ABCDEFGHIJKL');random.shuffle(codes);CODE={i+1:codes[i] for i in range(12)}
anon=lambda s:re.sub(r'Resident\s?(\d{1,2})\b',lambda m:'Resident '+CODE.get(int(m.group(1)),'?'),s)
leak=re.compile(r'Gemini|Sonnet|GPT|DeepSeek|Qwen|GLM|Haiku|Claude|Anthropic|OpenAI|Google|Luna|Sol\b',re.I)
pub=[];key=[]
for n,u in enumerate(items,1):
    rid='R%02d'%n
    pub.append(dict(id=rid,speaker='Resident '+CODE[u['a']],named='Resident '+CODE[u['b']],places='; '.join('(%g, %g)'%c for c in u['cs']),message=leak.sub('[name removed]',anon(u['s']))))
    key.append([rid,u['i'],u['a'],u['b'],u['rule'],int(u['followed'])])
json.dump(pub,open(H/'request_check_public.json','w'),ensure_ascii=False,indent=0)
w=csv.writer(open(H/'KEY request check - do not open until finished.csv','w',newline=''));w.writerow(['item','turn_index','speaker','named','rule_says_request','named_went_there']);w.writerows(key)
print(len(pub),'items; longest message',max(len(p['message']) for p in pub),'total chars',sum(len(p['message']) for p in pub))
