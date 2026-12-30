"""Run after fetch.py. Cache public price snapshots for reproducible checks."""
import json,csv,datetime as dt,statistics as st,time,collections as co
from pathlib import Path
from zoneinfo import ZoneInfo
from scan import get
s='KXYTVIEWSW'
def date(v):return dt.datetime.fromisoformat(v[:19]+'+00:00')
events=co.defaultdict(list)
for m in {m['ticker']:m for k in ['archive','recent'] for m in json.load(open(s+k+'.json'))}.values():
    code=m['event_ticker'].split('-')[1]
    events[code[:-7],dt.datetime.strptime(code[-7:],'%y%b%d').date()].append(m)
rows=[]
Path('candles').mkdir(exist_ok=True)
for (artist,end),group in sorted(events.items()):
    if end not in [dt.date(2026,12,d) for d in (6,13,20,27)]:continue
    at=dt.datetime.combine(end-dt.timedelta(days=5),dt.time(18),ZoneInfo('America/New_York'))
    available=sorted((m for m in group if date(m['open_time'])<=at<date(m['close_time'])),key=lambda x:x['floor_strike'])
    r=dict(artist=artist,end=str(end),time=at.isoformat(),status='no open strike',ticker='',strike='',hits='',weeks='',p='',bid='',ask='',result='',side='',net_cents='')
    rows.append(r)
    if not available:continue
    m=available[(len(available)-1)//2];t=m['ticker'];k=m['floor_strike']
    y=[]
    for i in range(1,9):
        past=[x for x in events.get((artist,end-dt.timedelta(days=7*i)),[]) if x.get('settlement_ts') and date(x['settlement_ts'])<at]
        high=any(x['result']=='yes' and x['floor_strike']>=k for x in past)
        low=any(x['result']=='no' and x['floor_strike']<=k for x in past)
        if high!=low:y.append(int(high))
    r.update(ticker=t,strike=k,hits=sum(y),weeks=len(y),result=m['result'])
    if m['result'] not in ('yes','no'):r['status']='nonbinary';continue
    ts=int(at.timestamp())
    f=Path('candles')/(t+'.json')
    if not f.exists():
        for delay in (.65,8,30):
            time.sleep(delay)
            try:
                a=get('series/'+s+'/markets/'+t+'/candlesticks',start_ts=ts-3600,end_ts=ts,period_interval=60)
                f.write_text(json.dumps(a));break
            except Exception:
                if delay==30:raise
    candles=[x for x in json.loads(f.read_text())['candlesticks'] if x['end_period_ts']==ts]
    if not candles:r['status']='missing candle';continue
    def quote(key):
        q=candles[0][key]
        return float(q.get('close_dollars') or q.get('close') or 0)
    b,a=quote('yes_bid'),quote('yes_ask')
    r.update(bid=b,ask=a)
    if not 0<b<a<1:r['status']='invalid quote';continue
    if len(y)<4:r['status']='short history';continue
    p=(1+sum(y))/(2+len(y))
    side='yes' if p>a+.02000001 else 'no' if p<b-.02000001 else ''
    r.update(status='scored',p=p,side=side)
    if side:r['net_cents']=round(100*(int(side==m['result'])-(a if side=='yes' else 1-b))-2,4)
with open('youtube.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(co.Counter(r['status'] for r in rows))
sc=[r for r in rows if r['status']=='scored']
for key in ['all']+sorted(set(x['end'] for x in sc)):
    z=[x for x in sc if key=='all' or x['end']==key]
    if not z:continue
    print(key,len(z),*[round(st.mean(((x['result']=='yes')-p(x))**2 for x in z),4) for p in (lambda x:x['p'],lambda x:(x['bid']+x['ask'])/2)],'trades',sum(bool(x['side']) for x in z),'net cents',sum(x['net_cents'] or 0 for x in z),'spread median',st.median(round(100*(x['ask']-x['bid']),3) for x in z))
