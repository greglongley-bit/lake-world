"""Result of the human check of the request rule. Human answers typed in from the Google Sheet
'Lake World request check - Greg (60 messages)' as completed on 16th December 2026 (R01..R60 in order):
Y = yes, E = no, asks something else, M = no, only mentions them, U = unclear. Wilson 95% intervals.
Output request_check_result.json"""
import csv,json,math,collections
A="MMYEMYMYEYYYMYMMUEMYMYYYMYMMMYYYYYYEYYEMEYYYMYEEMMMMYMYYYYYM"
assert len(A)==60
K=list(csv.DictReader(open('KEY request check - do not open until finished.csv')))
def wil(k,n):
    if n==0:return None
    z=1.96;p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [round(100*(c-h)),round(100*(c+h))]
out={}
for rule in('1','0'):
    rows=[(a,k) for a,k in zip(A,K) if k['rule_says_request']==rule]
    c=collections.Counter(a for a,_ in rows);n=len(rows)
    out['rule_counted' if rule=='1' else 'rule_not_counted']=dict(n=n,answers=dict(c),yes_pct=round(100*c['Y']/n),yes_ci=wil(c['Y'],n),
        went_there_by_answer={a:'%d of %d'%(sum(int(k['named_went_there']) for x,k in rows if x==a),sum(1 for x,_ in rows if x==a)) for a in 'YEMU'})
allr=list(zip(A,K))
out['all60_went_there_by_answer']={a:'%d of %d'%(sum(int(k['named_went_there']) for x,k in allr if x==a),sum(1 for x,_ in allr if x==a)) for a in 'YEMU'}
json.dump(out,open('request_check_result.json','w'),indent=1);print(json.dumps(out,indent=1))
