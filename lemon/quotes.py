"""Bounded snapshot, one page per series. Never accesses accounts."""
from scan import get,save,statistics,datetime
import sys
rows=[]
for series in sys.argv[1:] or 'KXHIGHNY KXHIGHCHI KXLOWNY KXBTC KXBTC15M KXETH15M KXINX KXNBAGAME KXNFLGAME KXCPI KXWTI'.split():
    data=get('markets',series_ticker=series,status='open',limit=200)
    markets=data['markets']
    pairs=[]
    for m in markets:
        bid,ask,bs,az,vol=[float(m.get(k) or 0) for k in ('yes_bid_dollars','yes_ask_dollars','yes_bid_size_fp','yes_ask_size_fp','volume_24h_fp')]
        if 0<bid<ask<1 and min(bs,az)>0:
            pairs.append((round(100*(ask-bid),4),min(bs,az),vol,m['event_ticker']))
    eligible=[e for s,d,v,e in pairs if s<=3 and d>=10 and v>0]
    rows.append(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),series=series,markets=len(markets),more=bool(data.get('cursor')),events=len(set(m['event_ticker'] for m in markets)),two_sided=len(pairs),median_cents=statistics.median(p[0] for p in pairs) if pairs else None,eligible=len(eligible),eligible_events=len(set(eligible))))
    save('quotes',rows)
