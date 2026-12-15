from common import *
p=read(W/'collector.json');m={r['id']:r for r in p['boards']};assert set(m)==set(M)
rows=[]
for i,r in M.items():
    b=(folder(i)/'board.kicad_pcb').read_bytes()
    g=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
    rows.append(dict(id=i,local_blob=g,collector_blob=m[i]['blob'],identical=int(g==m[i]['blob']),metadata_match=int(all(m[i][k]==v for k,v in r.items())),extras_match=int(m[i]['extras']==read(folder(i)/'SOURCE.json')['extras'])))
table(E/'collector.csv',rows)
reasons=co.Counter(re.sub(r'\d+','N',b['why'])[:65] for b in p['rejected'])
dump(E/'collector_summary.json',dict(sha256=digest(W/'collector.json'),kept=len(rows),rejected=len(p['rejected']),reasons=dict(reasons),matches={k:sum(r[k] for r in rows) for k in ('identical','metadata_match','extras_match')}))
print(read(E/'collector_summary.json')['matches'],reasons.most_common(6))
