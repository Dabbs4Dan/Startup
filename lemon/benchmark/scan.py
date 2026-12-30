"""Read-only public discovery. Python 3.9+, curl. Run in an empty output directory."""
import csv, json, subprocess, time, statistics, datetime
from urllib.parse import urlencode
from collections import Counter,defaultdict

def get(path,**params):
    time.sleep(.12)
    url='https://external-api-read.kalshi.com/trade-api/v2/'+path+'?'+urlencode(params)
    return json.loads(subprocess.check_output(['curl','--max-time','45','--retry','3','-fsS',url]))

def save(name,rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def census():
    series={s['ticker']:s for s in get('series')['series']}
    events={}
    cursor=''
    seen=set()
    for page in range(500):
        result=get('events',status='open',limit=200,cursor=cursor)
        for e in result['events']:
            events[e['event_ticker']]=e
        cursor=result.get('cursor')
        if not cursor: break
        if cursor in seen: raise ValueError('Repeated cursor')
        seen.add(cursor)
    print(len(series),len(events),page+1,'more pages',bool(cursor),flush=True)
    if cursor or not events or not series: raise RuntimeError('Incomplete inventory')
    counts=Counter((e.get('category') or series.get(e.get('series_ticker'),{}).get('category') or 'Unknown',e.get('series_ticker','Unknown')) for e in events.values())
    rows=[]
    for (category,ticker),n in counts.most_common():
        s=series.get(ticker,{})
        rows.append(dict(category=category,series=ticker,events=n,title=s.get('title'),frequency=s.get('frequency'),fee=s.get('fee_type'),multiplier=s.get('fee_multiplier'),terms=s.get('contract_terms_url')))
    save('landscape_next',rows)
    import os
    os.replace('landscape_next.csv','landscape.csv')
    return rows

if __name__=='__main__':
    print(datetime.datetime.now(datetime.timezone.utc),flush=True)
    census()
