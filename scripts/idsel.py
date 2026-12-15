from common import *
S=split(); selected=[]; seen=set();counts=co.Counter();families=co.Counter()
def add(i,n):
    k=(i,n)
    if k in seen:return
    seen.add(k);selected.append(k);counts[i]+=1;families[S[i]['family']]+=1
for t in load(E/'tasks.csv'):add(t['id'],int(t['index']))
qu={'courtyards_overlap':19,'clearance':13,'hole_clearance':7,'starved_thermal':6,'solder_mask_bridge':8,'shorting_items':9,'annular_width':4,'drill_out_of_range':3,'track_width':3,'hole_to_hole':4,'copper_edge_clearance':5,'zones_intersect':4,'footprint_type_mismatch':3,'lib_footprint_issues':2,'invalid_outline':2,'malformed_courtyard':1,'silk_overlap':2,'silk_over_copper':2,'missing_courtyard':1,'items_not_allowed':1,'padstack_invalid':1}
V={i:report(i)['violations'] for i in dev()}
for sub,n in [('kkckrnz',0),('kkckrnz',1),('DuBento',0),('Jana-Marie__ligra',4),('Chrismettal__ESP-Hiro__ESP-Hiro',37),('ChrisChrisLoLo__banime',107),('MAKERSUN',0),('Open-Muscle__OpenMuscle-FlexGrid__OM-FlexGrid-Flex_7a',0),('Pakequis__ProtoConn',0),('Swyter',0)]:
    i=next(i for i in V if i.startswith(sub));add(i,n)
for typ in sorted(qu,key=lambda t:sum(any(v['type']==t for v in vs) for vs in V.values())):
    options=[(i,n) for i,vs in V.items() for n,v in enumerate(vs) if v['type']==typ]
    same=co.Counter(i for i,n in selected if V[i][n]['type']==typ)
    while sum(same.values())<qu[typ]:
        i,n=min((a for a in options if a not in seen),key=lambda a:(same[a[0]],families[S[a[0]]['family']],counts[a[0]],sha((a[0]+str(a[1])).encode())))
        add(i,n);same[i]+=1
rows=[]
for m,(i,n) in enumerate(sorted(selected,key=lambda a:(V[a[0]][a[1]]['type'],a[0],a[1])),1):
    v=V[i][n];rows.append(dict(no=m,id=i,index=n,typ=v['type'],size=S[i]['size']))
    print(m,i.split('__')[0],S[i]['size'],v['description'][:98],'|',' / '.join(a['description'] for a in v['items'])[:130])
table(E/'selection.csv',rows);print(len(rows),len(counts),len(families),co.Counter(x['size'] for x in rows),sum(qu.values()))
