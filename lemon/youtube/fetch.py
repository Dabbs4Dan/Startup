import json,time
from scan import get
for s in ['KXYTVIEWSHIGH','KXYTVIEWSW']:
 for k,p,params in [('meta','series/'+s,{}),('open','markets',dict(status='open')),('recent','markets',dict(status='settled')),('archive','historical/markets',{})]:
    if k!='meta':params.update(series_ticker=s,limit=1000)
    rows=[]
    for i in range(6):
        time.sleep(.6)
        x=get(p,**params)
        rows+=x.get('markets',[x.get('series')])
        if not x.get('cursor'):break
        params['cursor']=x['cursor']
    print(s,k,len(rows),bool(x.get('cursor')),flush=True)
    json.dump(rows,open(s+k+'.json','w'))
