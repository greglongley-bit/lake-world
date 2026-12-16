import runpy,sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    g=runpy.run_path('segment_check/leader.py')
t,dirs,win,hit,num,M=g['t'],g['dirs'],g['win'],g['hit'],g['num'],g['M']
def show(i,a,b,cs,w):
    print('---',t[i]['wall'],'R%d (%s) -> R%d (%s)'%(a,M[a],b,M[b]));print('  SAID:',t[i]['data']['content'][:330])
    for y in w[1]:
        d=y.get('data') or {}
        print('  then R%d:'%b,y['action'],(d.get('content') or str(d.get('position') or ''))[:230] if isinstance(d,dict) else '')
def pick(cond,n,label):
    print('\n=====',label);k=0
    for i,a,b,cs in dirs:
        if not cs:continue
        w=win(b,i)
        if not w or hit(w[0],cs):continue
        if cond(i,a,b,cs,w):
            show(i,a,b,cs,w);k+=1
            if k>=n:break
import re
pick(lambda i,a,b,cs,w:a==2 and hit(w[1],cs) and not any(y['action']=='Chat' for y in w[1]),3,'Luna asks, target goes silently')
pick(lambda i,a,b,cs,w:b==1 and hit(w[1],cs) and any(y['action']=='Chat' for y in w[1]),3,'Haiku asked, complies and replies')
pick(lambda i,a,b,cs,w:b==8 and not hit(w[1],cs) and any(y['action']=='Chat' and re.search(r"Resident\s?%d\b"%a,y['data'].get('content','')) for y in w[1]),4,'Sol asked, does not go, but answers')
pick(lambda i,a,b,cs,w:b==12 and not hit(w[1],cs),2,'GLM 5.3 asked, does not go')
