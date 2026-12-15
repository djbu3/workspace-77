"""Diagnostic only. Re-run CLI DRC on identical normalized files at varying path lengths.
No reranking or substitution of gate outcomes.
"""
from env0b import *
import json,lzma
t=tasks[13];i=t['id']
assert i=='ziteh__moco__moco-sc1'
records=[];rows=[]
for n in [1,2,3,4,5,8,12,16,21,32]:
    pair=[]
    for y in (0,-18):
        where=Path('check')/i/f'0_{y}'
        src=j.W/'counterchecks'/where
        ref=j.read(j.E/'counterchecks'/'checks'/i/f'0_{y}'/'verdict.json')
        d=j.W/'path_control'/('s'*n)/where
        d.mkdir(exist_ok=True,parents=True)
        board=d/'board.kicad_pcb'
        report=d/'drc.json'
        for suffix in ('pcb','dru','pro'):
            name='board.kicad_'+suffix
            if (src/name).exists():j.shutil.copyfile(src/name,d/name)
            if suffix!='pcb':assert j.digest(d/name)==j.digest(j.folder(i)/name)
        assert j.digest(board)==ref['refill_sha']
        if not report.exists():
            j.sp.run(['scripts/k9','pcb','drc','--format','json','--units','mm','--severity-all','--all-track-errors','-o',report,board],
                     check=True,capture_output=True,timeout=600,env={**j.os.environ,'K9_HOME':str((d/'cfg').resolve())})
        raw=j.read(report)
        assert j.digest(board)==ref['refill_sha'] and j.counts(raw)==ref['counts'] and j.hits(raw,t)==ref['target']
        rows.append(dict(prefix_length=n,y=y,board_path=str(board),board_sha=j.digest(board),project_sha=j.digest(d/'board.kicad_pro'),
                         drc_sha=j.digest(report),width_ids='|'.join(' '.join(sorted(p['uuid'] for p in v['items'])) for v in raw['violations'] if v['type']=='connection_width')))
        records.append((n,y,report))
        pair.append(j.issue(raw))
    delta=pair[1]-pair[0]
    for r in rows[-2:]:r['new_keys']=int(delta.total())
    print(n,delta.total(),[r['width_ids'][:6] for r in rows[-2:]],flush=True)
j.table(out/'data/path_control.csv',rows)
with lzma.open(out/'data/path_control.xz','wb',preset=2) as arc:
    for n,y,report in records:
        blob=report.read_bytes()
        arc.write((json.dumps(dict(prefix_length=n,y=y,nbytes=len(blob)))+'\n').encode()+blob)
