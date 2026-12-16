"""Saves the position over time of the eight named objects the world tracks (from the position record). Resumable."""
import json,struct,zlib,pickle,os,time,sys
B='../run_long1_FINAL_BACKUP/'
defs=json.load(open(B+'world_defs.json'))
NAMES={'FishingRod','Book','Football','Flag','Remote','Ring','Rock','TVScreen'}
ids={int(k):(v.get('render') or {}).get('role') for k,v in defs.items() if (v.get('render') or {}).get('role') in NAMES}
OUT='object_tracks.pkl'
st=pickle.load(open(OUT,'rb')) if os.path.exists(OUT) else {'off':0,'t0':None,'tr':{n:[] for n in NAMES},'done':False,'last':{}}
if st['done']:print('DONE');sys.exit()
T=time.time()
with open(B+'world_history.bin','rb') as f:
    f.seek(st['off'])
    while time.time()-T<150:
        h=f.read(4)
        if len(h)<4:st['done']=True;break
        n=struct.unpack('>I',h)[0];b=f.read(n)
        if len(b)<n:st['done']=True;break
        fr=json.loads(zlib.decompress(b))
        if st['t0'] is None:st['t0']=fr['w']
        s=(fr['w']-st['t0'])/1000.0
        if s>30.3*3600:st['done']=True;break
        for e in fr.get('e',[]):
            nm=ids.get(e[0])
            if nm and e[1]:
                p=(round(e[1][0],1),round(e[1][2],1),round(e[1][1],1))
                if st['last'].get(nm)!=p:
                    st['tr'][nm].append((round(s,1),)+p);st['last'][nm]=p
        st['off']=f.tell()
pickle.dump(st,open(OUT,'wb'))
print('DONE' if st['done'] else 'MORE',{k:len(v) for k,v in st['tr'].items()},ids)
