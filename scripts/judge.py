"""Independent gate. Accept a pair of integers only. No candidate files, DRC scores or flags from search."""
from common import *
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.affinity import translate
from decimal import Decimal
def polygon(parts):
    return unary_union([Polygon(x[0],x[1:]) for x in parts if len(x[0])>=3])
def checkfreeze():
    assert sys.flags.optimize==0
    for f,h in read(E/'freeze.json').items():assert digest(Path(f))==h,f
def build(i,task,x,y):
    assert type(x)==type(y)==int and max(abs(x),abs(y))<=20
    assert i in dev() and i==task['id']
    meta=next(r for r in load(E/'provenance.csv') if r['id']==i)
    for ext in ['pcb','pro','dru']:
        assert digest(folder(i)/('board.kicad_'+ext))==meta[ext]
    src=(folder(i)/'board.kicad_pcb').read_bytes()
    if x==y==0:return src
    g=read(W/'geometry'/(i+'.json'));ob=g['objects'];u=task['uid'];f=ob[u];layer=f['layer'][0]
    assert not f['locked'] and not f['group'] and g['valid'] and len(f['pads'])==2
    assert re.fullmatch('[RCLD][0-9]+',f['ref']) and f['ref']==task['ref']
    shape=polygon(f['court'][layer]);board=polygon(g['outline'])
    assert shape.is_valid and board.is_valid and not shape.is_empty
    for p in f['pads']:
        a=ob[p];assert a['smd'] and not a['locked'] and a['net']
        assert not polygon(a['polygon']).is_empty
        shape=shape.union(polygon(a['polygon']))
    if not board.buffer(-.01).covers(translate(shape,x*.025,y*.025)):raise ValueError('outside outline')
    raw=src.decode()
    marker=re.search(r'\((?:uuid|tstamp)\s+"?'+re.escape(u)+r'"?\s*\)',raw)
    assert marker
    start=max(raw.rfind('(footprint ',0,marker.start()),raw.rfind('(module ',0,marker.start()))
    assert start!=-1
    m=re.compile(r'\(at\s+([-+.\d]+)\s+([-+.\d]+)').search(raw,start)
    assert m and '(pad ' not in raw[start:m.start()] and '(fp_' not in raw[start:m.start()]
    assert [float(m[1]),float(m[2])]==f['pos']
    for j,z in [(2,y),(1,x)]:
        raw=raw[:m.start(j)]+str(Decimal(m[j])+Decimal('0.025')*z)+raw[m.end(j):]
    return raw.encode()
def key(v):
    # Include severity, rule, both identities and DRC text (catches a worse numeric margin).
    return (v['severity'],v['type'],tuple(sorted(a['uuid'] for a in v['items'])),v['description'])
def issue(d):return co.Counter(key(v) for v in d['violations'] if v['severity'] in ['error','warning'])
def hits(d,t):
    return sum(v['type']=='courtyards_overlap' and v['severity']=='error' and sorted(a['uuid'] for a in v['items'])==sorted((t['uid'],t['neighbor'])) for v in d['violations'])
def counts(d):return [sum(v['severity']==s for v in d['violations']) for s in ['error','warning']]+[len([v for v in d['unconnected_items'] if v['severity']!='exclusion'])]
def check(t,x,y):
    i=t['id'];w=W/'check'/i/f'{x}_{y}';w.mkdir(exist_ok=True,parents=True)
    d=E/'checks'/i/f'{x}_{y}';d.mkdir(exist_ok=True,parents=True)
    verdict=d/'verdict.json'
    if verdict.exists():return read(verdict)
    x0=y0=0
    v=dict(id=i,x=x,y=y,accepted=False,reason='',frozen=digest(E/'freeze.json'))
    def done(reason):
        v['reason']=reason;dump(verdict,v);return v
    try:blob=build(i,t,x,y)
    except ValueError as e:return done(str(e))
    board=w/'board.kicad_pcb';board.write_bytes(blob);v['raw_sha']=sha(blob)
    def reset_rules():
        for ext in ['pro','dru']:
            a=folder(i)/('board.kicad_'+ext)
            if a.is_file():shutil.copyfile(a,w/a.name)
            assert digest(a)==digest(w/a.name)
    reset_rules()
    def invoke(cmd,name):
        run=sp.run(cmd,capture_output=True,text=True,env={**os.environ,'K9_HOME':str((w/'cfg').resolve())},timeout=600)
        (d/(name+'.log')).write_text(run.stdout+run.stderr)
        if run.returncode:raise RuntimeError(i,name,run.returncode)
    invoke(['scripts/k9','py','scripts/native.py','refill',board],'fill')
    reset_rules();v['refill_sha']=digest(board)
    graph=read(w/'board.graph.json')
    invoke(['scripts/k9','pcb','drc','--format','json','--units','mm','--severity-all','--all-track-errors','-o',d/'drc.json',board],'drc')
    cur=read(d/'drc.json');assert cur['kicad_version']=='9.0.8'
    v.update(graph_sha=digest(w/'board.graph.json'),counts=counts(cur),target=hits(cur,t))
    if x==y==0:return done('reference')
    ref=read(d.parent/'0_0'/'drc.json');prior=read(w.parent/'0_0'/'board.graph.json')
    u=t['uid'];q=prior['inventory'][u];assert not q[4] and q[0]==t['ref']
    q[5]=[round(z+a*.025,6) for z,a in zip(q[5],(x,y))]
    delta=issue(cur)-issue(ref)
    v.update(changed_contacts=sorted(k for k in set(prior['contacts'])|set(graph['contacts']) if prior['contacts'].get(k)!=graph['contacts'].get(k)),new=[[k,n] for k,n in delta.items()],inventory_equal=prior['inventory']==graph['inventory'],before=counts(ref))
    fails=[]
    if not v['inventory_equal']:fails.append('inventory')
    if v['changed_contacts']:fails.append('pad contacts')
    if not hits(ref,t) or not hits(report(i),t):fails.append('target absent before')
    if hits(cur,t):fails.append('target persists')
    if counts(ref)[2] or counts(cur)[2]:fails.append('opens')
    if delta:fails.append('new markers')
    if counts(cur)[0]>=counts(ref)[0]:fails.append('no net reduction')
    v['accepted']=not fails
    return done(', '.join(fails) if fails else 'verified local improvement')
def evaluate(i):
    t=next(r for r in load(E/'tasks.csv') if r['id']==i)
    rows=[v for v in load(E/'proposals.csv') if v['id']==i]
    for x,y in dict.fromkeys([(0,0)]+[(int(r['x']),int(r['y'])) for r in rows]):
        r=check(t,x,y)
        print(i,x,y,r.get('counts'),r['reason'],flush=True)
if __name__=='__main__':
    checkfreeze()
    for t in load(E/'tasks.csv'):evaluate(t['id'])
