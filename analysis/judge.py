import json,random,re,csv,collections,sys,time,os,pathlib,urllib.request,urllib.error,threading
from datetime import datetime,timedelta
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(__file__).resolve().parent;ROOT=H.parent
B=ROOT/'run_long1_FINAL_BACKUP'
LABELS=["exploring and moving","carrying objects","placing or building","digging and planting","fishing","throwing","jumping","raising or lowering the ground","reading","coordinating with others in chat","social chat","resting or doing nothing","no valid action"]
JUDGES={'grok':'x-ai/grok-4.7','mistral':'mistralai/mistral-large-4-0'}
def key():
    for envf in (ROOT.parent/'.env',ROOT/'.env'):
        if envf.exists():
            for l in envf.read_text().splitlines():
                if l.startswith('OPENROUTER_API_KEY='):return l.split('=',1)[1].strip().strip('"').strip("'")
KEY=key()
def build():
    rows=[]
    for l in open(B/'turns.jsonl'):
        try:t=json.loads(l)
        except:continue
        t['dt']=datetime.fromisoformat(t['wall']);rows.append(t)
    st=json.load(open(B/'state.json'))
    start=min(t['dt'] for t in rows)
    random.seed(20261111)
    codes=list('ABCDEFGHIJKL');random.shuffle(codes)   # same mapping as the human check
    code={f'Resident {i+1}':codes[i] for i in range(12)}
    by=collections.defaultdict(lambda:collections.defaultdict(list))
    for t in rows:by[t['name']][int((t['dt']-start).total_seconds()//1800)].append(t)
    diary=collections.defaultdict(list)
    for r,v in st['mem'].items():
        for d in v.get('epi',[]):
            try:dt=datetime.fromisoformat(d['timestamp'].replace('Z',''))
            except:continue
            diary[r].append((dt,d.get('summary',''),d.get('detail','')))
    def anon(s):return re.sub(r'Resident (\d+)',lambda m:'Resident '+code.get('Resident '+m.group(1),'?'),s)
    def fmt(t):
        a=t.get('action');d=t.get('data') or {}
        if str(t.get('parsed')).lower()=='false' or a is None:return 'Reply could not be read by the world (no action taken)'
        def xy(p):
            try:
                return f'({p[0]:g}, {p[2]:g})' if len(p)>=3 else f'({p[0]:g}, {p[1]:g})'
            except Exception:
                return ''
        if a=='MoveTo':
            p=d.get('position');return ('Walked toward '+xy(p)).strip() if p else 'Walked'
        if a=='Chat':return 'Said in chat: "'+d.get('content','')+'"'
        if a in('Pickup','Place','Dig','Plant','Raise'):
            p=d.get('position');v={'Pickup':'Picked up something at','Place':'Placed something at','Dig':'Dug at','Plant':'Planted at','Raise':'Raised the ground at'}[a]
            return (v+' '+xy(p)).strip() if p else v
        return {'Throw':'Threw something','Jump':'Jumped','Fish':'Fished','Read':'Read the book','Stop':'Stopped (stood still)','semantic_memory':'Rewrote its knowledge notes'}.get(a,a)
    leak=re.compile(r'Gemini|Sonnet|GPT|DeepSeek|Qwen|GLM|Haiku|Claude|Anthropic|OpenAI|Google|Luna|Sol\b',re.I)
    segs={}
    for n,ks in by.items():
        for k,L in ks.items():
            if len(L)<3:continue
            w0=start+timedelta(minutes=30*k);w1=w0+timedelta(minutes=30)
            ev=[(t['dt'],fmt(t)) for t in L]
            for dt,s,det in diary[n]:
                if w0<=dt<w1:ev.append((dt,'Wrote a diary entry: '+s+' '+det))
            ev.sort(key=lambda e:e[0])
            text=leak.sub('[name removed]','\n'.join(e[0].strftime('%H:%M:%S')+'  '+anon(e[1]) for e in ev))
            segs[f'{n}|{w0.isoformat()}']=dict(resident=code[n],window=w0.strftime('%a %d %b %H:%M')+'-'+w1.strftime('%H:%M'),text=text)
    return segs
def pilot_ids():
    ids=[];m={}
    for r in csv.DictReader(open(H/'KEY - do not open until you have finished labelling.csv')):
        i=f"{r['resident']}|{r['window_start']}";ids.append(i);m[i]=r['segment']
    return ids,m
def call(model,prompt,text):
    body={'model':model,'temperature':0,'seed':1,'max_tokens':(20000 if 'mistral' in model else 5000),'reasoning':{'effort':'low'},'usage':{'include':True},
          'messages':[{'role':'system','content':prompt},{'role':'user','content':'Record of the 30 minutes:\n\n'+text}]}
    for att in range(3):
        try:
            rq=urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+KEY,'Content-Type':'application/json'})
            return json.load(urllib.request.urlopen(rq,timeout=90))
        except urllib.error.HTTPError as e:
            msg=e.read().decode()[:300]
            if e.code in(429,500,502,503) and att<2:time.sleep(3*(att+1));continue
            return {'error':f'{e.code} {msg}'}
        except Exception as e:
            if att<2:time.sleep(3);continue
            return {'error':str(e)[:200]}
def parse(txt):
    m=re.search(r'\{.*\}',txt or '',re.S)
    if not m:return None
    try:d=json.loads(m.group(0))
    except:return None
    mn=d.get('main');al=[x for x in (d.get('also') or []) if x in LABELS and x!=mn][:2]
    return {'main':mn,'also':al,'valid':mn in LABELS}
def spent():
    t=0
    for f in (H/'judge_out').glob('*.jsonl'):
        for l in open(f):
            try:t+=json.loads(l).get('cost') or 0
            except:pass
    return t
if __name__=='__main__':
    judge,scope,cap,tlimit=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
    prompt=(H/'judge_prompt.txt').read_text()
    segs=build();pids,pm=pilot_ids()
    ids=pids if scope=='pilot' else (sys.argv[5:] and None) or sorted(segs)
    if scope=='limit2':ids=pids[:2]
    out=H/'judge_out'/f'{judge}_{"pilot" if scope in("pilot","limit2") else "full"}.jsonl'
    if scope=='full':
        pass
    done=set()
    for f in (H/'judge_out').glob(f'{judge}_*.jsonl'):
        for l in open(f):
            try:d=json.loads(l)
            except:continue
            if d.get('ok'):done.add(d['id'])
    todo=[i for i in ids if i in segs and i not in done]
    t0=time.time();lock=threading.Lock();stats=[0,0,0.0]
    def work(i):
        if time.time()-t0>tlimit or spent()>=cap:return
        r=call(JUDGES[judge],prompt,segs[i]['text'])
        u=(r.get('usage') or {})
        txt=''
        try:txt=r['choices'][0]['message']['content'] or ''
        except:pass
        p=parse(txt)
        rec=dict(id=i,seg=pm.get(i),resident=segs[i]['resident'],window=segs[i]['window'],ok=bool(p and p['valid']),label=p,raw=txt[:600],cost=u.get('cost'),pt=u.get('prompt_tokens'),ct=u.get('completion_tokens'),err=r.get('error'),rt=(u.get('completion_tokens_details') or {}).get('reasoning_tokens'))
        with lock:
            open(out,'a').write(json.dumps(rec)+'\n');stats[0]+=1;stats[1]+=rec['ok'];stats[2]+=rec['cost'] or 0
    with ThreadPoolExecutor(32) as ex:list(ex.map(work,todo))
    print(f'{judge} {scope}: remaining {len(todo)-stats[0]} done now {stats[0]} ok {stats[1]} cost this run ${stats[2]:.3f}; total spent on judging ${spent():.3f}')
