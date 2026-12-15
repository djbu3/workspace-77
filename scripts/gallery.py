"""Build a self-contained, searchable audit from the actual markers and native geometry."""
from common import *
from html import escape
import shapely as sh
from shapely.geometry import Point,box,Polygon,LineString
from shapely.ops import nearest_points,unary_union
from shapely.affinity import translate
labels={'V':'Verified geometric repair','G':'Geometric candidate','I':'Intentional exception evidence','C':'Configuration or version','A':'Ambiguous','E':'Electrical design issue'}
def area(poly):
    return unary_union([Polygon(item[0],item[1:]).buffer(0) for item in poly if len(item[0])>=3])
def shape(o):
    k=o['kind']
    if k=='PCB_VIA':return Point(o['start']).buffer(o['width']/2)
    if k=='PCB_TRACK':return LineString([o['start'],o['end']]).buffer(o['width']/2)
    if k=='PCB_ARC':return LineString([o['start'],o['mid'],o['end']]).buffer(o['width']/2)
    if k=='fp':
        a=area(o['court']['F']+o['court']['B'])
        if not a.is_empty:return a
    if o.get('polygon'):
        a=area(o['polygon'])
        if not a.is_empty:return a
    if 'box' in o:return box(*o['box'])
    return Point(o['pos']).buffer(.04)
def svg(d,move):
    i=d['id'];g=read(W/'geometry'/(i+'.json'));ob=g['objects'];m=d['marker']
    objs=[d['objects'][v['uuid']] for v in m['items']]
    geom=[shape(o) for o in objs]
    C=geom[0].centroid
    if len(geom)>1:
        if any(o['kind']=='zone' for o in objs) and not all(o['kind']=='zone' for o in objs):
            C=next(v.centroid for z,v in zip(objs,geom) if z['kind']!='zone')
        else:
            ov=geom[0].intersection(geom[1])
            if not ov.is_empty:C=ov.representative_point()
            else:
                a,b=nearest_points(geom[0],geom[1]);C=Point((a.x+b.x)/2,(a.y+b.y)/2)
    if C.is_empty:C=Point(*m['items'][0]['pos'].values())
    cx,cy=C.x,C.y
    spans=[max(o.bounds[2]-o.bounds[0],o.bounds[3]-o.bounds[1]) for o in geom if not o.is_empty]
    span=max(2.8,min(26,min(spans)*2.6)) if spans else 4
    if len(geom)==2 and all(o['kind']=='zone' for o in objs):span=max(4,min(100,span*2))
    if m['type']=='courtyards_overlap':span=max(5,span)
    distant=False
    if len(geom)==2 and geom[0].distance(geom[1])>span:
        p1,p2=[z.centroid for z in geom];cx=(p1.x+p2.x)/2;cy=(p1.y+p2.y)/2
        span=max(span,abs(p1.x-p2.x)*.88,abs(p1.y-p2.y)*1.38)
        distant=True
    a=span*.8;b=span*.5;view=box(cx-a,cy-b,cx+a,cy+b)
    def coord(x,y):return f'{(x-cx)*400/span+320:.2f} {(y-cy)*400/span+200:.2f}'
    def path(z):
        if z.is_empty:return ''
        if hasattr(z,'geoms'):return ''.join(path(p) for p in z.geoms)
        if z.geom_type=='Polygon':return ''.join('M'+'L'.join(coord(x,y) for x,y in ring.coords)+'Z' for ring in [z.exterior]+list(z.interiors))
        return ''
    def draw(obj,sty):
        if not view.intersects(obj):return ''
        p=path(obj.intersection(view).simplify(span/1300,preserve_topology=True))
        return f'<path d="{p}" class="{sty}" fill-rule="evenodd"/>' if p else ''
    frame=[f'<svg viewBox="0 0 640 400" role="img" aria-label="Board geometry at {cx:.3f}, {cy:.3f} millimetres"><rect width="640" height="400" fill="#102d32"/>']
    for z in range(0,641,40):frame.append(f'<path d="M{z} 0V400 M0 {z}H640" class="grid"/>')
    frame.append(draw(area(g['outline']),'edge'))
    for k,o in ob.items():
        if o['kind'] not in ('pad','PCB_TRACK','PCB_VIA','fp'):continue
        if 'start' in o:
            x,y=o['start'];X,Y=o['end']
            if min(x,X)>cx+a+2 or max(x,X)<cx-a-2 or min(y,Y)>cy+b+2 or max(y,Y)<cy-b-2:continue
        else:
            x,y=o['pos']
            if abs(x-cx)>a+5 or abs(y-cy)>b+5:continue
        frame.append(draw(shape(o),{'fp':'court','PCB_TRACK':'trace','pad':'pad','PCB_VIA':'pad'}[o['kind']]))
    for j,(o,z) in enumerate(zip(objs,geom)):
        c='itemA' if j==0 else 'itemB'
        if o['kind']=='zone':c+=' zone'
        if o['kind']=='graphic' or (o['kind']=='drawing' and not o.get('polygon')):c+=' approx'
        frame.append(draw(z,c))
        if distant or max(z.bounds[2]-z.bounds[0],z.bounds[3]-z.bounds[1])<span*.01:
            x,y=coord(z.centroid.x,z.centroid.y).split()
            frame.append(f'<circle class="{c}" cx="{x}" cy="{y}" r="10" fill="none"/>')
        drill=o.get('drill',0);drill=min(drill) if isinstance(drill,list) else drill
        if drill:frame.append(draw(Point(o.get('pos') or o['start']).buffer(drill/2),'drill'))
    if move:frame.append(draw(translate(shape(ob[move['uid']]),move['x'],move['y']),'shift'))
    length=10**math.floor(math.log10(span*.25));length*=2 if length*2<=span*.25 else 1
    frame.append(f'<rect x="12" y="355" width="157" height="34" rx="4" fill="#0c2529"/><path d="M24 377v-9m0 4h{400*length/span:.2f}m0 5v-9" stroke="white" stroke-width="2"/><text x="{32+400*length/span}" y="377" fill="white" font-size="14">{length:g} mm</text></svg>')
    return ''.join(frame),[round(cx,5),round(cy,5)]
def generate():
    rows=[];items=[];S=split();trials=load('BASELINE_RESULTS.csv')
    notes=Path('evidence/adjudications.txt').read_text().splitlines()
    fills={int(r['no']):r for r in load(E/'refill.csv')}
    for r,line in zip(load(E/'selection.csv'),notes,strict=True):
        i=r['id'];n=int(r['index']);no=int(r['no']);v=report(i)['violations'][n]
        f=E/'cases'/f'{no:03}.json';d=read(f);assert d['marker']==v and d['id']==i and v['severity']=='error' and S[i]['split']=='audit'
        k,certainty,note=line.split('|');extra=[];mv=None
        ids=[a['uuid'] for a in v['items']]
        exact=any(t['id']==i and t['index']==str(n) and t['exact']=='1' for t in load(E/'matching_exclusions.csv'))
        proposals=[z for z in trials if z['id']==i and z['target_index']==str(n)]
        passed=[z for z in proposals if z['gate_pass']=='1'];gate=''
        if proposals:
            uniq={z['evidence'] for z in proposals if z['moved']=='1'}
            if passed:
                p=min(passed,key=lambda z:float(z['distance_mm']));gate=p['evidence']
                if k!='I' and not exact:k='V';certainty='high'
                u=next(t['uid'] for t in load(E/'tasks.csv') if t['id']==i)
                mv=dict(uid=u,x=float(p['dx_mm']),y=float(p['dy_mm']))
                extra.append(f"{p['movable']} moved by ({mv['x']:g}, {mv['y']:g}) mm. After refill, errors fell from {p['refill_errors']} to {p['candidate_errors']}. No new markers or changed pad contacts.")
                if exact:extra.append('A saved waiver takes priority over the geometric result.')
            else:
                if k=='G':k='A';certainty='medium'
                gate=next((z['evidence'] for z in proposals if z['moved']=='1'),proposals[0]['evidence'])
                if uniq:
                    reasons=sorted({u for z in proposals if z['moved']=='1' for u in z['reason'].split(', ')})
                    extra.append(f"Distinct moves tested and rejected — {len(uniq)}. Checks flagged "+', '.join(reasons)+'.')
                else:extra.append('Every method returned the original location. Larger moves and routing edits were outside the trial.')
        if no in fills:
            q=fills[no];gone=q['match_id']==q['match_description_position']=='0'
            if gone:k='C';certainty='medium'
            extra.append(f"Without movement, KiCad reported {q['before']} errors before refill and {q['after']} after saving. "+('Neither marker key recurred.' if gone else 'The marker persisted.')+f" The description and position check found {q['new_by_description_position']} new markers.")
            gate=str(E/'refill'/i/'drc.json')
        if no in (15,86):
            gate='evidence/withfont/'+i+'.json'
            extra.append('With Roboto Mono available, the mask marker disappeared and the clearance became 0.5067 mm against 0.5080 mm.')
        if no==44:extra.append('The reported rule area has a null UUID and is far from this pad. Its causal role is unproven.')
        if no==59:extra.append('KiCad also names an unreferenced footprint far from the segment. Rings locate the two items at board scale.')
        if no==41:extra.append('The total error count fell, but a new narrow copper connection warning appeared.')
        if d['fallback']:extra.extend(z[0].upper()+z[1:]+'.' for z in d['fallback'].values())
        record=M[i];drawing,ctr=svg(d,mv)
        fmt=[f"{a['description']} @ ({a['pos']['x']:g}, {a['pos']['y']:g})" for a in v['items']]
        a=dict(case=f'{no:03}',id=i,repo=record['repo'],family=S[i]['family'],split='audit',size=S[i]['size'],width_mm=record['width_mm'],height_mm=record['height_mm'],connections=record['connections'],layers=record['copper_layers'],category=labels[k],confidence=certainty,type=v['type'],severity=v['severity'],index_zero_based=n,description=v['description'],objects=' | '.join(fmt),uuids=' | '.join(ids),rule_and_pair_in_exclusions=int(exact),verified_move=int(bool(passed)),reason=note,additional=' '.join(extra),source=d['source'],original='evidence/original/'+i+'.json',detail=str(f),experiment=gate)
        rows.append(a)
        items.append(dict(**a,graphic=drawing,center=ctr,key=k,parts=[{'name':z,'id':u} for z,u in zip(fmt,ids)],footprints=[o['ref']+' · '+o['lib']+(' · locked' if o['locked'] else '') for o in d['objects'].values() if o['kind']=='fp']))
        if no%10==0:print(no,flush=True)
    assert len(rows)==len({(r['id'],r['index_zero_based']) for r in rows})==100
    table('FAILURE_TAXONOMY.csv',rows)
    dump(W/'items.json',items)
def render():
    items=read(W/'items.json')
    data=json.dumps(items,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    Path('FAILURE_GALLERY.html').write_text(Path('scripts/gallery.html').read_text().replace('%%DATA%%',data))
if __name__=='__main__':
    if 'render' not in sys.argv:generate()
    if Path('scripts/gallery.html').exists():render()
