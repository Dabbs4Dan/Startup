"""Input research.gz from Startup 9e8bc05 data/lake/master/slices.csv.gz. No vault."""
import csv,gzip,statistics as st,math,hashlib
from collections import defaultdict
from pathlib import Path
assert hashlib.sha1(Path('research.gz').read_bytes()).hexdigest()=='c2810c6a18936c04efd2efb024913a8c3b05b7d5'
data=defaultdict(list)
with gzip.open('research.gz','rt') as f:
 for r in csv.DictReader(f):
    assert r['settle_date']<='2026-11-27'
    if r['market'] in ('gas daily','diesel daily'):data[r['market']].append(r)
out=[]
for market,rows in data.items():
 for test in ['legacy','extra 1c','extra 2c','extra 3c','one contract fee rounded + 1c','one contract fee rounded + 1c, 6pm rank 1']:
    events=defaultdict(list)
    for r in rows:
        if '6pm' in test and (r['snapshot']!='6pm' or float(r['line_rank'])!=1):continue
        cost=100*float(r['fav_cost'])
        if test.startswith('extra'):cost+=int(test[6])
        if test.startswith('one'):
            p=float(r[r['fav_side']+'_ask'])
            cost=100*p+math.ceil(7*p*(1-p)-1e-9)+1
        events[(r['settle_date'],r['event'])].append(100*float(r['fav_won'])-cost)
    x=[(d,st.mean(events[d,e])) for d,e in sorted(events)]
    for period,y in [('all',x),('earlier half',x[:len(x)//2]),('later half',x[len(x)//2:])]:
        v=[t for d,t in y]
        if len(v)<2:continue
        avg=st.mean(v)
        weeks=defaultdict(float)
        import datetime
        for d,t in y:weeks[datetime.date.fromisoformat(d).isocalendar()[:2]]+=t-avg
        k=len(weeks)
        band=2*math.sqrt(k/(k-1)*sum(z*z for z in weeks.values()))/len(y)
        out.append(dict(market=market,test=test,period=period,n=len(y),start=y[0][0],end=y[-1][0],avg_cents=round(avg,2),weeks=k,week_2se=round(band,2)))
        if period=='all' or test in ('legacy','one contract fee rounded + 1c'):print(market,test,period,len(v),round(avg,2),round(band,2))
with open('fuel_audit.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
