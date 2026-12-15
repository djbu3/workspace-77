"""Read the exact raw CLI report bytes without extracting any board files."""
from analyze import read,key,data,p0,Counter,hashlib,json,sys
import lzma
def rows():
    with lzma.open(data/'drc.xz','rb') as arc:
        while h:=arc.readline():
            m=json.loads(h);d=arc.read(m['nbytes'])
            assert len(d)==m['nbytes']
            yield (m['repeat'],*key(m)),d
def issue(d):
    return Counter((v['severity'],v['type'],tuple(sorted(it['uuid'] for it in v['items'])),v['description']) for v in d['violations'] if v['severity'] in {'error','warning'})
def delta(raw):
    return Counter({(s,c,tuple(ids),msg):n for (s,c,ids,msg),n in raw})
def audit():
    tasks={t['id']:t for t in read(p0/'evidence/tasks.csv')}
    records={}
    with open(data/'checks.jsonl') as f:
        for line in f:
            rec=json.loads(line);v=rec['v'];q=(rec['repeat'],*key(v))
            assert q not in records
            assert rec['verdict_sha']==hashlib.sha256((json.dumps(v,sort_keys=True,indent=1,ensure_ascii=False)+'\n').encode()).hexdigest()
            records[q]=rec
    seen=set();references={}
    for q,body in rows():
        assert q not in seen
        seen.add(q)
        rep,i,x,y=q
        z=records[q];v=z['v'];t=tasks[i]
        assert z['drc_sha']==hashlib.sha256(body).hexdigest()
        raw=json.loads(body)
        assert raw['kicad_version']=='9.0.8'
        a=issue(raw)
        counts=[sum(m for (s,*_),m in a.items() if s==sev) for sev in ['error','warning']]+[sum(it['severity']!='exclusion' for it in raw['unconnected_items'])]
        assert counts==v['counts']
        target=sum(n for (s,c,ids,_),n in a.items() if s=='error' and c=='courtyards_overlap' and ids==tuple(sorted([t['uid'],t['neighbor']])))
        assert target==v['target']
        if not (x or y):
            assert target==1
            references[rep,i]=a
            continue
        ref=(rep,i,0,0)
        if (rep,i) not in references:
            # Lexicographic ordering can place negative translations first.
            p=p0/'evidence/checks'/i/'0_0/drc.json'
            if hashlib.sha256(p.read_bytes()).hexdigest()==records[ref]['drc_sha']:
                references[rep,i]=issue(json.loads(p.read_bytes()))
            else:raise ValueError('Store the reference first')
        base=references[rep,i];before=records[ref]['v']['counts']
        assert before==v['before']
        assert a-base==delta(v['new']) and base-a==delta(z['removed'])
        assert sorted(z['contacts'])==v['changed_contacts']
        assert all(left!=right for left,right in z['contacts'].values())
        d=bool(v['inventory_equal'] and not z['contacts'] and not before[2] and not counts[2] and not target and not a-base and counts[0]<before[0])
        assert v['accepted']==d
        if rep:
            u=records[(0,i,x,y)]['v']
            assert u['accepted'] and v['raw_sha']==u['raw_sha']
    assert seen=={q for q,r in records.items() if 'drc_sha' in r}
    assert all((1,i,x,y) in seen for (rep,i,x,y),rec in records.items() if not rep and rec['v']['accepted'])
    print('Raw report digests, identities, counts, issue deltas, contact changes, frozen decisions and replay coverage checked.',len(seen))
if __name__=='__main__':
    if len(sys.argv)>1:
        task=read(p0/'evidence/tasks.csv')[int(sys.argv[1])-1]
        needle=(int(sys.argv[4]) if len(sys.argv)>4 else 0,task['id'],int(sys.argv[2]),int(sys.argv[3]))
        for q,b in rows():
            if q==needle:
                sys.stdout.buffer.write(b);break
        else:raise SystemExit('No raw report for that point')
    else:audit()
