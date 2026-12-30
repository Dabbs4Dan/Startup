"""Run from an empty folder. Requires Python 3.9+, curl and scan.py."""
from scan import get
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
import csv,json,statistics,math,time
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
ny=ZoneInfo('America/New_York')
def sample(item):
    e,ms=item
    m=min(ms,key=lambda x:x['ticker'])
    s,d=e.split('-')[:2]
    day=datetime.strptime(d[:7],'%y%b%d').replace(hour=6,tzinfo=ny)
    ts=int(day.timestamp())
    r=dict(series=s,event=e,day=day.date().isoformat(),ticker=m['ticker'],status='nonbinary',bid='',ask='',volume='',side='',cost='',win='',gross='',net='')
    if len(ms)!=2 or sorted(x['result'] for x in ms)!=['no','yes']:return r
    if datetime.fromisoformat(m['open_time'][:19]+'+00:00')>day:
        r['status']='not open';return r
    file=Path('cache')/(m['ticker']+'.json')
    if not file.exists():
        for delay in (0.55,10,30,60):
            time.sleep(delay)
            try:
                data=get('historical/markets/'+m['ticker']+'/candlesticks',start_ts=ts-3600,end_ts=ts,period_interval=60)
                break
            except Exception:
                if delay==60:raise
        file.write_text(json.dumps(data))
    candles=[c for c in json.loads(file.read_text())['candlesticks'] if c['end_period_ts']==ts]
    r['status']='missing'
    if len(candles)!=1:return r
    c=candles[0]
    if not all(c.get(k,{}).get('close') for k in ['yes_ask','yes_bid']):return r
    b,a=[round(float(c[k]['close'])*100,4) for k in ['yes_bid','yes_ask']]
    r.update(bid=b,ask=a,volume=float(c.get('volume') or 0))
    if not 0<b<a<100:r['status']='invalid'
    elif round(a-b,4)>3:r['status']='wide'
    elif not r['volume']:r['status']='inactive'
    elif round(a+b,4)==100:r['status']='even'
    else:
        yes=a+b>100
        cost=a if yes else 100-b
        win=int(m['result']==('yes' if yes else 'no'))
        r.update(status='pass',side='YES' if yes else 'NO',cost=cost,win=win,gross=100*win-cost,net=100*win-cost-2)
    return r

Path('cache').mkdir(exist_ok=True)
allrows=[]
for series in ['KXNBAGAME','KXNFLGAME']:
    f=Path(series+'.json')
    if not f.exists():f.write_text(json.dumps(get('historical/markets',series_ticker=series,limit=1000)))
    games=defaultdict(list)
    dates=[]
    for m in json.loads(f.read_text())['markets']:
        e=m['event_ticker']
        d=datetime.strptime(e.split('-')[1][:7],'%y%b%d').date().isoformat()
        dates.append(d)
        if '2026-10-25'<=d<='2026-11-21':games[e].append(m)
    assert min(dates)<'2026-10-25' and max(dates)>'2026-11-21'
    print(series,len(games),flush=True)
    with ThreadPoolExecutor(1) as pool:rows=list(pool.map(sample,games.items()))
    allrows+=rows
    good=[r for r in rows if r['status']=='pass']
    print(Counter(r['status'] for r in rows))
    if good:
        n=len(good)
        daily=defaultdict(float)
        avg=statistics.mean(r['net'] for r in good)
        for r in good:daily[r['day']]+=r['net']-avg
        k=len(daily)
        print('n, days, wins',n,k,sum(r['win'] for r in good),'mean cost gross net',*[round(statistics.mean(r[x] for r in good),3) for x in ('cost','gross','net')])
        if k>1:print('approx 2SE clustered by game date',round(2*math.sqrt(k/(k-1)*sum(x*x for x in daily.values()))/n,3))
with open('pilot.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(allrows[0]))
    w.writeheader();w.writerows(allrows)
