"""Play-like behaviour: both judges score four yes/no signs on every 30-minute segment.
Usage: python3 play_judge.py <grok|mistral> <pilot|full> <cap_usd_for_play> <time_limit_s>
Text is the same anonymised segment text as the activity labels, with one fix: names written
without a space ('Resident9') are also replaced by the letter code. A yes counts only if the
quoted evidence is found in the segment text (field 'counted'); the raw answer is kept too."""
import json,re,csv,sys,time,random,threading,pathlib
from concurrent.futures import ThreadPoolExecutor
import judge as J
H=pathlib.Path(__file__).resolve().parent;OUT=H/'play_out'
random.seed(20261111);codes=list('ABCDEFGHIJKL');random.shuffle(codes);CODE={str(i+1):codes[i] for i in range(12)}
def fix(s):return re.sub(r'Resident(\d{1,2})\b',lambda m:'Resident '+CODE[m.group(1)],s)
def norm(s):return re.sub(r'[^a-z0-9]+',' ',(s or '').lower()).strip()
def parse(txt,text):
    m=re.search(r'\{.*\}',txt or '',re.S)
    if not m:return None
    try:d=json.loads(m.group(0))
    except:return None
    out={};nt=norm(text)
    for k in('s1','s2','s3','s4'):
        v=d.get(k)
        if not isinstance(v,dict):return None
        p=str(v.get('present','')).strip().lower()
        if p not in('yes','no'):return None
        ev=str(v.get('evidence') or '');ne=norm(re.sub(r'^\d\d:\d\d:\d\d\s+','',ev.strip()))
        found=len(ne)>=12 and (ne in nt or ne[:60] in nt)
        out[k]=dict(raw=p,evidence=ev[:400],found=found,counted=(p=='yes' and found))
    return out
def spent():
    t=0
    for f in OUT.glob('*.jsonl'):
        for l in open(f):
            try:t+=json.loads(l).get('cost') or 0
            except:pass
    return t
if __name__=='__main__':
    judge,scope,cap,tlimit=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
    prompt=(H/'play_prompt.txt').read_text()
    segs=J.build()
    for s in segs.values():s['text']=fix(s['text'])
    key={f"{r['resident']}|{r['window_start']}":r for r in csv.DictReader(open(H/'KEY play - do not open until you have finished scoring.csv'))}
    for i,r in key.items():assert segs[i]['resident']==r['code'],i
    pub={x['id']:x['text'] for x in json.load(open(H/'play_segments_public.json'))}
    for i,r in key.items():assert segs[i]['text']==pub[r['segment']],('text differs',r['segment'])
    ids=list(key) if scope=='pilot' else sorted(segs)
    out=OUT/f'{judge}.jsonl';done=set()
    if out.exists():
        for l in open(out):
            try:d=json.loads(l)
            except:continue
            if d.get('ok'):done.add(d['id'])
    todo=[i for i in ids if i not in done]
    t0=time.time();lock=threading.Lock();st=[0,0,0.0]
    def work(i):
        if time.time()-t0>tlimit or spent()>=cap:return
        r=J.call(J.JUDGES[judge],prompt,segs[i]['text']);u=r.get('usage') or {};txt=''
        try:txt=r['choices'][0]['message']['content'] or ''
        except:pass
        p=parse(txt,segs[i]['text'])
        rec=dict(id=i,seg=(key.get(i) or {}).get('segment'),resident=segs[i]['resident'],ok=bool(p),signs=p,raw=txt[:1500],cost=u.get('cost'),err=r.get('error'))
        with lock:
            open(out,'a').write(json.dumps(rec)+'\n');st[0]+=1;st[1]+=rec['ok'];st[2]+=rec['cost'] or 0
    with ThreadPoolExecutor(32) as ex:list(ex.map(work,todo))
    print(f'{judge} {scope}: total {len(ids)} already {len(done)} done now {st[0]} ok {st[1]} cost now ${st[2]:.3f} play total ${spent():.3f}')
