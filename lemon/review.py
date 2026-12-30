"""Read a rolling day of scans. Pass the data directory as argument."""
import sys,time,json,datetime
from pathlib import Path
from collections import defaultdict,Counter
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Library/Application Support/Lemon Labz'
runs=[json.loads(p.read_text()) for p in sorted((root/'runs').glob('*.json')) if time.time()-p.stat().st_mtime<86400]
if not runs:sys.exit('No scan within 24 hours')
last=runs[-1]
print({k:v for k,v in last.items() if k!='rows'})
print('Scans',len(runs),'errors',sum(len(r['errors']) for r in runs))
history=defaultdict(list)
for run in runs:
    for row in run['rows']:history[row['series']].append(row)
scores=[]
for s,rows in history.items():
    ids=Counter(e for r in rows for e in r['event_ids'])
    repeated=sum(n>=3 for n in ids.values())
    scores.append((repeated,len(ids),len(rows),s,rows[-1]['category'],rows[-1]['median_cents'],sum(r['more'] for r in rows)))
print('Events passing 3+ times | distinct passing | observations | series | category | latest median spread (cents) | truncated pages')
for row in sorted(scores,reverse=True)[:20]: print(*row,sep=' | ')
