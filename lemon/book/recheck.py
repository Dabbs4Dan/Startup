"""Refresh event-level top quotes for diagnostic flags. No trading or account endpoints."""
import csv
from book import get,now
from triage import save
out=[]
for row in csv.DictReader(open('flags.csv')):
    if row['screen']!='exclusive basket review':continue
    e=row['event']
    d=get('markets',event_ticker=e)
    ms=[m for m in d['markets'] if m['status']=='active']
    bids=[float(m.get('yes_bid_dollars') or 0) for m in ms]
    sizes=[float(m.get('yes_bid_size_fp') or 0) for m in ms]
    same=len(ms)==int(row['first']) and not d.get('cursor')
    gap=round((sum(bids)-1)*100,4)
    out.append(dict(event=e,utc=now(),initial_gap_cents=row['gap_cents'],active=len(ms),same_count=same,minimum_bid_size=min(sizes,default=0),fresh_gap_cents=gap,positive_with_size=same and gap>0 and min(sizes,default=0)>0 and min(bids,default=0)>0,after_2c_per_leg=round(gap-2*len(ms),4)))
    save('recheck',out,list(out[0]))
print(len(out),sum(r['positive_with_size'] for r in out),sum(r['positive_with_size'] and r['after_2c_per_leg']>0 for r in out))
