from common import *
import networkx as nx
g=nx.Graph();g.add_nodes_from(M); rows=[]; sig={}
for i,b in M.items():
    d=folder(i); src=read(d/'SOURCE.json'); pcb=d/'board.kicad_pcb'; txt=pcb.read_text()
    parts=re.split(r'\((?:footprint|module)\s+"?',txt)[1:]
    fs=[]; pts=[]; pin=[]; vals=[]; uuids=[]
    for f in parts:
        typ=re.split(r'[\s"]',f,1)[0].split(':')[-1].lower();fs.append(typ)
        v=re.search(r'\((?:property\s+"Value"|fp_text\s+value)\s+"([^"]+)',f)
        vals.append((typ,v[1].casefold() if v else ''))
        xy=re.search(r'\(at\s+([-+.\d]+)\s+([-+.\d]+)',f)
        if xy:pts.append(complex(float(xy[1]),float(xy[2])))
        u=re.search(r'\((?:uuid|tstamp)\s+"?([0-9a-f-]{36})',f)
        if u:uuids.append(u[1])
        pin.append((typ,tuple(sorted(re.findall(r'\(net\s+\d+\s+"([^"]+)"',f.split('\n\t)\n',1)[0])))))
    dist=[tuple(sorted(round(abs(x-y),2) for y in pts if x!=y)[:3]) for x in pts]
    sig[i]=[co.Counter(arr) for arr in (fs,vals,pin,dist,uuids)]
    assert all(src[k]==b[k] for k in ('repo','path','commit','licence'))
    pro=d/'board.kicad_pro';dru=d/'board.kicad_dru';lic=d/Path(src['licence_file']).name
    rows.append(dict(id=i,repo=b['repo'],path=b['path'],upstream=b['commit'],url=src['url'],licence=src['licence'],license_file=lic.name,license_sha=digest(lic),pcb=digest(pcb),pro=digest(pro),dru=digest(dru),source=digest(d/'SOURCE.json'),extras='|'.join(src['extras']),format=re.search(r'\(version\s+(\d+)',txt)[1],layers=b['copper_layers'],width=b['width_mm'],height=b['height_mm'],connections=b['connections'],count=len(fs),manifest=b['footprints'],exceptions=len(read(pro).get('board',{}).get('design_settings',{}).get('drc_exclusions',[]))))
def dice(a,b):return 2*sum((a&b).values())/max(1,a.total()+b.total())
edges=[];pairs=[]
for i,j in itertools.combinations(sorted(M),2):
    a,b=M[i],M[j]
    owner=a['repo'].split('/')[0].lower()==b['repo'].split('/')[0].lower()
    A,B=sig[i],sig[j];f,v,p,u=(dice(A[k],B[k]) for k in [0,1,2,4]);match=len(A[4].keys()&B[4].keys())
    geo=dice(A[3],B[3])
    stem=lambda z:re.sub('[^a-z0-9]','',Path(z['path']).stem.lower())
    same=stem(a)==stem(b) and len(stem(a))>=5
    link=owner or same or match>=2 or f>=.78 or v>=.65 or p>=.5 or geo>=.58 or (geo>=.3 and f>=.48)
    row=dict(i=i,j=j,owner=int(owner),stem=int(same),uuid=match,package=round(f,5),value=round(v,5),pins=round(p,5),geometry=round(geo,5))
    if link:g.add_edge(i,j);edges.append(row)
    pairs.append(row)
splits=[]
for group in nx.connected_components(g):
    label=min(group);h=sha(('phase0-1/'+label).encode())
    s='final' if int(h[:8],16)/2**32<.2 else 'audit'
    for i in sorted(group):splits.append(dict(id=i,family=label,split=s,size=size(M[i]['connections'])))
for p,arr in [('provenance',rows),('split',splits),('edges',edges),('pairs',pairs)]:table(E/(p+'.csv'),arr)
print(co.Counter((x['split'],x['size']) for x in splits),len(set(x['family'] for x in splits)))
print('mismatches',[(x['id'],x['count'],x['manifest']) for x in rows if x['count']!=x['manifest'] or not x['license_sha']])
print('links',[(x['i'],x['j']) for x in edges if not x['owner']][:35])
