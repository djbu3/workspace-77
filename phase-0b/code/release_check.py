from pathlib import Path
import xml.etree.ElementTree as xml, re,csv,json,struct,hashlib
d=Path('phase-0b');G=d/'figures';L=d/'data';r=lambda p:list(csv.DictReader(p.open()))
for md in [*d.glob('*.md'),Path('README.md')]:
 for link in re.findall(r'\]\(([^)]*)\)',md.read_text()):
    if not link.startswith(('https:','http:','#')):assert (md.parent/link.partition('#')[0]).exists(),(md,link)
for name in [f'{n:02d}' for n in range(1,15)]+['14b']:
    root=xml.parse(G/(name+'.svg')).getroot()
    assert len(root.findall('.//{http://www.w3.org/2000/svg}text'))>=32
    p=(G/(name+'.png')).read_bytes()
    assert p[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',p[16:24])==(2464,1880)
t=r(d/'EXHAUSTIVE_RESULTS.csv')
assert len(t)==14 and sum(int(a['unresolved_D']) for a in t)==0
assert sum(int(a['fully_verified']) for a in t)==391
assert sum(int(a['screen_E']) for a in t)==311
assert all(a['gate_D']==a['fully_verified'] and a['verified_4']==a['verified_8']==a['baseline_solved'] for a in t)
points=r(L/'lattice.csv')
assert len(points)==len({(a['id'],a['x'],a['y']) for a in points})==23534
assert all((a['D'] in ('0','1'))==(a['status']!='reference') for a in points)
assert all(a['B']==a['C']==a['A']=='' for a in points if a['status']!='checked')
assert all(a['verified']=='1' and a['repeat']=='1' for a in points if a['D']=='1')
assert sum(a['status']=='checked' for a in points)==1568
assert sum(a['status']=='witness' for a in points)==21665
assert len(r(L/'nearest.csv'))==112
assert len(r(L/'markers.csv'))==166 and len(r(L/'directions.csv'))==190
assert sum(a['second_D']=='1' for a in r(L/'sc1.csv'))==48
assert sum(a['matched_second_third']=='1' for a in r(L/'sc1.csv'))==15
assert all(a['same_graph']=='1' for a in r(L/'attribution.csv'))
assert {a['id'] for a in points}<={a['id'] for a in r(Path('evidence/split.csv')) if a['split']=='audit'}
assert len(r(L/'replication.csv'))==396
assert all(a['same_issue_multiset']==a['same_graph']==a['same_counts']==a['same_raw']=='1' for a in r(L/'replication.csv'))
assert all(a['id'] in {r['id'] for r in t} for a in r(L/'sc1.csv'))
assert len(json.loads((L/'browser.json').read_text()))==2
print('Pass. Figure pairs, labels, links, coverage, checked masks, holdout exclusion, primary and sensitivity outcomes.')
