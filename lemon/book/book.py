"""Public contracts only. Stream compressed pages. Exhaust standard cursors and bound combo work."""
from pathlib import Path
import gzip,json,datetime as dt,time,os,fcntl
from scan import get as request
import subprocess
def get(*args,**kw):
    for delay in (0.65,8,20,60,90):
        time.sleep(delay)
        try:return request(*args,**kw)
        except (subprocess.CalledProcessError,ValueError):
            if delay==90:raise
def now():return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
def grab(kind):
    path=Path(kind+'.jsonl.gz')
    tmp=Path(str(path)+'.part')
    seen=set();cursor='';total=0;start=now()
    with gzip.open(tmp,'wt',compresslevel=2) as f:
        for i in range(1,1001):
            if kind=='events':
                data=get('events',status='open',limit=200,cursor=cursor)
                rows=[[e['event_ticker'],e.get('series_ticker'),e.get('category'),e.get('mutually_exclusive')] for e in data['events']]
            else:
                data=get('markets',status='open',mve_filter=kind,limit=1000,cursor=cursor)
                rows=[[m.get(k) for k in ['ticker','event_ticker','yes_bid_dollars','yes_ask_dollars','yes_bid_size_fp','yes_ask_size_fp','volume_24h_fp','strike_type','floor_strike','cap_strike','close_time','created_time','mve_collection_ticker','market_type','status']] for m in data['markets']]
            total+=len(rows)
            cursor=data.get('cursor','')
            f.write(json.dumps([now(),rows])+'\n')
            if i%10==0:print(kind,i,total,now(),flush=True)
            if not cursor:break
            if cursor in seen:raise RuntimeError('cursor repeated')
            seen.add(cursor)
            if kind=='only' and i>=10:break
    if not total:raise RuntimeError('empty feed')
    if cursor and kind!='only':raise RuntimeError('incomplete standard feed')
    tmp.replace(path)
    result=dict(start=start,end=now(),pages=i,records=total,more=bool(cursor))
    Path(kind+'.json').write_text(json.dumps(result))
    print(kind,result,flush=True)
if __name__=='__main__':
    import sys
    for k in sys.argv[1:] or ['events','exclude','only']:grab(k)
