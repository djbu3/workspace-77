"""Archive secondary runs. Keep original and repeated-reference counts separate."""
from env0b import *
from predicates import certificate,key
from analyze import components,closest
import lzma,json
t=tasks[13];i=t['id']
assert i=='ziteh__moco__moco-sc1'
pts=[(x,y) for (board,x,y),s in certificate().items() if i==board and not s['flags']]
assert len(pts)==75
data=out/'data'
def probe_issues(ref,move):
    return [k[1] for k in (j.issue(move)-j.issue(ref)).elements()]
def get(sub,p):
    x,y=p
    d=j.E/sub/'checks'/i/f'{x}_{y}'
    w=j.W/sub/'check'/i/d.name
    v=j.read(d/'verdict.json')
    raw=j.read(d/'drc.json')
    assert v['raw_sha']==j.read(j.E/'checks'/i/d.name/'verdict.json')['raw_sha']
    assert v['counts']==j.counts(raw) and v['target']==j.hits(raw,t)
    assert v['refill_sha']==j.digest(w/'board.kicad_pcb') and v['graph_sha']==j.digest(w/'board.graph.json')
    if x or y:
        ref=j.read(d.parent/'0_0/drc.json')
        assert v['before']==j.counts(ref) and not v['target']
        a=j.read(w.parent/'0_0/board.graph.json');b=j.read(w/'board.graph.json')
        m=a['inventory'][t['uid']]
        m[5]=[round(z+u*.025,6) for z,u in zip(m[5],p)]
        assert v['inventory_equal']==(a['inventory']==b['inventory'])
        assert v['changed_contacts']==sorted(k for k in a['contacts'] if a['contacts'][k]!=b['contacts'][k])
        assert bool(v['inventory_equal'] and not v['changed_contacts'] and not v['counts'][2] and not v['before'][2] and not probe_issues(ref,raw) and v['counts'][0]<v['before'][0])==v['accepted']
    return v,d/'drc.json'
second={p:get('counterchecks',p) for p in [(0,0)]+pts}
won=[p for p in pts if second[p][0]['accepted']]
third={p:get('third',p) for p in [(0,0)]+won} if won else {}
ok=[];rs=[]
for x,y in pts:
    v,f=second[x,y];w=third.get((x,y),({},None))[0]
    prior=j.read(j.E/'checks'/i/f'{x}_{y}'/'verdict.json')
    assert not prior['accepted']
    assert w or not v['accepted']
    valid=int(w and w['accepted'] and w['counts']==v['counts'] and w['before']==v['before']) if w else ''
    if valid:ok.append((x,y))
    rs.append(dict(id=i,x=x,y=y,primary_D=0,second_D=int(v['accepted']),third_D=int(w['accepted']) if w else '',matched_second_third=valid,
                   second_reason=v['reason'],third_reason=w.get('reason',''),before=v['before'][0],after=v['counts'][0],opens=v['counts'][2],
                   changed=len(v['changed_contacts']),new=sum(n for _,n in v['new']),second_sha=j.digest(f),third_sha=j.digest(third[x,y][1]) if w else ''))
j.table(data/'sc1.csv',rs)
with lzma.open(data/'sc1.xz','wb',preset=2) as arc:
    for rep,d in [(2,second),(3,third)]:
        for p,(v,f) in d.items():
            blob=f.read_bytes()
            arc.write((json.dumps(dict(repeat=rep,v=v,nbytes=len(blob),sha=j.sha(blob)),sort_keys=True)+'\n').encode()+blob)
res={}
for label,g in [('secondary_gate',won),('secondary_and_third',ok)]:
    res[label]=dict(sites=len(g),regions4=components(g),regions8=components(g,True),shortest=closest(g),nearest_baseline=closest(g,0,-18),baseline_pass=(0,-18) in g)
print(res)
j.dump(data/'sc1_summary.json',res)
