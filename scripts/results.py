from common import *
tasks={r['id']:r for r in load(E/'tasks.csv')}
active={(r['id'],r['index']) for r in load(E/'matching_exclusions.csv') if r['exact']=='1'}
conf={(r['id'],r['x'],r['y']):r['accepted'] for r in load(E/'confirmation.csv')} if (E/'confirmation.csv').exists() else {}
S=split();results=[]
for r in load(E/'proposals.csv'):
    i=r['id'];x,y=int(r['x']),int(r['y']);t=tasks[i]
    path=E/'checks'/i;v=path/f'{x}_{y}'/'verdict.json';d=read(v)
    assert d['frozen']==digest(E/'freeze.json')
    a,b,c=read(path/'0_0/verdict.json')['counts'];f,g,h=d.get('counts',['','',''])
    ex=(i,t['index']) in active
    check=conf.get((i,str(x),str(y)),'')
    result=dict(id=i,family=S[i]['family'],size=S[i]['size'],target_index=t['index'],movable=t['ref'],other=t['other'],method=r['method'],seed=r['seed'],dx_mm=x*.025,dy_mm=y*.025,distance_mm=r['mm'],moved=int(bool(x or y)),states=r['states'],project_pair_exclusion=int(ex),as_shipped_errors=len(report(i)['violations']),refill_errors=a,refill_warnings=b,refill_opens=c,candidate_errors=f,candidate_warnings=g,candidate_opens=h,net_reduction=a-f if f!='' else '',new_markers=sum(j[1] for j in d.get('new',[])),changed_contacts=len(d.get('changed_contacts',[])),target_remaining=d.get('target',''),gate_pass=int(d['accepted']),repeat_pass=check,unwaived_pass=int(d['accepted'] and not ex),reason=('unchanged' if r['method']=='identity' else 'abstained') if x==y==0 else d['reason'],note=r['note'],evidence=str(v))
    for k in ['dx_mm','dy_mm']:result[k]=round(result[k],4)
    results.append(result)
table('BASELINE_RESULTS.csv',results)
summary=[]
for method,seed in dict.fromkeys((r['method'],r['seed']) for r in results):
    rows=[r for r in results if r['method']==method and r['seed']==seed]
    summary.append(dict(method=method,seed=seed,tasks=len(rows),proposed=sum(r['moved'] for r in rows),gate=sum(r['gate_pass'] for r in rows),unwaived=sum(r['unwaived_pass'] for r in rows),repeat=sum(r['repeat_pass']=='True' for r in rows),newly_clean=sum(r['gate_pass'] and r['candidate_errors']==0 for r in rows),gross_delta_but_rejected=sum(r['net_reduction']!='' and r['net_reduction']>0 and not r['gate_pass'] for r in rows)))
table(E/'method_summary.csv',summary)
table(E/'unique_checks.csv',{r['evidence']:r for r in results}.values())
first={r['id'] for r in results if r['method']=='minimum_L2' and r['gate_pass']}
extra={r['id'] for r in results if r['gate_pass']}-first
print('additional',extra)
print('task family count',len(set(r['family'] for r in results)))
print('waivers',[(t['id'],t['index']) for t in tasks.values() if (t['id'],t['index']) in active])
