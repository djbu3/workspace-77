"""Rebuild all movement summaries from archived verdicts and per-site witnesses.
Offline, standard library only. The 14 identities are never movement trials.
"""
from predicates import certificate,key,data
from collections import Counter,defaultdict
from pathlib import Path
import itertools as it,csv,hashlib,json,math,sys
p0=data.parent.parent
out=data.parent
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def write(path,rs):
    with path.open('w') as f:
        w=csv.DictWriter(f,list(rs[0]),lineterminator='\n')
        w.writeheader();w.writerows(rs)
def dump(path,d):path.write_text(json.dumps(d,indent=1,sort_keys=True)+'\n')
def dist(n):return round(math.sqrt(n)*.025,9)
def components(pts,diag=False):
    pts=set(pts);rs=[]
    while pts:
        top=[pts.pop()];n=0
        while top:
            x,y=top.pop();n+=1
            for dx,dy in it.product([-1,0,1],repeat=2):
                if dx and dy and not diag:continue
                if (x+dx,y+dy) in pts:
                    pts.remove((x+dx,y+dy));top.append((x+dx,y+dy))
        rs.append(n)
    return sorted(rs,reverse=True)
def closest(pts,x=0,y=0):
    if not pts:return ('','','')
    d,u,v=min(((u-x)**2+(v-y)**2,u,v) for u,v in pts)
    return dist(d),u,v
def short(r):
    return {'identity':'I','minimum_L2':'M','greedy':'G','annealing':'A'+r['seed'],'MILP_L1':'L','Tetris_rows':'T'}[r['method']]
same=lambda a,b: a['raw_sha']==b['raw_sha'] and a['counts']==b['counts']
def conflicts(s,v):
    # A discordance voids the fast path. Abort publication pending re-evaluation.
    q=key(v)
    if v['reason']=='outside outline':
        assert not s['inside'];return
    assert s['inside'] and s['court_hit']==v['target'],q
    if q[1:]==(0,0):return
    assert not v['accepted'] or not s['flags'],q
    for pair in s['lost_edges'].split():
        assert pair.split('/')[0] in v['changed_contacts'],(q,pair)
    for item in s['additional_pairs'].split():
        assert any(k[1]=='courtyards_overlap' and item in k[2] and tasks[q[0]]['uid'] in k[2] for k,n in v['new']),(q,item)
    for pair in s['copper_witness'].split():
        kinds={'hole_clearance'} if s['rule']=='hole_clearance' else {'clearance','shorting_items'}
        assert any(k[1] in kinds and set(k[2])==set(pair.split('/')) for k,n in v['new']),(q,pair,v['new'][:3])
def flags_cell(q,s):
    i,x,y=q
    v=initial.get(q);b=initial[i,0,0]
    ref=(x,y)==(0,0)
    waiver=int(tasks[i]['waiver'])
    measured=v and 'counts' in v and not ref
    flags=s['flags']
    status='reference' if ref else 'checked' if measured else 'outside' if not s['inside'] else 'witness' if flags else 'pending'
    if not s['inside']:assert v and v['reason']=='outside outline'
    if v:conflicts(s,v)
    f=p=conn=A=B=C=D=E=V=confirm=errs=warn=opens=changed=new=inventory=''
    why='reference' if ref else ' / '.join(flags) if flags else 'pending'
    if measured:
        errs,warn,opens=v['counts']
        assert v['before']==b['counts']
        changed=len(v['changed_contacts']);new=sum(n for k,n in v['new'])
        inventory=int(v['inventory_equal'])
        conn=int(not changed and not opens and not b['counts'][2])
        p=int(conn and inventory)
        f=int(p and not new)
        A=int(b['target'] and not v['target'])
        B=int(errs<b['counts'][0]);C=int(B and conn)
        D=int(v['accepted']);E=int(D and not waiver)
        assert D==int(A and B and f) and (not D or C)
        why=v['reason']
        V=0
        if D:
            if q in repeat:
                c=repeat[q];conflicts(s,c)
                confirm=int(c['accepted'] and same(c,v) and same(b,repeat[i,0,0]))
                V=confirm
            else:V=''
    elif not ref:
        if flags:D=E=V=0
        if not s['inside'] or s['lost_edges']:p=f=0
        if s['additional_pairs'] or s['copper_witness']:f=0
    if ref:shade='origin'
    elif status=='outside':shade='outside'
    elif D==1:shade='pass' if V==1 else 'recheck'
    elif s['court_hit']:shade='target'
    elif conn==0 or s['lost_edges']:shade='contact'
    elif measured:shade='collateral'
    elif flags:shade='conflict'
    else:shade='pending'
    return dict(id=i,x=x,y=y,dx_mm=round(x*.025,3),dy_mm=round(y*.025,3),distance_mm=dist(x*x+y*y),
        waiver=waiver,status=status,witnesses=' '.join(flags),inside=s['inside'],pair_clear=int(not s['court_hit']) if s['inside'] and not ref else '',
        survives=int(not flags) if not ref else '',physical=p,feasible_without_target=f,connectivity=conn,
        A=A,B=B,C=C,D=D,E=E,repeat=confirm,verified=V,before_errors=b['counts'][0],errors=errs,warnings=warn,opens=opens,
        changed_pads=changed,inventory_equal=inventory,new_markers=new,reason=why,shade=shade,proposals=' '.join(short(r) for r in by_point[q]))
def xy(r):return int(r['x']),int(r['y'])
def summary(i,rs):
    t=tasks[i];moves=[r for r in rs if xy(r)!=(0,0)]
    get=lambda k:[xy(r) for r in moves if r[k]==1]
    missing=lambda k:[xy(r) for r in moves if r[k]=='']
    win=get('verified');wait=missing('verified')
    full=[r for r in moves if r['status']=='checked']
    outcome=Counter(r['status'] for r in moves)
    reasons=Counter(reason for r in full if r['D']==0 for reason in r['reason'].split(', '))
    flags=Counter(flag for r in moves for flag in r['witnesses'].split())
    per_board=[]
    for r in methods[i]:
        x,y=xy(r);d,u,v=closest(win,x,y)
        known=not wait or (d!='' and d<=closest(wait,x,y)[0])
        z=by_xy[i,x,y]
        per_board.append(dict(id=i,waiver=t['waiver'],method=r['method'],seed=r['seed'],code=short(r),x=x,y=y,dx_mm=z['dx_mm'],dy_mm=z['dy_mm'],
                              abstained=int((x,y)==(0,0)),verified=int(z['verified']==1),selected_mm=z['distance_mm'],nearest_valid_mm=d,nearest_x=u,nearest_y=v,
                              nearest_exact=int(known and d!=''),solution_status='none' if not win and not wait else 'unknown' if not win else 'known',
                              excess_mm=round(z['distance_mm']-closest(win)[0],9) if z['verified']==1 else ''))
    near.extend(per_board)
    d,x0,y0=closest(win)
    base=[r for r in per_board if not r['abstained']]
    exact=not wait or (d!='' and d<=closest(wait)[0])
    coords={xy(r) for r in base}
    a=dict(id=i,ref=t['ref'],other=t['other'],family=t['family'],waiver=t['waiver'],lattice=len(rs),moves=len(moves),
           outline_reject=outcome['outside'],admissible=len(get('inside')),full_drc=len(full),witness_only=outcome['witness'],unresolved_D=outcome['pending'],
           physical_min=len(get('physical')),physical_max=len(get('physical')+missing('physical')),
           feasible_min=len(get('feasible_without_target')),feasible_max=len(get('feasible_without_target')+missing('feasible_without_target')),
           target_removing_native=len(get('pair_clear')),target_removed_drc=len(get('A')),target_drc_unknown=len(get('inside'))-len(full),
           necessary_survivors=len(get('survives')),counts_reduced=len(get('B')),reduced_connected=len(get('C')),gate_D=len(get('D')),screen_E=len(get('E')),
           fully_verified=len(win),verified_upper=len(win)+len(wait),awaiting_repeat=sum(r['D']==1 and r['repeat']=='' for r in full),
           min_verified_mm=d,min_x=x0,min_y=y0,minimum_exact=int(exact and bool(win)),nonzero_proposals=len(coords),
           nearest_from_nonzero_mm=min((r['nearest_valid_mm'] for r in base),default=''),
           best_baseline_mm=min((r['selected_mm'] for r in base if r['verified']),default=''),baseline_solved=int(any(r['verified'] for r in base)),
           task_result='solved' if win else 'unknown' if wait else 'no verified move')
    for field,title in [('inside','admissible'),('pair_clear','pair_clear'),('survives','necessary'),('feasible_without_target','observed_feasible'),('verified','verified')]:
        comps=components(get(field));a[title+'_4']=len(comps);a[title+'_8']=len(components(get(field),True))
    a.update(verified_4_sizes=' '.join(map(str,components(win))),verified_topology_complete=int(not wait),
        witness_pair=flags['pair'],witness_lost_contact=flags['lost'],witness_other_court=flags['other'],witness_copper=flags['copper'],
        drc_target_persists=reasons['target persists'],drc_contact_change=reasons['pad contacts'],drc_open=reasons['opens'],drc_new_markers=reasons['new markers'],
        drc_no_reduction=reasons['no net reduction'],drc_inventory=reasons['inventory'],drc_target_absent_before=reasons['target absent before'])
    assert a['gate_D']<=a['necessary_survivors'] and len(moves)==1680
    assert len(moves)==sum(a[f] for f in ['outline_reject','full_drc','witness_only','unresolved_D'])
    return a
def rewards(obs):
    rs=[];patterns=[]
    for label,sub in [('unwaived',[r for r in obs if not r['waiver']]),('matched',[r for r in obs if r['waiver']])]:
        for scope,s in [('all checked',sub),('phase 0 proposals',[r for r in sub if r['proposals']]),('necessary survivors',[r for r in sub if r['survives']])]:
            for a,b in it.combinations('ABCDE',2):
                counts=Counter((r[a],r[b]) for r in s)
                rs.append(dict(stratum=label,scope=scope,a=a,b=b,n=len(s),a_yes=sum(r[a] for r in s),b_yes=sum(r[b] for r in s),
                               both=counts[1,1],a_only=counts[1,0],b_only=counts[0,1],neither=counts[0,0],disagree=counts[1,0]+counts[0,1],
                               boards_disagree=len({r['id'] for r in s if r[a]!=r[b]})))
            pats=defaultdict(list)
            for r in s:pats[''.join(str(r[k]) for k in 'ABCDE')].append(r)
            for bits,group in sorted(pats.items()):
                e=min(group,key=lambda r:(r['distance_mm'],key(r)))
                patterns.append(dict(stratum=label,scope=scope,ABCDE=bits,n=len(group),boards=len({r['id'] for r in group}),example=e['id'],x=e['x'],y=e['y'],why=e['reason']))
    write(data/'agreement.csv',rs);write(data/'reward_patterns.csv',patterns)
if __name__=='__main__':
    tasks={t['id']:t for t in read(data/'directions.csv') if t['pilot']=='1'}
    assert len(tasks)==14
    masks={r['key']:r['mask'] for r in read(data/'masks.csv')}
    cert=certificate();initial={};repeat={}
    with (data/'checks.jsonl').open() as f:
        for line in f:
            r=json.loads(line);v=r['v'];q=key(v)
            assert q in cert and v['frozen']==hashlib.sha256((p0/'evidence/freeze.json').read_bytes()).hexdigest()
            z=(initial,repeat)[r['repeat']]
            assert q not in z;z[q]=v
    methods=defaultdict(list);by_point=defaultdict(list)
    for r in read(p0/'evidence/proposals.csv'):
        methods[r['id']].append(r);by_point[key(r)].append(r)
        assert key(r) in initial
    by_xy={q:flags_cell(q,s) for q,s in cert.items()}
    points=list(by_xy.values());near=[];results=[]
    for i,t in tasks.items():
        sub=[r for r in points if r['id']==i]
        assert ''.join(str(cert[key(r)]['court_hit']) for r in sub)==masks[t['key']]
        results.append(summary(i,sub))
    write(out/'EXHAUSTIVE_RESULTS.csv',results)
    write(data/'lattice.csv',points);write(data/'nearest.csv',near)
    obs=[r for r in points if r['status']=='checked']
    rewards(obs)
    print('status',Counter(r['status'] for r in points))
    print('checked',len(obs),'D',sum(r['D'] for r in obs),'repeat',sum(r['verified']==1 for r in obs))
    for r in results:print(r['id'].split('__')[-1],*(r[a] for a in ('full_drc','target_removing_native','necessary_survivors','unresolved_D','gate_D','fully_verified','verified_4')))
