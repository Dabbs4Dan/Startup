import csv,statistics as st,json,collections as co,datetime as dt
rows=list(csv.DictReader(open('youtube.csv')))
assert len(set((r['artist'],r['end']) for r in rows))==len(rows)
z=[r for r in rows if r['status']=='scored']
print('artists',len(set(r['artist'] for r in z)))
for r in z:
 t=dt.datetime.fromisoformat(r['time'])
 c=next(c for c in json.load(open('candles/'+r['ticker']+'.json'))['candlesticks'] if c['end_period_ts']==t.timestamp())
 r['volume']=float(c.get('volume_fp',0))
 r['spread']=round(100*(float(r['ask'])-float(r['bid'])),4)
 r['mid']=(float(r['ask'])+float(r['bid']))/2
 r['win']=int(r['result']=='yes')
 r['adv']=abs(float(r['p'])-r['mid'])
 if r['side']:
  assert r['adv']>.02+r['spread']/200-1e-8
  assert abs(float(r['net_cents'])-(100*(r['win']-r['mid'])*(1 if r['side']=='yes' else -1)-2-r['spread']/2))<1e-5
trades=[r for r in z if r['side']]
for group in [z,trades]:
 if not group:continue
 print(len(group),'hour volume positive',sum(r['volume']>0 for r in group),'spreads <=3',sum(r['spread']<=3 for r in group),'wins',sum(r['side']==r['result'] for r in group))
if trades:
 print('sum spread half',sum(r['spread'] for r in trades)/2,'total net',sum(float(r['net_cents']) for r in trades))
 print(trades[0])
print([r for r in z if r['artist']=='TAY'][:1])
