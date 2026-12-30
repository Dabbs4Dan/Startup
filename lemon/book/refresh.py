"""Run the standard book six-hourly and continue a rolling combo cursor every 15 min."""
import os,json,fcntl,time
from pathlib import Path
from collections import Counter
from book import grab,get,now
from triage import main,classify

def save(name,data):
    temp=Path(name+'.tmp')
    temp.write_text(json.dumps(data,indent=2))
    temp.replace(name)

def combo():
    path=Path('combo_progress.json')
    state=json.loads(path.read_text()) if path.exists() else {}
    if state.get('complete'):
        if time.time()-state['last']<21600:return
        save('previous_combo.json',state)
        state={}
    if not state:state=dict(start=now(),cursor='',pages=0,rows=0,classes={},collections={})
    for i in range(20):
        result=get('markets',status='open',mve_filter='only',limit=1000,cursor=state['cursor'])
        cursor=result.get('cursor') or ''
        if cursor and cursor==state['cursor']:raise ValueError('Combo cursor repeated')
        classes=Counter(state['classes']);groups=Counter(state['collections'])
        for m in result['markets']:
            groups[m.get('mve_collection_ticker') or 'unknown']+=1
            classes[classify([m.get(k) for k in ('ticker','event_ticker','yes_bid_dollars','yes_ask_dollars','yes_bid_size_fp','yes_ask_size_fp','volume_24h_fp')])]+=1
        state.update(end=now(),last=time.time(),cursor=cursor,pages=state['pages']+1,rows=state['rows']+len(result['markets']),classes=classes,collections=groups,complete=not cursor)
        save('combo_progress.json',state)
        if not cursor:break
    print('Combination rows, complete',state['rows'],state['complete'],flush=True)

if __name__=='__main__':
    lock=open('refresh.lock','w')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    report=Path('coverage.json')
    if not report.exists() or time.time()-report.stat().st_mtime>=21600:
        for kind in ['events','exclude','only']:grab(kind)
        main()
    combo()
    bands=Path('bands.csv')
    if not bands.exists() or bands.stat().st_mtime<report.stat().st_mtime:
        from bands import run
        run()
