"""Internal consistency checks, without consulting any final-board DRC details."""
from common import *
import judge
from html.parser import HTMLParser
judge.checkfreeze()
assert sp.check_output(['git','-C',C,'rev-parse','HEAD'],text=True).strip()==(E/'commit').read_text().strip()
sp.run(['git','-C',C,'diff','--exit-code','HEAD','--'],check=True,stdout=sp.DEVNULL)
for name in ('original','all','default','nodru','excluded'):
    for r in load(E/(name+'.csv')):
        f=E/name/(r['id']+'.json');assert digest(f)==r['sha256'];a=read(f)
        assert int(r['errors'])==len(a['violations']) and int(r['opens'])==len(a['unconnected_items'])
assert all(digest(W/'debs'/Path(name).name)==h for name,h in (r.split() for r in (E/'debs.tsv').read_text().splitlines()))
for row in load(E/'provenance.csv'):
    d=folder(row['id'])
    for tag in ('pcb','pro','dru'):assert digest(d/('board.kicad_'+tag))==row[tag]
    assert digest(d/row['license_file'])==row['license_sha']
for r in load(E/'papers.csv'):
    assert digest(W/'papers'/(r['id']+'.pdf'))==r['sha256']
cases=load('FAILURE_TAXONOMY.csv')
html=Path('FAILURE_GALLERY.html').read_text()
data=json.loads(html.split('id="data">')[1].split('</script>')[0])
assert len(data)==len(cases)==len({(x['id'],x['index_zero_based']) for x in cases})==100
for x,y in zip(cases,data):
    assert all(str(y[key])==x[key] for key in x)
    assert x['id'] in dev() and x['severity']=='error' and x['reason']
    for k in ['detail','original','experiment']:
        if x[k]:assert Path(x[k]).is_file()
    assert read(x['detail'])['marker']==read(x['original'])['violations'][int(x['index_zero_based'])]
    assert y['graphic'].startswith('<svg') and 'class="itemA' in y['graphic']
    if len(y['parts'])>1:assert 'class="itemB' in y['graphic']
gate=[]
for f in sorted((E/'checks').glob('*/*/verdict.json')):
    v=read(f);i=v['id'];assert i in dev()
    assert v['frozen']==digest(E/'freeze.json')
    w=W/'check'/i/f.parent.name;d=read(f.parent/'drc.json')
    assert v['graph_sha']==digest(w/'board.graph.json') and v['refill_sha']==digest(w/'board.kicad_pcb')
    for ext in ['pro','dru']:
        assert digest(folder(i)/('board.kicad_'+ext))==digest(w/('board.kicad_'+ext))
    ev=[z for z in d['violations'] if z.get('excluded')]
    base=read(f.parent.parent/'0_0'/'drc.json')
    if v['accepted']:
        assert not ev and not any(z.get('excluded') for z in base['violations'])
        assert not d['unconnected_items'] and not base['unconnected_items']
        assert v['inventory_equal'] and not v['changed_contacts'] and not (judge.issue(d)-judge.issue(base))
        assert v['counts'][0]<v['before'][0] and not v['target']
        other=read(E/'replication'/f.relative_to(E))
        assert other['accepted'] and other['raw_sha']==v['raw_sha']
    gate.append(dict(id=i,x=v['x'],y=v['y'],sha=v['raw_sha'],excluded_warnings=sum(z['severity']=='warning' for z in ev),excluded_errors=sum(z['severity']=='error' for z in ev),accepted=v['accepted'],why=v['reason']))
table(E/'gate_audit.csv',gate)
B=load('BASELINE_RESULTS.csv')
assert len(B)==len(load(E/'tasks.csv'))*8
assert len(gate)==len({x['evidence'] for x in B})
for r in B:assert int(r['gate_pass'])==read(r['evidence'])['accepted']
for r in load(E/'history.csv'):
    assert r['id'] in dev()
    for k in ['before','after','new_on_old']:
        a=read(r[k+'_file'])
        assert int(r[k+'_errors'])==len(a['violations'])
assert all(x['kicad_pcb_pin_match'] in ['','1'] and x['kicad_pro_pin_match'] in ['','1'] and x['kicad_dru_pin_match'] in ['','1'] for x in load(E/'upstream_files.csv'))
assert all(not e['issues'] and not e['errors'] for e in read(E/'browser.json'))
print('PASS. Release inputs, provenance, DRC reports, cases, embedded plots, history, project settings, frozen trials and repeated wins agree.')
