"""Recheck pilot outputs from the archived input fields without a network connection."""
import json,gzip,csv,statistics as st
from collections import defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo
clock=ZoneInfo('America/New_York')
rows=list(csv.DictReader(open('pilot.csv')))
assert len(set(r['event'] for r in rows))==len(rows)==262
for series in ('KXNBAGAME','KXNFLGAME'):
    markets=json.load(gzip.open(series+'.json.gz'))['markets']
    games=defaultdict(dict)
    for m in markets:games[m['event_ticker']][m['ticker']]=m
    gains=[]
    for r in rows:
        if r['series']!=series:continue
        ms=games[r['event']]
        assert min(ms)==r['ticker']
        if r['status']!='pass':continue
        b,a=float(r['bid']),float(r['ask'])
        assert 0<b<a<100 and a-b<=3.00001 and float(r['volume'])>0
        side='yes' if b+a>100 else 'no'
        assert b+a!=100 and r['side'].lower()==side
        win=ms[r['ticker']]['result']==side
        cost=a if side=='yes' else 100-b
        gain=100*win-cost-2
        assert abs(gain-float(r['net']))<1e-6
        gains.append(gain)
    print(series,len(gains),'avg',round(st.mean(gains),3),'standard deviation',round(st.stdev(gains),2),'n for approximate +/- 2c precision if independent',round((1.96*st.stdev(gains)/2)**2))
