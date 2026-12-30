"""Run from the folder holding book.py's exclude.jsonl.gz. Public data only."""
from scan import get
import json,csv,gzip,statistics as st,collections as co,time,datetime as dt
from pathlib import Path
groups=co.defaultdict(list)
series='KXAAAGASD KXAAAGASW KXAAAGASM KXDIESELD KXDIESELW KXDIESELMON KXYTVIEWSW KXYTVIEWSHIGH KXNBAGAME KXNFLGAME KXNCAAMBGAME'.split()
for line in gzip.open('exclude.jsonl.gz','rt'):
 stamp,ms=json.loads(line)
 for m in ms:
    if m[0].split('-')[0] in series:groups[m[1]].append(m)
selected=[]
for e,ms in groups.items():
    valid=[m for m in ms if 0<float(m[2] or 0)<float(m[3] or 0)<1 and min(float(m[4] or 0),float(m[5] or 0))>0]
    if valid:selected.append(max(valid,key=lambda m:(float(m[6] or 0),m[0])))
end=int(dt.datetime.fromisoformat(stamp).timestamp())//3600*3600
candles={}
for i in range(0,len(selected),40):
 f=Path('batch%d.json'%i)
 if not f.exists():
    time.sleep(.65)
    d=get('markets/candlesticks',market_tickers=','.join(m[0] for m in selected[i:i+40]),start_ts=end-86400,end_ts=end,period_interval=60)
    f.write_text(json.dumps(d))
 for item in json.loads(f.read_text())['markets']:
    candles[item['market_ticker']]=item['candlesticks']
print(len(groups),len(selected),len(candles),end)
details=[]
for m in selected:
 c=[x for x in candles.get(m[0],[]) if end-86400<x['end_period_ts']<=end]
 b,a,x,y,v=map(float,m[2:7])
 active=[t for t in c if float(t.get('volume_fp') or 0)>0]
 def tight(t):
    bid,ask=[float(t.get(k,{}).get('close_dollars') or 0) for k in ['yes_bid','yes_ask']]
    return 0<bid<ask<1 and round(ask-bid,6)<=.03
 details.append(dict(series=m[0].split('-')[0],event=m[1],ticker=m[0],volume24=v,spread=round(100*(a-b),3),min_size=min(x,y),hours=len(c),traded=len(active),traded_tight=sum(map(tight,active))))
out=[]
for s in series:
 z=[r for r in details if r['series']==s]
 n=sum(e.split('-')[0]==s for e in groups)
 if not z:continue
 med=lambda k:st.median(r[k] for r in z)
 out.append(dict(series=s,events=n,quoted=len(z),median_volume=med('volume24'),median_spread=med('spread'),median_min_size=med('min_size'),median_hours=med('hours'),median_traded=med('traded'),median_active_tight=med('traded_tight'),passes=sum(r['traded_tight']>=6 and r['min_size']>=10 and r['spread']<=3 for r in z)))
for name,rows in [('liquidity',out),('liquidity_events',details)]:
 with open(name+'.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
