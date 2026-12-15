from pathlib import Path
import sys,hashlib
root=Path(__file__).resolve().parents[2]
out=root/'phase-0b'
lab=root/'work/lab'
sys.path.insert(0,str(lab/'scripts'))
import judge as j
assert not sys.flags.optimize
assert j.digest(j.E/'freeze.json')=='d48bb091dfaaae2b80c3bad99904eaa25e23aac08571974d6058b62be876bf98'
j.checkfreeze()
tasks=j.load('evidence/tasks.csv')
assert len(tasks)==len({t['id'] for t in tasks})==14
assert all(t['id'] in j.dev() for t in tasks)

def run_check(t,x,y):
    """Retry only a crashed process without a verdict. Preserve prior work and logs."""
    for attempt in range(3):
        i=t['id'];site=f'{x}_{y}'
        logs=j.E/'checks'/i/site
        staged=j.W/'check'/i/site
        if logs.is_dir() and not (logs/'verdict.json').exists():
            dst=j.Path(j.tempfile.mkdtemp(prefix='partial-',dir=lab))
            logs.rename(dst/'logs')
            if staged.exists():staged.rename(dst/'scratch')
        try:return j.check(t,x,y)
        except (RuntimeError,j.sp.TimeoutExpired) as exc:
            if (logs/'verdict.json').exists():raise
            print('CHECK PROCESS FAILED',i,x,y,repr(exc),flush=True)
            with open(out/'data/interrupted.jsonl','a') as log:
                log.write(j.json.dumps(dict(id=i,x=x,y=y,repeat=int('replication' in str(j.E)),reason=str(exc),fill_sha=j.digest(logs/'fill.log'),drc_sha=j.digest(logs/'drc.log')))+'\n')
            if attempt==2:return None
