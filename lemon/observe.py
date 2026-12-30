"""Public GET only. Run in the data directory, with scan.py alongside this script."""
import csv, gzip, json, os, time, fcntl, statistics, datetime as dt
from pathlib import Path
from collections import defaultdict
from scan import get,census

anchors='KXAAAGASD KXAAAGASW KXAAAGASM KXDIESELD KXDIESELW KXDIESELMON KXYTVIEWSW KXYTVIEWSHIGH KXHIGHNY KXHIGHCHI KXBTC KXBTC15M KXETH15M KXNBAGAME KXNFLGAME KXCPI KXWTI'.split()

def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')

def write(path,data):
    tmp=Path(str(path)+'.tmp')
    tmp.write_text(json.dumps(data,indent=1))
    tmp.replace(path)

def point(m):
    b,a,x,y,v=[float(m.get(k) or 0) for k in ('yes_bid_dollars','yes_ask_dollars','yes_bid_size_fp','yes_ask_size_fp','volume_24h_fp')]
    spread=round((a-b)*100,4) if 0<b<a<1 and min(x,y)>0 else None
    return dict(event=m['event_ticker'],ticker=m['ticker'],bid=b,ask=a,bid_size=x,ask_size=y,volume24=v,
                close=m.get('close_time'),created=m.get('created_time'),spread=spread,
                usable=spread is not None and spread<=3 and min(x,y)>=10 and v>0)

def summary(series,meta,points,more):
    valid=[p for p in points if p['spread'] is not None]
    usable=[p for p in valid if p['usable']]
    events=sorted(set(p['event'] for p in usable))
    return dict(series=series,category=meta.get('category'),family=meta.get('title'),frequency=meta.get('frequency'),
                utc=utc(),contracts=len(points),events=len(set(p['event'] for p in points)),more=bool(more),
                two_sided=len(valid),median_cents=statistics.median(p['spread'] for p in valid) if valid else None,
                usable=len(usable),usable_events=len(events),event_ids=events,
                fee=meta.get('fee'),terms_linked=bool(meta.get('terms')))

def run():
    lock=open('observe.lock','w')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    start=utc()
    stamp=start[:19].replace(':','')
    folder=Path('runs')
    folder.mkdir(exist_ok=True)
    inv=Path('landscape.csv')
    errors={}
    if not inv.exists() or time.time()-inv.stat().st_mtime>=21600:
        try:
            census()
        except Exception as exc:
            errors['inventory']=type(exc).__name__
            if not inv.exists(): raise
    rows=list(csv.DictReader(inv.open()))
    meta={r['series']:r for r in rows}
    prev=json.loads(Path('latest.json').read_text()) if Path('latest.json').exists() else {}
    last=prev.get('last_seen',{})
    groups=defaultdict(list)
    for s,r in meta.items(): groups[r['category']].append(s)
    selected=dict.fromkeys(anchors)
    for cat,series in sorted(groups.items()):
        selected[series[0]]=None
        for s in sorted(series,key=lambda s:(last.get(s,''),s))[:4]:selected[s]=None
    stats=[]
    path=folder/(stamp+'.jsonl.gz')
    with gzip.open(str(path)+'.tmp','wt') as out:
        for s in selected:
            try:
                data=get('markets',series_ticker=s,status='open',limit=1000 if s in anchors else 200)
                points=[point(m) for m in data['markets']]
                row=summary(s,meta.get(s,{}),points,data.get('cursor'))
            except (KeyError,ValueError,TypeError,RuntimeError,OSError) as exc:
                errors[s]=type(exc).__name__
                continue
            except Exception as exc:
                errors[s]=type(exc).__name__
                continue
            out.write(json.dumps(dict(summary=row,quotes=points))+'\n')
            stats.append(row)
            last[s]=start
    os.replace(str(path)+'.tmp',path)
    result=dict(start=start,end=utc(),inventory_utc=dt.datetime.fromtimestamp(inv.stat().st_mtime,dt.timezone.utc).isoformat(),
                universe=len(meta),open_events=sum(int(r['events']) for r in rows),categories=len(groups),
                errors=errors,requested=len(selected),sampled=len(stats),contracts=sum(r['contracts'] for r in stats),
                usable=sum(r['usable'] for r in stats),usable_events=len({e for r in stats for e in r['event_ids']}),
                truncated=sum(r['more'] for r in stats),visited=len(set(last)&set(meta)),rows=sorted(stats,key=lambda r:-r['usable_events']))
    write(folder/(stamp+'.json'),result)
    print({k:v for k,v in result.items() if k!='rows'},flush=True)
    if not stats or not result['contracts']:raise RuntimeError('No market coverage')
    write('latest.json',dict(result,last_seen={s:t for s,t in last.items() if s in meta}))
    for p in folder.glob('20*.json*'):
        if time.time()-p.stat().st_mtime>86400*45:p.unlink()

if __name__=='__main__':run()
