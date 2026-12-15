from common import *
import replay
def sig(d):
    return co.Counter((v['type'],v['description'],tuple(sorted(a['uuid'] for a in v['items']))) for v in d['violations'])
rows=[]
for n in range(1,4):
    replay.mode='repeat'+str(n)
    for i in dev():
        if not (E/'original'/(i+'.json')).exists():continue
        x=report(i)
        if (len(x['violations']),len(x['unconnected_items']))==(M[i]['ref_drv'],0):continue
        r=replay.one(i);y=report(i,replay.mode)
        a,b=map(sig,(x,y))
        row=dict(id=i,reported=M[i]['ref_drv'],initial=a.total(),repeat=n,errors=b.total(),opens=len(y['unconnected_items']),lost=dict(co.Counter(t[0] for t in (a-b).elements())),gained=dict(co.Counter(t[0] for t in (b-a).elements())))
        print(row,flush=True);rows.append(row)
if rows:table(E/'repeats.csv',rows)
