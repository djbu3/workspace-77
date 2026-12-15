from common import *
S=split(); audit=dev(); A=set(audit)
def freq(lst):return dict(co.Counter(lst))
def nums(a):return dict(boards=len(a),repos=len({M[i]['repo'] for i in a}),families=len({S[i]['family'] for i in a}),size=freq(S[i]['size'] for i in a))
def count(i,mode='original'):return len(report(i,mode)['violations'])
orig={i:count(i) for i in audit}
pr=load(E/'provenance.csv')
assert all(r['pro'] and r['license_sha'] and r['count']==r['manifest'] for r in pr)
cross=[r for r in load(E/'pairs.csv') if S[r['i']]['split']!=S[r['j']]['split']]
assert all(S[r['i']]['split']==S[r['j']]['split'] for r in load(E/'edges.csv'))
assert not ({M[i]['repo'].split('/')[0].lower() for i in A}&{M[i]['repo'].split('/')[0].lower() for i in set(M)-A})
T=co.Counter();tb=co.Counter();warninglogs=co.Counter()
for i in audit:
    x=report(i);T.update(v['type'] for v in x['violations']);tb.update({v['type'] for v in x['violations']} | set())
    st=(E/'original'/(i+'.log')).read_text()
    if 'substituting' in st:warninglogs['substitutions']+=1
    if 'Failed to remove lock' in st:warninglogs['lock_cleanup']+=1
    if 'Error:' in st and 'Failed to remove lock' not in st:warninglogs['other_errors']+=1
table(E/'types.csv',[dict(type=k,errors=v,boards=tb[k]) for k,v in T.most_common()])
arms={}
for mode in ['default','nodru','all']:
    if not (E/(mode+'.csv')).is_file():continue
    ids=[x['id'] for x in load(E/(mode+'.csv'))]
    arms[mode]=dict(boards=len(ids),normal=sum(orig[i] for i in ids),changed=sum(count(i,mode)!=orig[i] for i in ids),counterfactual=sum(count(i,mode) for i in ids),clean=sum(count(i,mode)==0 for i in ids),clean_flips=sum((count(i,mode)==0)!=(orig[i]==0) for i in ids),opens=sum(len(report(i,mode)['unconnected_items']) for i in ids))
controls=[]
for i in audit:
    r=dict(id=i,reported=M[i]['ref_drv'],original=orig[i])
    for k in ['nodru','default','all','repeat1','repeat2','repeat3','withfont']:
        if (E/k/(i+'.json')).exists():r[k]=count(i,k)
    controls.append(r)
table(E/'controls.csv',controls)
ex=load(E/'exclusions_summary.csv');t=load('FAILURE_TAXONOMY.csv');tasks=load(E/'tasks.csv');hist=load(E/'history.csv');rc=load(E/'refill.csv')
def changes(key):
    return freq('fall' if int(r[key])<int(r['before_errors']) else 'rise' if int(r[key])>int(r['before_errors']) else 'unchanged' for r in hist)
exc=freq(v['severity'] for p in (E/'excluded').glob('*.json') for v in read(p)['violations'])
families={r['family'] for r in t}
res=dict(corpus=nums(M),audit=nums(A),final=nums(set(M)-A),licences=freq(r['licence'] for r in pr),layers=freq(r['layers'] for r in pr),format=freq(r['format'] for r in pr),dru=sum(bool(r['dru']) for r in pr),edges=len(load(E/'edges.csv')),cross_pairs=len(cross),max_cross_dice={k:max(float(r[k]) for r in cross) for k in ['package','value','geometry','pins','uuid']},reports=read(E/'original_summary.json'),reported_clean=sum(b['ref_drv']==0 for b in M.values()),audit_error_boards=sum(x>0 for x in orig.values()),audit_errors=sum(orig.values()),audit_issues=len(T),warnings=warninglogs,control_results=arms,exclusions={k:sum(int(r[k]) for r in ex) for k in ['exclusions','pairs','exact_pairs']},waiver_boards=len(ex),excluded_reports=exc,taxonomy=dict(cases=len(t),**nums({r['id'] for r in t}),n_types=len(set(r['type'] for r in t)),category=freq(r['category'] for r in t),markers_per_band=freq(r['size'] for r in t),width=[min(float(r['width_mm']) for r in t),max(float(r['width_mm']) for r in t)],height=[min(float(r['height_mm']) for r in t),max(float(r['height_mm']) for r in t)],exact=sum(int(r['rule_and_pair_in_exclusions']) for r in t)),trial=dict(courtyard_boards=tb['courtyards_overlap'],courtyards=T['courtyards_overlap'],eligible_pairs=len(load(E/'eligible.csv')),distinct_targets=len(set((x['id'],x['index']) for x in load(E/'eligible.csv'))),**nums([r['id'] for r in tasks]),unique_moves=sum(int(r['moved']) for r in load(E/'unique_checks.csv')),unwaived_boards=len(set(r['id'] for r in load('BASELINE_RESULTS.csv') if r['project_pair_exclusion']=='0'))),history=dict(searched=len(read(E/'history_search.json')),pairs=len(hist),sources=len(set(r['id'] for r in hist)),filesets=len(load(E/'upstream_files.csv')),changed=sum(bool(r['changed']) for r in hist),own=changes('after_errors'),old_rules=changes('new_on_old_errors')),refill=dict(cases=len(rc),vanished=sum(r['match_id']==r['match_description_position']=='0' for r in rc),new=sum(int(r['new_by_description_position'])>0 for r in rc),clean=sum(r['after']=='0' for r in rc)))
dump(E/'stats.json',res);print(json.dumps(res))
