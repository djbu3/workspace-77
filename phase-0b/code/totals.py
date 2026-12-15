"""Additional board-level and selection-aware summaries. No resampling of cells."""
from analyze import *
summary=read(out/'EXHAUSTIVE_RESULTS.csv');lattice=read(data/'lattice.csv');nearest=read(data/'nearest.csv')
mov=[r for r in lattice if r['status']!='reference']
incidents=[json.loads(line) for line in (data/'interrupted.jsonl').read_text().splitlines()] if (data/'interrupted.jsonl').exists() else []
methods=[];totals={};bounds=[];reasons=[];examples=[];sensitivity=[];diagnoses=[]
raw={}
with (data/'checks.jsonl').open() as f:
    for line in f:
        record=json.loads(line);v=record['v']
        if not record['repeat']:raw[key(v)]=record
def tally(m,k):return sum(r[k]=='1' for r in m)
for index,t in enumerate(summary,1):
    i=t['id'];group=[r for r in mov if r['id']==i]
    checked=[r for r in group if r['status']=='checked']
    at=Counter();errors=Counter();rtypes=Counter()
    for r in checked:
        v=raw[key(r)]['v']
        for (s,c,ids,description),n in v['new']:errors[s,c]+=n
        rtypes.update(set((s,c) for (s,c,ids,description),n in v['new']))
        if r['D']=='0':at.update(v['reason'].split(', '))
    for code,n in sorted(at.items()):reasons.append(dict(id=i,category='gate reason',label=code,moves=n,occurrences=''))
    for (s,c),n in sorted(errors.items()):reasons.append(dict(id=i,category=s,label=c,moves=rtypes[s,c],occurrences=n))
    for w in ('pair','lost','other','copper'):
        affected=[r for r in group if w in r['witnesses'].split() and int(r['inside'])]
        if affected:diagnoses.append(dict(id=i,witness=w,inside_lattice=len(affected),checked=sum(r['status']=='checked' for r in affected)))
    # Remove a whole class of negative witness. Any unmeasured site left
    # without a reason must conservatively be counted as unresolved.
for waiver in ('0','1'):
    label='unwaived' if waiver=='0' else 'matched'
    rs=[r for r in summary if r['waiver']==waiver]
    m=[r for r in mov if r['waiver']==waiver]
    checked=[r for r in m if r['status']=='checked']
    checks=[r for r in nearest if r['waiver']==waiver]
    admissible=[r for r in m if r['inside']=='1'];unmeas=[r for r in admissible if r['status']!='checked']
    for k in 'ABCDE':
        low=tally(checked,k)
        high=low+sum((k in ('A','B')) or (k=='C' and r['physical']!='0') or (k in ('D','E') and r[k]=='' and not(k=='E' and waiver=='1')) for r in unmeas)
        bounds.append(dict(stratum=label,reward=k,admissible=len(admissible),checked=len(checked),lower_yes=low,upper_yes=high))
    for remove in [(),('copper',),('other',),('lost',),('pair',),('copper','other','lost'),('copper','other','lost','pair')]:
        unknown=[r for r in unmeas if not set(r['witnesses'].split())-set(remove)]
        possible={r['id'] for r in unknown}|{r['id'] for r in checked if r['D']=='1'}
        sensitivity.append(dict(stratum=label,discard=' '.join(remove) or 'none',unresolved_sites=len(unknown),task_upper=len(possible),
                                task_lower=sum(bool(int(t['gate_D'])) for t in rs)))
    for code in dict.fromkeys(r['code'] for r in checks):
        sel=[r for r in checks if r['code']==code]
        disps=[float(r['selected_mm']) for r in sel if r['verified']=='1']
        methods.append(dict(stratum=label,code=code,method=sel[0]['method'],seed=sel[0]['seed'],n=len(sel),abstentions=tally(sel,'abstained'),solved=len(disps),
                           at_minimum=sum(r['excess_mm']!='' and float(r['excess_mm'])==0 for r in sel),
                           sum_mm=round(sum(disps),8) if disps else '',max_excess_mm=max((float(r['excess_mm']) for r in sel if r['excess_mm']),default='')))
    totals[label]=dict(n=len(rs),families=len({t['family'] for t in rs}),solved=sum(int(t['fully_verified'])>0 for t in rs),
                      diverse=[t['id'] for t in rs if int(t['nonzero_proposals'])>1],abstain=[t['id'] for t in rs if not int(t['nonzero_proposals'])],
                      positive_displacement_trials=sum(bool(r['proposals']) for r in checked),
                      solved_by_any=sum(t['baseline_solved']=='1' for t in rs),pair_clearable=sum(int(t['target_removing_native'])>0 for t in rs),
                      survive_tasks=sum(int(t['necessary_survivors'])>0 for t in rs),evidence_only=sum(r['status']=='witness' for r in m),
                      first_failures=Counter((r['witnesses'].split() or ['full DRC'])[0] for r in m),
                      checked_counterexamples=Counter(''.join(r[k] for k in 'ABCDE') for r in checked),
                      boards_accepted={k:len({r['id'] for r in checked if r[k]=='1'}) for k in 'ABCDE'},
                      recheck_disagreements=sum(r['repeat']=='0' for r in checked),
                      **{s:sum(int(t[s]) for t in rs) for s in ['lattice','moves','admissible','full_drc','outline_reject','unresolved_D','target_removing_native','target_removed_drc','necessary_survivors','counts_reduced','reduced_connected','gate_D','screen_E','fully_verified','verified_upper','awaiting_repeat','feasible_min','feasible_max']})
for ix,x,y in [(3,0,-3),(1,-7,2),(8,0,-1),(14,0,-18),(11,0,-1),(5,0,-5),(8,0,-5)]:
    t=summary[ix-1];q=(t['id'],x,y);r=next(v for v in mov if key(v)==q)
    v=raw[q]['v']
    examples.append(dict(task=ix,id=q[0],x=x,y=y,ABCDE=''.join(r[k] for k in 'ABCDE'),before=v['before'],after=v['counts'],reason=v['reason'],
                         new=v['new'],changed_contacts=v['changed_contacts'],removed=raw[q].get('removed',[]),drc_sha=raw[q]['drc_sha']))
dump(data/'examples.json',examples)
dump(data/'totals.json',totals)
for f,rs in [('methods',methods),('reward_bounds',bounds),('reasons',reasons),('sensitivity',sensitivity),('witness_checks',diagnoses)]:write(data/(f+'.csv'),rs)
print(totals['unwaived'])
