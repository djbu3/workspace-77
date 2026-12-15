"""Verify supplementary diagnostic archives and extract marker attribution."""
from audit_archive import rows,issue,delta
from analyze import *
import lzma
def stream(name):
    with lzma.open(data/name,'rb') as f:
        while hdr:=f.readline():
            h=json.loads(hdr);blob=f.read(h['nbytes'])
            assert len(blob)==h['nbytes']
            sha=hashlib.sha256(blob).hexdigest()
            if 'sha' in h:assert h['sha']==sha
            yield h,sha,json.loads(blob)
def changed(a,b):
    return ' '.join(sorted(set(t[1] for t in (issue(a)-issue(b))+(issue(b)-issue(a)))))
def width(d):
    return '|'.join(' '.join(sorted(x['uuid'] for x in v['items'])) for v in d['violations'] if v['type']=='connection_width')
def mask(v,w=0):
    a=int(v['target']==0)
    b=int(v['counts'][0]<v['before'][0])
    c=int(b and not v['changed_contacts'] and not v['counts'][2] and not v['before'][2])
    d=int(v['accepted'])
    return ''.join(map(str,[a,b,c,d,d*(1-w)]))
def audit():
    rep={};primary={};fresh={}
    for line in (data/'checks.jsonl').read_text().splitlines():
        r=json.loads(line);v=r['v']
        (primary,rep)[r['repeat']][key(v)]=v
    controls={key(t):t for t in read(data/'counterchecks.csv')}
    i=read(p0/'evidence/tasks.csv')[-1]['id']
    keep=set(rep)|set(controls)|{key(t) for t in read(data/'sc1.csv')}
    d0={}
    for (repeat,k,x,y),blob in rows():
        q=k,x,y
        if q in keep and not repeat:d0[q]=json.loads(blob)
        if repeat:fresh[q]=json.loads(blob)
    checks=[]
    for q,v in rep.items():
        a=primary[q]
        checks.append(dict(id=q[0],x=q[1],y=q[2],same_raw=int(a['raw_sha']==v['raw_sha']),same_counts=int(a['counts']==v['counts']),
                           same_graph=int(a['graph_sha']==v['graph_sha']),same_issue_multiset=int(issue(d0[q])==issue(fresh[q])),
                           same_refill_bytes=int(a['refill_sha']==v['refill_sha']),pass_again=int(v['accepted'])))
    write(data/'replication.csv',checks)
    counter=[]
    for h,sha,raw in stream('counterchecks.xz'):
        v=h['v'];q=key(v);a=primary[q]
        assert sha==controls[q]['digest'] and a['raw_sha']==v['raw_sha']
        counter.append(dict(id=q[0],x=q[1],y=q[2],primary=mask(a) if 'before' in a else '',repeated=mask(v) if 'before' in v else '',
                            original_errors=a['counts'][0],repeated_errors=v['counts'][0],changed_issue_types=changed(d0[q],raw),
                            same_graph=int(a['graph_sha']==v['graph_sha']),primary_width=width(d0[q]),repeated_width=width(raw)))
    write(data/'control_changes.csv',counter)
    pathchecks=read(data/'path_control.csv');pcs={(int(t['prefix_length']),int(t['y'])):t for t in pathchecks}
    for h,sha,raw in stream('path_control.xz'):
        r=pcs[h['prefix_length'],h['y']]
        assert sha==r['drc_sha'] and r['width_ids']==width(raw)
        if h['y']==0:base=raw
        else:assert (issue(raw)-issue(base)).total()==int(r['new_keys'])
    stable=read(data/'stability.csv');lookup={(t['mode'],int(t['pair'])):t for t in stable}
    for h,sha,raw in stream('stability.xz'):
        r=lookup[h['mode'],h['pair']]
        assert width(raw)==r['move_width' if h['y'] else 'ref_width']
        if not h['y']:base=raw
        else:assert (' '.join(sorted({k[1] for k in issue(raw)-issue(base)})))==r['new_types']
        if h['verdict'] and h['y']:assert int(h['verdict']['accepted'])==int(r['passes'])
    for h in ('board_sha','project_sha'):
        for y in ('0','-18'):assert len({r[h] for r in pathchecks if r['y']==y})==1
    for y,field in [('0','reference_refill'),('-18','move_refill')]:
        assert {r[field] for r in stable if r['mode']=='fixed_bytes'}=={r['board_sha'] for r in pathchecks if r['y']==y}
    at=[];xrefs={}
    for h,sha,raw in stream('sc1.xz'):
        v=h['v'];q=key(v);x,y=q[1:];g=h['repeat']
        assert v['raw_sha']==primary[q]['raw_sha']
        if not (x or y):xrefs[g]=raw
        else:
            assert issue(raw)-issue(xrefs[g])==delta(v['new'])
            assert not primary[q]['accepted']
        at.append(dict(id=i,x=x,y=y,trial=g,same_graph=int(v['graph_sha']==primary[q]['graph_sha']),
                    primary_width=width(d0[q]),other_width=width(raw),different_types=changed(d0[q],raw),primary_D=int(primary[q]['accepted']),other_D=int(v['accepted'])))
    write(data/'attribution.csv',at)
    m=json.loads((data/'sc1_summary.json').read_text())
    summary=read(out/'EXHAUSTIVE_RESULTS.csv')
    for t in summary:
        tracked=t['id']==i
        t['sensitivity']='moco-sc1 alternate reference, see data/sc1.csv' if tracked else ''
        for label,k in [('second','secondary_gate'),('second_and_third','secondary_and_third')]:
            v=m[k]
            for field,val in [('sites',v['sites']),('components4',len(v['regions4'])),('components8',len(v['regions8'])),
                              ('min_mm',v['shortest'][0]),('nearest_baseline_mm',v['nearest_baseline'][0])]:
                t[label+'_'+field]=val if tracked else ''
    write(out/'EXHAUSTIVE_RESULTS.csv',summary)
    print('Positive comparisons',len(checks),{k:sum(r[k] for r in checks) for k in list(checks[0])[3:]})
    print('Sensitivity',Counter((r['mode'],r['passes']) for r in stable),Counter(r['new_keys'] for r in pathchecks if r['y']=='-18'))
    print('SC1',Counter((r['trial'],r['other_D'],r['different_types']) for r in at))
if __name__=='__main__':audit()
