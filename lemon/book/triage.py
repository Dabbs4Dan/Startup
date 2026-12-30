"""Account for the full standard market feed and a separate bounded combo feed."""
import csv,gzip,json,collections,os,re
from pathlib import Path
from collections import defaultdict,Counter

def read(k):
    with gzip.open(k+'.jsonl.gz','rt') as f:
        for l in f:
            stamp,rows=json.loads(l)
            for r in rows:yield stamp,r

def save(name,rows,keys):
    with open(name+'.tmp','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys)
        w.writeheader();w.writerows(rows)
    os.replace(name+'.tmp',name+'.csv')

def classify(row):
    b,a,x,y,v=[float(z or 0) for z in row[2:7]]
    two=0<b<a<1 and min(x,y)>0
    if not two:return 'active_one_sided_or_invalid' if v>0 else 'no_usable_book'
    if v<=0:return 'quoted_no_volume'
    if round(a-b,6)>.03:return 'wide_active'
    if min(x,y)<10:return 'thin_active'
    return 'tight_active'

def main():
    feeds={k:json.loads(Path(k+'.json').read_text()) for k in ['events','exclude','only']}
    if feeds['events']['more'] or feeds['exclude']['more']:raise ValueError('partial standard feed')
    events={r[0]:r[1:] for t,r in read('events')}
    book=defaultdict(dict)
    seen=set()
    counts=Counter()
    for t,r in read('exclude'):
        if r[12]:raise ValueError('unexpected combo')
        if r[0] in seen:continue
        seen.add(r[0])
        book[r[1]][r[0]]=(t,r)
        counts[classify(r)]+=1
    combos=Counter();cc=Counter();cseen=set()
    for t,r in read('only'):
        if r[0] in cseen:continue
        cseen.add(r[0]);combos[r[12]]+=1;cc[classify(r)]+=1
    stats=defaultdict(Counter);gaps=[];flags=[];eventrows=[]
    for e in sorted(set(events)|set(book)):
        s,category,exclusive=events.get(e,('unmatched','unmatched',None))
        key=(category or 'unknown',s or 'unknown')
        ctr=stats[key]
        ctr['events']+=1
        if e not in events or e not in book:gaps.append(dict(event=e,reason='missing event metadata' if e not in events else 'no open contracts returned'))
        group=list(book.get(e,{}).values())
        cs=Counter(classify(r) for _,r in group)
        active=[r for _,r in group if float(r[6] or 0)>0]
        two=[r for _,r in group if classify(r) in ('tight_active','wide_active','thin_active','quoted_no_volume')]
        if group:ctr['covered']+=1
        ctr['contracts']+=len(group)
        ctr.update(cs)
        ctr['active_events']+=bool(active)
        ctr['tight_events']+=bool(cs['tight_active'])
        ctr['wide_events']+=bool(cs['wide_active'])
        ctr['two_sided_events']+=bool(two)
        ctr['multi_events']+=len(group)>1
        ctr['exclusive_multi']+=bool(exclusive and len(group)>1)
        eventrows.append(dict(event=e,series=s,category=category,contracts=len(group),active=len(active),two_sided=len(two),tight=cs['tight_active'],wide=cs['wide_active'],exclusive=exclusive))
        if exclusive and len(group)>1 and len(two)==len(group):
            bids=sum(float(r[2]) for r in two)
            asks=sum(float(r[3]) for r in two)
            if bids>1.000001:
                flags.append(dict(event=e,screen='exclusive basket review',first=len(group),second='',gap_cents=round(100*(bids-1),3)))
        ladders=defaultdict(list)
        for r in two:
            if r[7] in ('greater','greater_or_equal') and r[8]!=None:
                suffix=r[0][len(e)+1:]
                if re.fullmatch(r'[TB]?-?[0-9]+(?:[.][0-9]+)?',suffix):
                    ladders[r[7],r[10],suffix[:1] if suffix[:1] in ('T','B') else ''].append((float(r[8]),r))
        for ladder in ladders.values():
            ladder.sort(key=lambda z:z[0])
            for (lo,l),(hi,h) in zip(ladder,ladder[1:]):
                if lo>=hi:continue
                ctr['adjacent_comparisons']+=1
                gap=float(h[2])-float(l[3])
                if gap>0:
                    flags.append(dict(event=e,screen='strike order review',first=l[0],second=h[0],gap_cents=round(gap*100,3)))
    fields='events covered contracts active_events tight_events wide_events two_sided_events multi_events exclusive_multi adjacent_comparisons tight_active thin_active wide_active quoted_no_volume active_one_sided_or_invalid no_usable_book'.split()
    series=[dict(category=k[0],series=k[1],**{f:v[f] for f in fields}) for k,v in stats.items()]
    series.sort(key=lambda r:-r['tight_events'])
    save('series',series,list(series[0]))
    save('event_audit',eventrows,list(eventrows[0]))
    save('gaps',gaps,['event','reason'])
    save('flags',flags,['event','screen','first','second','gap_cents'])
    cats=defaultdict(Counter)
    for r in series:
        cats[r['category']].update({k:r[k] for k in fields})
    save('categories',[dict(category=c,**v) for c,v in sorted(cats.items())],['category']+fields)
    assert sum(counts.values())==sum(r['contracts'] for r in series)==len(seen)
    summary=dict(feeds=feeds,standard_contracts=len(seen),duplicates=feeds['exclude']['records']-len(seen),events_listed=len(events),events_with_contracts=len(book),matched=len(set(events)&set(book)),series_listed=len(set(r[0] for r in events.values())),gaps=Counter(r['reason'] for r in gaps),status=counts,totals={f:sum(v[f] for v in stats.values()) for f in fields},flags=Counter(r['screen'] for r in flags),combos_sampled=len(cseen),combo_collections=len(combos),combo_status=cc)
    Path('coverage.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary))
if __name__=='__main__':main()
