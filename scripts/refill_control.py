"""Native KiCad zone regeneration sensitivity. Distinct from the placement trial."""
from common import *
def semantic(v):
    return (v['type'],tuple(sorted((t['description'],t['pos']['x'],t['pos']['y']) for t in v['items'])))
def identity(v):return (v['type'],tuple(sorted(t['uuid'] for t in v['items'])))
def one(r):
    i=r['id'];assert i in dev()
    pre=report(i);target=pre['violations'][int(r['index'])]
    sub=W/'refill'/i;d=E/'refill'/i
    for p in (sub,d):p.mkdir(exist_ok=True,parents=True)
    pcb=sub/'board.kicad_pcb'
    def cmd(args,log):
        p=sp.run(['scripts/k9']+args,capture_output=True,text=True,env={**os.environ,'K9_HOME':str((sub/'home').resolve())},timeout=600)
        (d/log).write_text(p.stdout+p.stderr);assert p.returncode==0
    if not (d/'drc.json').exists():
        for f in folder(i).glob('board.kicad_*'):shutil.copyfile(f,sub/f.name)
        cmd(['py','scripts/native.py','refill',pcb],'fill.log')
        for k in ('pro','dru'):
            f=folder(i)/('board.kicad_'+k)
            if f.exists():shutil.copyfile(f,sub/f.name)
            assert digest(f)==digest(sub/f.name)
        cmd(['pcb','drc','--format','json','--severity-error','--units','mm','-o',d/'drc.json',pcb],'drc.log')
    aft=read(d/'drc.json')
    def differences(k):return (co.Counter(k(v) for v in aft['violations'])-co.Counter(k(v) for v in pre['violations'])).total()
    row=dict(no=r['no'],id=i,rule=target['type'],before=len(pre['violations']),after=len(aft['violations']),opens=len(aft['unconnected_items']),match_id=int(any(identity(z)==identity(target) for z in aft['violations'])),match_description_position=int(any(semantic(z)==semantic(target) for z in aft['violations'])),new_by_id=differences(identity),new_by_description_position=differences(semantic),refilled_sha=digest(pcb))
    print(row,flush=True);return row
if __name__=='__main__':
    todo=[r for r in load(E/'selection.csv') if int(r['no']) in [13,14,16,50,52,88,89,90,91,92,93]]
    table(E/'refill.csv',map(one,todo))
