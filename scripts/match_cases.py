"""Rematch the archived adjudications to fresh KiCad reports. Never relabel by index alone."""
from common import *
old=Path(sys.argv[1]);mapped=[];log=[]
def key(v,semantic=False):
    return v['type'],sorted((a['description'],a['pos']['x'],a['pos']['y']) if semantic else a['uuid'] for a in v['items'])
for r in load(old/'evidence/selection.csv'):
    i=r['id'];assert i in dev()
    z=read(old/'evidence/cases'/('%03d.json'%int(r['no'])))['marker']
    vs=report(i)['violations']
    hit=[]
    for method in (0,1):
        hit=[n for n,v in enumerate(vs) if key(z,method)==key(v,method) and v['description']==z['description']]
        if len(hit)==1:break
    log.append(dict(no=r['no'],id=i,key='semantic' if method else 'UUID',candidates=len(hit),index=hit[0] if len(hit)==1 else ''))
    if len(hit)==1:mapped.append({**r,'index':hit[0]})
table(E/'rematch.csv',log)
if old.resolve()!=root.resolve():table(E/'selection.csv',mapped)
print('Unique marker matches',len(mapped),'of',len(log))
