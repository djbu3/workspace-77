"""Check each verdict against local graph & raw KiCad report. Keep reports, never board inputs.
Use --snapshot while checks are running. The full export validates graphs and refill hashes.
"""
from env0b import *
from predicates import certificate,key
import lzma, json,sys,collections
fast='--snapshot' in sys.argv
data=out/'data'
cert=certificate()
def pack(o):return json.dumps(o,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def load_records():
    for rep in [0,1]:
        sub=Path('replication') if rep else Path()
        for t in tasks:
            i=t['id'];path=j.E/sub/'checks'/i
            if not path.exists():continue
            if not (path/'0_0/verdict.json').exists():
                assert fast
                continue
            pre=j.read(path/'0_0/drc.json')
            assert j.hits(j.report(i),t)==j.hits(pre,t)==1
            before=j.counts(pre)
            prior=j.read(j.W/sub/'check'/i/'0_0/board.graph.json')
            pos=prior['inventory'][t['uid']][5]
            old=j.issue(pre)
            for vf in sorted(path.glob('*/verdict.json'),key=lambda p:(p.parent.name!='0_0',p.parent.name)):
                try:v=j.read(vf)
                except json.JSONDecodeError:
                    if fast:continue
                    raise
                q=key(v);_,x,y=q;s=cert[q]
                assert i==q[0] and vf.parent.name==f'{x}_{y}' and v['frozen']==j.digest(j.E/'freeze.json')
                rec=dict(repeat=rep,v=v,verdict_sha=j.digest(vf))
                if v['reason']=='outside outline':
                    assert not rep and not s['inside'] and not v['accepted']
                    yield rec,None
                    continue
                w=j.W/sub/'check'/i/vf.parent.name
                assert s['inside']
                report=vf.parent/'drc.json'
                rec['drc_sha']=j.digest(report)
                if fast:
                    yield rec,None
                    continue
                body=report.read_bytes();raw=json.loads(body)
                assert v['counts']==j.counts(raw) and v['target']==j.hits(raw,t)
                assert raw['kicad_version']=='9.0.8'
                assert j.digest(w/'board.graph.json')==v['graph_sha']
                g=j.read(w/'board.graph.json')
                if (w/'board.kicad_pcb').exists():
                    assert j.digest(w/'board.kicad_pcb')==v['refill_sha']
                    for ext in ('pro','dru'):
                        fn='board.kicad_'+ext
                        assert j.digest(j.folder(i)/fn)==j.digest(w/fn)
                else:
                    # Archived Phase 0 trial. Raw, refilled and graph hashes are
                    # in the released verdict. The original gate verified them.
                    orig=root/'evidence/checks'/i/vf.parent.name
                    assert not rep and j.digest(orig/'verdict.json')==rec['verdict_sha']
                    assert j.digest(orig/'drc.json')==rec['drc_sha']
                if x or y:
                    assert v['before']==before
                    delta=j.issue(raw)-old
                    rem=old-j.issue(raw)
                    rec['removed']=[[a,b] for a,b in rem.items()]
                    assert collections.Counter({(k[0],k[1],tuple(k[2]),k[3]):n for k,n in v['new']})==delta
                    prior['inventory'][t['uid']][5]=[round(z+a*.025,6) for z,a in zip(pos,(x,y))]
                    assert (g['inventory']==prior['inventory'])==v['inventory_equal']
                    rec['contacts']={p:[prior['contacts'].get(p),g['contacts'].get(p)] for p in set(prior['contacts'])|set(g['contacts']) if prior['contacts'].get(p)!=g['contacts'].get(p)}
                    assert sorted(rec['contacts'])==v['changed_contacts']
                    for edge in s['lost_edges'].split():
                        a,b=edge.split('/')
                        assert b in prior['contacts'][a] and b not in g['contacts'][a],(q,edge)
                    accepted=(v['inventory_equal'] and not rec['contacts'] and not v['target'] and not before[2] and not v['counts'][2] and not delta and v['counts'][0]<before[0])
                    assert v['accepted']==accepted
                else:assert v['reason']=='reference'
                yield rec,body
with (data/'checks.jsonl').open('w') as f:
    # Separate XZ streams per group would lose cross-report compression. Use
    # exact report bytes in length-delimited records with a one-line JSON header.
    if not fast:archive=lzma.open(data/'drc.xz','wb',preset=2)
    stats=collections.Counter()
    for rec,body in load_records():
        v=rec['v'];stats[(rec['repeat'],v['reason']=='outside outline',v['accepted'])]+=1
        if body:
            info=dict(id=v['id'],x=v['x'],y=v['y'],repeat=rec['repeat'],nbytes=len(body))
            archive.write((pack(info)+'\n').encode()+body)
        f.write(pack(rec)+'\n')
    if not fast:archive.close()
    print(stats)
