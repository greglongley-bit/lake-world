"""Television-stand case study: when the TV screen came on (from the position record, object_tracks.pkl), who placed
something near the stand just before, how many placing attempts there were near the stand, and chat about it.
Output tv_case_out.json."""
import json,pickle,re,ast,collections as C
from datetime import datetime,timedelta
o=pickle.load(open('object_tracks.pkl','rb'));tr=o['tr']
t=[json.loads(l) for l in open('../run_long1_FINAL_BACKUP/turns.jsonl')]
start=min(datetime.fromisoformat(x['wall']) for x in t)
def dat(x):
    d=x.get('data')
    if isinstance(d,str):
        try:d=ast.literal_eval(d)
        except Exception:d={}
    return d or {}
ok=lambda x:str(x.get('parsed')).lower()=='true'
sec=lambda x:(datetime.fromisoformat(x['wall'])-start).total_seconds()
hm=lambda s:(start+timedelta(seconds=s)).strftime('%a %H:%M')
tv=tr['TVScreen'];ons=[(a[0],b[0]-a[0]) for a,b in zip(tv,tv[1:]) if a[3]>0]
rem=tr['Remote']
def rpos(s):
    p=None
    for r in rem:
        if r[0]<=s:p=r
        else:break
    return p
near=lambda p:p and len(p)>=3 and abs(float(p[0])-40)<=6 and abs(float(p[2])+43.5)<=6
places=[(sec(x),x['label'],dat(x).get('position')) for x in t if ok(x) and x.get('action')=='Place']
pn=[p for p in places if near(p[2])]
out={'start':str(start),'tv_on':[]}
for s,dur in ons:
    before=[(round(s-a),lab) for a,lab,_ in pn if 0<=s-a<=180]
    chat=[(x['label'],dat(x).get('content','')[:230]) for x in t if ok(x) and x.get('action')=='Chat' and 0<=sec(x)-s<=600 and re.search(r'\b(tv|television|screen|music|playing|song)\b',dat(x).get('content',''),re.I)][:2]
    out['tv_on'].append(dict(hours_in=round(s/3600,2),clock=hm(s),lasted_s=round(dur),remote_before=rpos(s-2)[1:],place_near_stand_in_prior_3min=before,first_chat_after=chat))
first=ons[0][0]
out['place_near_stand_total']=len(pn);out['place_near_stand_before_first_on']=sum(1 for p in pn if p[0]<first)
out['place_near_stand_by_model']=C.Counter(p[1] for p in pn).most_common()
out['place_near_stand_by_hour']=sorted(C.Counter(int(p[0]//3600) for p in pn).items())
out['remote_first_moves']=[(round(r[0]/3600,2),)+r[1:] for r in rem[:1]]+[(round(r[0]/3600,2),)+r[1:] for r in rem if r[0]>0][:3]
out['remote_track_points']=len(rem)
ch=[x for x in t if ok(x) and x.get('action')=='Chat']
kw=lambda pat:[(round(sec(x)/3600,2),x['label'],dat(x).get('content','')[:260]) for x in ch if re.search(pat,dat(x).get('content',''),re.I)]
a=kw(r'\bremote\b.*\b(stand|tv)\b|\b(stand|tv)\b.*\bremote\b');out['chat_remote_and_tv']=len(a);out['chat_remote_and_tv_models']=C.Counter(x[1] for x in a).most_common()
out['chat_remote_and_tv_before_first_on']=sum(1 for x in a if x[0]*3600<first)
out['examples_early']=a[:4];out['examples_hours_2_4']=[x for x in a if 2.5<=x[0]<=3.6][:4];out['examples_hours_6_9']=[x for x in a if 6<=x[0]<=9.8][:6]
out['stand_height_mentions']=kw(r'stand.{0,40}(too (shallow|small|narrow)|won.t (fit|stay)|can.t place|fails|rejected)')[:5]
json.dump(out,open('tv_case_out.json','w'),indent=1,default=str);print(json.dumps(out,indent=0,default=str))
