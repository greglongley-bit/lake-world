"""Judge labels by resident, both judges, for the six labels that passed the human check (presence kappa adequate).
A label counts as present in a segment if it is the judge's main label or one of its 'also' labels.
Output judge_out/by_resident.json: for each model, segments and 'Grok / Mistral' counts per label."""
import json,glob,collections
MODEL={1:'Haiku 5.5',2:'GPT-6 Luna',3:'DeepSeek V4 Flash',4:'Qwen3.8 Flash',5:'Gemini 3.5 Flash-Lite',6:'GLM 5.3 Flash',7:'Sonnet 5.5',8:'GPT-6.1 Sol',9:'DeepSeek V4 Pro',10:'Qwen3.8 Max',11:'Gemini 3.8 Flash',12:'GLM 5.3'}
LAB=['fishing','social chat','resting or doing nothing','coordinating with others in chat','placing or building','raising or lowering the ground']
J={}
for j in('grok','mistral'):
    d={}
    for f in glob.glob(f'judge_out/{j}_*.jsonl'):
        for l in open(f):
            try:r=json.loads(l)
            except:continue
            if r.get('ok'):d[r['id']]=r['label']
    J[j]=d
ids=sorted(set(J['grok'])&set(J['mistral']));print(len(ids))
out={}
for n in range(1,13):
    mine=[i for i in ids if i.split('|')[0]==f'Resident {n}']
    row={'segments':len(mine)}
    for L in LAB:
        c=[sum(1 for i in mine if L==J[j][i]['main'] or L in (J[j][i].get('also') or [])) for j in('grok','mistral')]
        row[L]=f'{c[0]} / {c[1]}'
    row['fishing_main_grok']=sum(1 for i in mine if J['grok'][i]['main']=='fishing')
    out[MODEL[n]]=row
json.dump(out,open('judge_out/by_resident.json','w'),indent=1)
for m,r in out.items():print(m,'|',r['segments'],'|',' | '.join(r[L] for L in LAB),'| fishmain',r['fishing_main_grok'])
