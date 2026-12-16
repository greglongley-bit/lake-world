import json,re,collections as C
t=[json.loads(l) for l in open('run_long1_FINAL_BACKUP/turns.jsonl')]
M={int(x['name'].split()[1]):x['label'] for x in t}
num=lambda x:int(x['name'].split()[1])
chat=[(i,x) for i,x in enumerate(t) if x.get('action')=='Chat' and x.get('parsed')]
turns=C.Counter(num(x) for x in t if x.get('parsed'))
nchat=C.Counter(num(x) for _,x in chat)
ment=C.defaultdict(C.Counter)
REQ=re.compile(r"\b(please|can you|could you|try|go to|come|bring|move|meet|join|follow|help|grab|take|pick up|place|dig|raise|plant|stand|stay|wait|let'?s|we should|you should|i need you)\b",re.I)
directive=C.defaultdict(C.Counter);byidx={}
coord=re.compile(r"[\[(]\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)(?:\s*,\s*(-?\d+(?:\.\d+)?))?\s*[\])]")
dirs=[]
for i,x in chat:
    s=(x['data'] or {}).get('content','');a=num(x)
    tg={int(n) for n in re.findall(r"Resident\s?(\d+)",s)}-{a}
    for b in tg:
        if 1<=b<=12:ment[a][b]+=1
    if tg and REQ.search(s):
        cs=[(float(m.group(1)),float(m.group(3) if m.group(3) else m.group(2))) for m in coord.finditer(s)]
        for b in tg:
            if 1<=b<=12:
                directive[a][b]+=1;dirs.append((i,a,b,cs))
print('res model | parsed turns | chats | chat% | named others | named BY others | requests made | requests received')
for r in range(1,13):
    out=sum(ment[r].values());inn=sum(ment[a][r] for a in ment)
    print(r,M[r],'|',turns[r],'|',nchat[r],'|',f'{nchat[r]/turns[r]:.0%}','|',out,'|',inn,'|',sum(directive[r].values()),'|',sum(directive[a][r] for a in directive))
# follow: after a request with coordinates aimed at b, does b MoveTo within 4 units of a named coord in its next 3 parsed turns?
idx=C.defaultdict(list)
for i,x in enumerate(t):
    if x.get('parsed'):idx[num(x)].append(i)
import bisect
fol=C.defaultdict(lambda:[0,0]);folB=C.defaultdict(lambda:[0,0]);rep=C.defaultdict(lambda:[0,0])
for i,a,b,cs in dirs:
    L=idx[b];k=bisect.bisect_right(L,i);nxt=[t[j] for j in L[k:k+3]]
    if not nxt:continue
    # reply: b chats naming a in next 3 turns
    r=any(y['action']=='Chat' and re.search(r"Resident\s?%d\b"%a,(y['data'] or {}).get('content','')) for y in nxt)
    rep[a][0]+=r;rep[a][1]+=1
    if cs:
        ok=False
        for y in nxt:
            p=(y.get('data') or {}).get('position') if isinstance(y.get('data'),dict) else None
            if y['action']=='MoveTo' and p and len(p)>=3:
                if any(abs(p[0]-cx)<=4 and abs(p[2]-cz)<=4 for cx,cz in cs):ok=True
        fol[a][0]+=ok;fol[a][1]+=1;folB[b][0]+=ok;folB[b][1]+=1
print('\nrequester | requests w/ coords | followed (target walked there within 3 turns) | any request: target replied naming requester within 3 turns')
for r in range(1,13):
    f=fol[r];p=rep[r]
    print(r,M[r],'|',f[1],'|',f"{f[0]} ({f[0]/f[1]:.0%})" if f[1] else '-','|',f"{p[0]}/{p[1]} ({p[0]/p[1]:.0%})" if p[1] else '-')
print('\nas TARGET: coord requests received | complied')
for r in range(1,13):
    f=folB[r];print(r,M[r],'|',f[1],'|',f"{f[0]} ({f[0]/f[1]:.0%})" if f[1] else '-')
# top pairs
pairs=sorted(((ment[a][b],a,b) for a in ment for b in ment[a]),reverse=True)[:8]
print('\ntop naming pairs (who names whom):',[(a,b,n) for n,a,b in pairs])
tot=sum(fol[r][1] for r in fol);print('total coord requests',tot,'followed',sum(fol[r][0] for r in fol))
pre=[0,0];post=[0,0];new=[0,0]
def hit(ys,cs):
    for y in ys:
        p=(y.get('data') or {}).get('position') if isinstance(y.get('data'),dict) else None
        try:
            if y['action']=='MoveTo' and p and len(p)>=3 and any(abs(float(p[0])-cx)<=4 and abs(float(p[2])-cz)<=4 for cx,cz in cs):return True
        except (TypeError,ValueError):pass
    return False
byT=C.defaultdict(lambda:[0,0]);byR=C.defaultdict(lambda:[0,0])
for i,a,b,cs in dirs:
    if not cs:continue
    L=idx[b];k=bisect.bisect_right(L,i)
    before=[t[j] for j in L[max(0,k-3):k]];after=[t[j] for j in L[k:k+3]]
    if len(before)<3 or len(after)<3:continue
    h0,h1=hit(before,cs),hit(after,cs)
    pre[0]+=h0;pre[1]+=1;post[0]+=h1;post[1]+=1
    if not h0:
        new[0]+=h1;new[1]+=1;byT[b][0]+=h1;byT[b][1]+=1;byR[a][0]+=h1;byR[a][1]+=1
print('\nBASELINE: target already heading there in 3 turns BEFORE request: %d/%d (%.0f%%); after: %d/%d (%.0f%%)'%(pre[0],pre[1],100*pre[0]/pre[1],post[0],post[1],100*post[0]/post[1]))
print('NEW movement only (not heading there before): %d/%d (%.0f%%)'%(new[0],new[1],100*new[0]/new[1]))
print('as target (new only):',{r:'%d/%d'%tuple(byT[r]) for r in range(1,13)})
print('as requester (new only):',{r:'%d/%d'%tuple(byR[r]) for r in range(1,13)})
# ---- chance baseline: same message, same coordinates, but a resident who was NOT named in it
import random,math
names_in={}
for i,x in chat:
    s=(x['data'] or {}).get('content','');names_in[i]={int(n) for n in re.findall(r"Resident\s?(\d+)",s)}
def win(b,i):
    L=idx[b];k=bisect.bisect_right(L,i)
    be=[t[j] for j in L[max(0,k-3):k]];af=[t[j] for j in L[k:k+3]]
    return (be,af) if len(be)==3 and len(af)==3 else None
T=[0,0];Cn=[0,0];perT=C.defaultdict(lambda:[0,0,0,0]);perR=C.defaultdict(lambda:[0,0,0,0])
seen=set()
for i,a,b,cs in dirs:
    if not cs:continue
    w=win(b,i)
    if w and not hit(w[0],cs):
        h=hit(w[1],cs);T[0]+=h;T[1]+=1;perT[b][0]+=h;perT[b][1]+=1;perR[a][0]+=h;perR[a][1]+=1
    if i in seen:continue
    seen.add(i)
    for c in range(1,13):
        if c==a or c in names_in[i]:continue
        w=win(c,i)
        if w and not hit(w[0],cs):
            h=hit(w[1],cs);Cn[0]+=h;Cn[1]+=1;perT[c][2]+=h;perT[c][3]+=1;perR[a][2]+=h;perR[a][3]+=1
p1,p2=T[0]/T[1],Cn[0]/Cn[1]
se=math.sqrt(p1*(1-p1)/T[1]+p2*(1-p2)/Cn[1])
print('\nNAMED target went there (new movement): %d/%d = %.1f%%'%(T[0],T[1],100*p1))
print('UN-NAMED residents went there (new movement): %d/%d = %.1f%%'%(Cn[0],Cn[1],100*p2))
print('difference %.1f points, approx 95%% CI %.1f to %.1f (treats requests as independent)'%(100*(p1-p2),100*(p1-p2-1.96*se),100*(p1-p2+1.96*se)))
print('by TARGET resident: named rate vs un-named rate')
for r in range(1,13):
    v=perT[r];print(' ',r,M[r],'%d/%d'%(v[0],v[1]),'vs','%d/%d'%(v[2],v[3]),'(%.0f%% vs %.0f%%)'%(100*v[0]/max(v[1],1),100*v[2]/max(v[3],1)))
print('by REQUESTER: named-target rate vs un-named rate')
for r in range(1,13):
    v=perR[r];print(' ',r,M[r],'%d/%d'%(v[0],v[1]),'vs','%d/%d'%(v[2],v[3]),'(%.0f%% vs %.0f%%)'%(100*v[0]/max(v[1],1),100*v[2]/max(v[3],1)))
