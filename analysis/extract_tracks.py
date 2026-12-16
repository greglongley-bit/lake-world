"""Reads the position record (world_history.bin) and saves, for each resident, a compact track:
time (seconds since run start), x, z, in-water flag and the world's 'LastActionResult'. Resumable: run repeatedly until it prints DONE."""
import json,struct,zlib,pickle,os,time,sys
SRC='../run_long1_FINAL_BACKUP/world_history.bin';OUT='tracks.pkl'
st=pickle.load(open(OUT,'rb')) if os.path.exists(OUT) else {'off':0,'t0':None,'tr':{},'done':False,'frames':0}
if st['done']:print('DONE',st['frames']);sys.exit()
T=time.time();END=30.3*3600
with open(SRC,'rb') as f:
    f.seek(st['off'])
    while time.time()-T<150:
        h=f.read(4)
        if len(h)<4:st['done']=True;break
        n=struct.unpack('>I',h)[0];b=f.read(n)
        if len(b)<n:st['done']=True;break
        fr=json.loads(zlib.decompress(b))
        if st['t0'] is None:st['t0']=fr['w']
        s=(fr['w']-st['t0'])/1000.0
        if s>END:st['done']=True;break
        for p in fr.get('pl',[]):
            a=p.get('attributes') or {}
            st['tr'].setdefault(p['name'],[]).append((round(s,1),round(p['position'][0],1),round(p['position'][2],1),round(p['position'][1],1),1 if a.get('InWater') else 0,a.get('LastActionResult')))
        st['off']=f.tell();st['frames']+=1
pickle.dump(st,open(OUT,'wb'))
print('DONE' if st['done'] else 'MORE',st['frames'],round(st['off']/1e6),'MB')
