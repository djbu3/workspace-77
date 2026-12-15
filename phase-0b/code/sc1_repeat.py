"""Post-hoc sensitivity. Keep the second reference from the rejected-control audit.
Run all moco-sc1 survivors on it, then recheck all secondary passes once more
in a third independently refilled cache. Never pool with the primary experiment.
"""
from env0b import *
from predicates import certificate,key
import concurrent.futures as cf,lzma,json
t=tasks[13];i=t['id']
assert i=='ziteh__moco__moco-sc1'
oldE,oldW=j.E,j.W
points=[(x,y) for (board,x,y),s in certificate().items() if i==board and not s['flags']]
assert len(points)==75
def trial(sub,pts):
    j.E=oldE/sub;j.W=oldW/sub
    for z in [j.E,j.W]:z.mkdir(exist_ok=True)
    for f in ['split.csv','freeze.json','provenance.csv']:j.shutil.copyfile(oldE/f,j.E/f)
    if not (j.E/'original').exists():(j.E/'original').symlink_to('../original')
    if not (j.W/'geometry').exists():(j.W/'geometry').symlink_to('../geometry')
    def run(p):
        x,y=p
        v=run_check(t,x,y)
        assert v and v['raw_sha']==j.read(oldE/'checks'/i/f'{x}_{y}'/'verdict.json')['raw_sha']
        print(sub,x,y,v['accepted'],v['reason'],flush=True)
        return v
    run((0,0))
    with cf.ThreadPoolExecutor(2) as pool:records=list(pool.map(run,pts))
    return [(v['x'],v['y']) for v in records if v['accepted']]
wins=trial('counterchecks',points)
if wins:trial('third',wins)
print('second passes',len(wins),flush=True)
