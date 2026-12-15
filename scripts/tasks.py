"""Pre-optimization case selection. No search results or holdout inputs."""
from common import *
def getgeo(i):return read(W/'geometry'/(i+'.json'))
def eligible(f,o):
    return (f['kind']=='fp' and re.fullmatch('[RCLD][0-9]+',f['ref']) and
        not f['locked'] and not f['group'] and f['layer'] in ['F.Cu','B.Cu'] and
        len(f['pads'])==2 and all(o[p]['smd'] and not o[p]['locked'] and o[p]['net'] for p in f['pads']) and
        f['court'][f['layer'][0]] and not f['court']['B' if f['layer']=='F.Cu' else 'F'])
def candidates(i):
    g=getgeo(i);o=g['objects']
    if not g['valid']:return []
    x=[]
    for n,v in enumerate(report(i)['violations']):
        if v['type']!='courtyards_overlap' or len(v['items'])!=2:continue
        for a,b in itertools.permutations(v['items']):
            u,w=a['uuid'],b['uuid']
            if u not in o or w not in o:continue
            f=o[u]
            if eligible(f,o) and o[w]['court'][f['layer'][0]]:
                x.append(dict(id=i,index=n,uid=u,neighbor=w,ref=f['ref'],other=o[w]['ref'],key=sha((i+u+w).encode())))
    return sorted(x,key=lambda a:a['key'])
if __name__=='__main__':
    todo=[];allrows=[]
    for i in dev():
        if not (E/'original'/(i+'.json')).exists() or not (W/'geometry'/(i+'.json')).exists():continue
        rows=candidates(i)
        if rows:
            allrows+=rows;todo+=rows[:1]
            print(i,len(rows),rows[0]['ref'],rows[0]['other'])
    if 'freeze' in sys.argv:
        assert all((E/'original'/(i+'.json')).exists() for i in dev())
        assert all((W/'geometry'/(i+'.json')).exists() for i in dev() if any(v['type']=='courtyards_overlap' for v in report(i)['violations']))
        table(E/'eligible.csv',allrows);table(E/'tasks.csv',todo)
