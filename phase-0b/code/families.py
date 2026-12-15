"""Audit the frozen eligible set without generating additional repair tasks."""
from env0b import *
import networkx as nx
import tasks as selection
from collections import Counter,defaultdict
from itertools import product
data=out/'data'
def label(x):
    return j.sha(j.json.dumps(x,separators=(',',':')).encode())
def signed_permutations():
    for swap,sx,sy in product((False,True),(-1,1),(-1,1)):
        yield lambda x,y:(sx*y,sy*x) if swap else (sx*x,sy*y)
def pattern(bits):
    return label(min(''.join(bits[(a+20)*41+b+20] for a,b in (f(x,y) for x,y in product(range(-20,21),repeat=2))) for f in signed_permutations()))
def geometry(parts):
    # side-independent, undirected and translation independent. Hole and outer
    # contour semantics are retained. Coordinates are integer KiCad nanometres.
    def ring(pts):
        if pts[-1]==pts[0]:pts=pts[:-1]
        return min(q[n:]+q[:n] for q in (pts,pts[::-1]) for n,p in enumerate(q) if p==min(q))
    def normalize(f):
        pts=[f(round(1e6*x),round(1e6*y)) for item in parts for poly in item for curve in poly for x,y in curve]
        x0=min(x for x,y in pts);y0=min(y for x,y in pts)
        def curve(line):
            return ring([(a-x0,b-y0) for a,b in (f(round(x*1e6),round(y*1e6)) for x,y in line)])
        def poly(p):return [curve(p[0]),sorted(curve(h) for h in p[1:])]
        return sorted(sorted(poly(p) for p in item) for item in parts)
    return label(min(map(normalize,signed_permutations())))
waivers={(r['id'],r['index']) for r in j.load(j.E/'matching_exclusions.csv') if r['exact']=='1'}
masks={r['key']:r['mask'] for r in j.load(data/'masks.csv')}
eligible=j.load(j.E/'eligible.csv')
pilot={r['key'] for r in tasks}
assert set(masks)=={r['key'] for r in eligible}
splits=j.split();direct=[];markers=[];graph=nx.Graph()
for t in tasks:
    i=t['id'];assert splits[i]['split']=='audit'
    g=j.read(j.W/'geometry'/(i+'.json'));o=g['objects'];src=j.report(i)
    rows=[r for r in eligible if r['id']==i]
    assert [dict(c,index=str(c['index'])) for c in selection.candidates(i)]==rows and rows[0]==t
    physical=defaultdict(list)
    for r in rows:
        k=r['index'];z=src['violations'][int(k)]
        assert z['severity']=='error' and z['type']=='courtyards_overlap'
        a,b=r['uid'],r['neighbor'];assert {a,b}=={u['uuid'] for u in z['items']}
        m,h=o[a],o[b];l=m['layer'][0];parts=[p['court'][l] for p in (m,h)]
        bits=masks[r['key']];assert len(bits)==1681 and bits[840]=='1'
        # Independently check pair screen against the project's original stack.
        cfg=j.read(j.folder(i)/'board.kicad_pro')['board']['design_settings']
        def match(s):
            s=(s if isinstance(s,str) else s[0]).split('|')
            return s[0]=='courtyards_overlap' and {a,b}<=set(s[3:])
        assert any(map(match,cfg.get('drc_exclusions',[])))==((i,k) in waivers)
        active=dict(family=splits[i]['family'],waiver=int((i,k) in waivers),pilot=int(r['key'] in pilot),
                    layer=l,mover_library=m['lib'],other_library=h['lib'],footprints=' | '.join(sorted((m['lib'],h['lib']))),
                    court_geometry=geometry(parts),pattern=pattern(bits),pair_clear_sites=bits.count('0'))
        direct.append({**r,**active})
        physical[k].append(direct[-1])
        graph.add_edge((i,a),(i,b))
    for k,ds in physical.items():
        assert len(ds)<=2
        d=ds[0]
        assert all(len({r[f] for r in ds})==1 for f in ('court_geometry','pattern','footprints','waiver','pair_clear_sites'))
        markers.append(dict(id=i,index=k,family=d['family'],waiver=d['waiver'],pilot=max(r['pilot'] for r in ds),
                            directions=len(ds),uid=d['uid'],neighbor=d['neighbor'],members=d['ref']+' + '+d['other'],
                            footprints=d['footprints'],court_geometry=d['court_geometry'],pattern=d['pattern'],pair_clear_sites=d['pair_clear_sites']))
j.table(data/'directions.csv',direct)
j.table(data/'markers.csv',markers)
def summary(records):
    g=nx.Graph()
    for r in records:g.add_edge((r['id'],r['uid']),(r['id'],r['neighbor']))
    cnt=Counter(r['family'] for r in records)
    def distinct(*args):return len({tuple(t[a] for a in args) for t in records})
    return dict(markers=len(records),directions=sum(r['directions'] for r in records),boards=distinct('id'),families=len(cnt),
                family_sizes=cnt,largest_family=max(cnt.values()),inverse_simpson=round(len(records)**2/sum(n**2 for n in cnt.values()),4),
                shared_item_components=nx.number_connected_components(g),unique_objects=g.number_of_nodes(),
                footprint_pairs=distinct('footprints'),signatures=distinct('court_geometry'),patterns=distinct('pattern'),
                within_family_patterns=distinct('family','pattern'),within_family_signatures=distinct('family','court_geometry'),
                within_family_pairs=distinct('family','footprints'),
                repeated_patterns_across_families=sum(len({t['family'] for t in records if t['pattern']==p})>1 for p in {r['pattern'] for r in records}),
                trapped=sum(r['pair_clear_sites']==0 for r in records),trapped_boards=len({r['id'] for r in records if r['pair_clear_sites']==0}),
                singleton_patterns=sum(c==1 for c in Counter(r['pattern'] for r in records).values()),
                most_frequent_pair=Counter(t['footprints'] for t in records).most_common(1)[0])
subsets={'all':markers,'unwaived':[r for r in markers if not r['waiver']],'matched':[r for r in markers if r['waiver']],
         'pilot':[r for r in markers if r['pilot']],'pilot_unwaived':[r for r in markers if r['pilot'] and not r['waiver']],
         'unwaived_pair_clearable':[r for r in markers if not r['waiver'] and r['pair_clear_sites']]}
s={k:summary(rs) for k,rs in subsets.items()}
j.dump(data/'diversity.json',s)
for k,v in s.items():print(k,{a:b for a,b in v.items() if a!='family_sizes'})
j.table(data/'families.csv',[dict(family=f,**{k:v for k,v in summary([r for r in markers if r['family']==f]).items() if k not in ('family_sizes','most_frequent_pair')},unwaived=sum(r['family']==f and not r['waiver'] for r in markers)) for f in sorted(s['all']['family_sizes'])])
