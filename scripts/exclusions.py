from common import *
out=[]; summary=[]
for i in dev():
    pro=read(folder(i)/'board.kicad_pro')
    ex=pro.get('board',{}).get('design_settings',{}).get('drc_exclusions',[])
    if not ex:continue
    err=report(i)['violations'];rels=[]
    for n,v in enumerate(err):
        uu=[a['uuid'] for a in v['items'] if a['uuid']!='00000000-0000-0000-0000-000000000000']
        if len(uu)<2:continue
        for x in ex:
            s=x if isinstance(x,str) else x[0]
            if all(t in s.split('|')[3:] for t in uu):
                k=s.split('|')[0]
                rels.append(dict(id=i,index=n,kind=v['type'],saved_rule=k,exact=int(k==v['type']),saved=s))
    out+=rels;summary.append(dict(id=i,exclusions=len(ex),active=len(err),pairs=len({r['index'] for r in rels}),exact_pairs=len({r['index'] for r in rels if r['exact']})))
table(E/'matching_exclusions.csv',out);table(E/'exclusions_summary.csv',summary)
print(co.Counter((r['kind'],r['saved_rule']) for r in out));print({k:sum(r[k] for r in summary) for k in list(summary[0])[1:]})
