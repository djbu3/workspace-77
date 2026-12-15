"""Interpret individual negative witnesses. A survivor has *no* implied outcome."""
import csv
from pathlib import Path
data=Path(__file__).resolve().parents[1]/'data'
def key(r):return (r['id'],int(r['x']),int(r['y']))
def keyed(filename):
    with (data/filename).open() as f:
        rows=list(csv.DictReader(f))
        out={key(r):r for r in rows}
        assert len(out)==len(rows)
        return out
def certificate():
    rows=keyed('native.csv')
    outside=keyed('outline.csv')
    copper=keyed('copper.csv')
    assert set(rows)==set(outside) and len(rows)==23534 and len(copper)==3362
    for q,r in rows.items():
        r.update(copper.get(q,{'copper_witness':'','rule':''}))
        r['inside']=int(outside[q]['inside'])
        r['court_hit']=int(r['court_hit'])
        r['flags']=[name for name,flag in [('outside',not r['inside']),('pair',r['court_hit']),('lost',r['lost_edges']),('other',r['additional_pairs']),('copper',r['copper_witness'])] if flag]
    return rows
