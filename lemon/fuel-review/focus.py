"""Reproduce this look-back using the legacy research-period file only. Standard library, Python 3.9+."""
import csv, gzip, datetime as dt, collections as co, hashlib, statistics as st, math, sys
from pathlib import Path
src=Path(sys.argv[1])
if hashlib.sha256(src.read_bytes()).hexdigest()!='a45251fb856f908f3908f1fb5c8c41c8aae7ebea956a72aa1ebdf192601ab3cd':raise ValueError('Expected the research file pinned in the README')
with gzip.open(src,'rt') as f: raw=list(csv.DictReader(f))
assert max(r['settle_date'] for r in raw)=='2026-11-27'
start='2026-08-03'
def ask(r):return round(100*float(r[r['fav_side']+'_ask']))
def run(rule,q=25,extra=1,first=start):
    pool=co.defaultdict(list)
    for r in raw:
        m=r['market'];date=r['settle_date']
        if r['snapshot'] not in ('6pm','10pm') or date<first or r['days_left']!='1' or not 0<float(r['spread'])<=.03 or float(r['volume'])<=0:continue
        assert (dt.date.fromisoformat(date)-dt.date.fromisoformat(r['snapshot_date'])).days==1
        if rule=='reference':
            if r['snapshot']!='6pm' or int(r['line_rank'])!=1:continue
        elif rule=='leads':
            if not ((m=='gas daily' and r['snapshot']=='10pm' and r['fav_side']=='no') or (m=='diesel daily' and r['snapshot']=='6pm' and 75<=ask(r)<=90)):continue
        else:raise ValueError(rule)
        pool[r['event']].append(r)
    trades=[]
    for e,g in pool.items():
        r=min(g,key=lambda x:int(x['line_rank']))
        price=ask(r)
        assert abs(100*float(r[r['fav_side']+'_ask'])-price)<.00001 and price<100
        fee=(7*q*price*(100-price)+9999)//10000
        cost=price*q+fee+extra*q
        win=int(r['fav_won'])
        assert win==int((r['fav_side']=='yes')==bool(float(r['settled_yes'])))
        trades.append(dict(rule=rule,market=r['market'],event=e,signal_time_ET=r['snapshot_et'],settle=r['settle_date'],rank=r['line_rank'],threshold=r['strike'],side=r['fav_side'],ask_cents=price,spread_cents=round(100*float(r['spread'])),contracts=q,fee_cents=fee,extra_cost_cents=extra*q,win=win,cost_cents=cost,net_cents=100*q*win-cost))
    return sorted(trades,key=lambda t:t['signal_time_ET'])
def summary(trades):
    days=co.Counter();risk=co.Counter();months=co.Counter();weeks=co.Counter()
    for r in trades:
        d=r['settle']
        days[d]+=r['net_cents'];months[d[:7]]+=r['net_cents'];risk[d]+=r['cost_cents']
    hi=bal=dd=0
    for d,z in sorted(days.items()):
        bal+=z;hi=max(bal,hi);dd=max(dd,hi-bal)
    n=len(trades);wins=sum(t['win'] for t in trades)
    print('positions, wins, dates, net, worst day, daily decline, max group cost, avg cost per contract',n,wins,len(days),bal/100,min(days.values())/100,dd/100,max(risk.values())/100,round(sum(risk.values())/(25*n),2))
    print('month totals',{k:v/100 for k,v in months.items()})
    for s in sorted(set(r['market'] for r in trades)):
        group=[r for r in trades if r['market']==s]
        print(s,len(group),sum(t['win'] for t in group),sum(t['net_cents'] for t in group)/100)
    for r in trades:
        weeks[dt.date.fromisoformat(r['settle']).isocalendar()[:2]]+=r['net_cents']-bal/n
    w=len(weeks)
    print('week clustered 2SE cents',round(2*math.sqrt((w/(w-1))*sum(v*v for v in weeks.values()))/(n*25),2))
    print('1c, 2c more, three fewer wins',(bal-25*n)/100,(bal-50*n)/100,(bal-7500)/100)
if __name__=='__main__':
    trades=[]
    for rule in ['reference','leads']:
        group=run(rule)
        print(rule);summary(group)
        trades+=group
    with open('fuel-replay.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=trades[0].keys());writer.writeheader();writer.writerows(trades)
