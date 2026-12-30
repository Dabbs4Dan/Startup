from book import get
from triage import read,save
from collections import defaultdict
from datetime import datetime
import json,statistics
from pathlib import Path
fuel='KXAAAGASD KXAAAGASW KXAAAGASM KXDIESELD KXDIESELW KXDIESELMON'.split()
def run():
 events={r[0]:r[1:] for _,r in read('events')}
 d=defaultdict(list)
 for time,m in read('exclude'):
    b,a,x,y,v=[float(z or 0) for z in m[2:7]]
    if 0<b<a<1 and .03<=round((b+a)/2,6)<=.97 and min(x,y)>0 and v>0:
        s,c,_=events.get(m[1],(m[0].split('-')[0],'unknown',False))
        d[m[1]].append(dict(series=s,category=c,event=m[1],ticker=m[0],strike=m[8],yes_buy=round(100*a,3),no_buy=round(100*(1-b),3),gap=round(100*(a-b),3),yes_size=y,no_size=x,volume24=v,observed=time))
 rows=[]
 for g in d.values():
    for i,r in enumerate(sorted(g,key=lambda z:-z['volume24'])[:3]):
        r['rank']=i+1
        if r['series'] in fuel or (r['gap']<=3 and min(r['yes_size'],r['no_size'])>=10 and r['volume24']>=10000):rows.append(r)
 end=int(datetime.fromisoformat(time).timestamp())//3600*3600
 print('shortlist',len(rows),flush=True)
 for i in range(0,len(rows),40):
    chunk=rows[i:i+40]
    data=get('markets/candlesticks',market_tickers=','.join(r['ticker'] for r in chunk),start_ts=end-86400,end_ts=end,period_interval=60)
    hist={item['market_ticker']:item['candlesticks'] for item in data['markets']}
    for r in chunk:
        hourly=[t for t in hist.get(r['ticker'],[]) if end-86400<t['end_period_ts']<=end]
        spreads=[]
        for t in hourly:
            b,a=[float(t.get(k,{}).get('close_dollars') or 0) for k in ('yes_bid','yes_ask')]
            if float(t.get('volume_fp') or 0)>0 and 0<b<a<1:spreads.append(round(100*(a-b),3))
        r.update(hours=len(hourly),tight_hours=sum(x<=3 for x in spreads),median_gap=statistics.median(spreads) if spreads else None,max_gap=max(spreads,default=None))
        r['passes']=bool(r['tight_hours']>=6 and r['gap']<=3 and min(r['yes_size'],r['no_size'])>=10 and r['volume24']>=10000)
 save('bands',rows,list(rows[0]))
if __name__=='__main__':run()
