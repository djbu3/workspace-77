"""Resume in place. Scheduling affects order only. All 1,681 sites per task are queued."""
from env0b import *
import csv, itertools as it, argparse, concurrent.futures as cf, time, fcntl, traceback
p=argparse.ArgumentParser()
p.add_argument('--workers',type=int,default=2)
p.add_argument('--limit',type=int,help='max new nonzero checks from this run')
p.add_argument('--replay',type=Path,help='restrict to a prior lattice snapshot (CSV)')
a=p.parse_args()
lock=open('run.lock','a')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
pts=sorted(it.product(range(-20,21),repeat=2),key=lambda p:(p[0]**2+p[1]**2,p))
all_tasks=list(range(len(tasks)))
# Alternative directions near disputed proposals, a control on each board,
# strict inner disks of the shortest prior wins, then progressively denser grids.
def schedule():
    yield from [(1,-12,0),(7,-3,0),(13,0,-19),(0,0,1),(2,1,-3)]
    for k,xy in enumerate([[(0,3)], [(-20,20)], [(-1,-3)], [(0,-1)], [(1,-5)], [(3,-1)], [(20,-20)], [(-3,-4)], [(-20,20)], [(0,19)], [(0,-2)], [(-5,0)], [(20,20)], [(-1,-18)]]):
        for x,y in xy:yield k,x,y
    for x in [1,-2,2,-4,4,-8,8,-12,12,-16,16,-20,20]:
        yield 13,x,-18
    for x,y in pts:
        if x*x+y*y<4:yield 0,x,y
    for k,x,y in [(2,3,-3),(7,-3,5),(4,-4,-5),(9,10,20),(13,-5,-20),(1,0,1),(6,1,0),(8,1,0),(12,1,0)]:
        yield k,x,y
    for x,y in pts:
        if x*x+y*y<16:
            for k in [5,11]:yield k,x,y
    for x,y in [(0,-1),(0,1),(-1,0),(1,0),(-20,-20),(-20,20),(20,-20),(20,20)]:
        for k in all_tasks:yield k,x,y
    for d in [10,5,2,1]:
        for x,y in pts:
            if x%d==y%d==0:
                for k in all_tasks:yield k,x,y
todo=list(dict.fromkeys(schedule()))
assert len(todo)==len(tasks)*41*41 and all(max(abs(x),abs(y))<=20 for k,x,y in todo)
if a.replay:
    old={(r['id'],int(r['x']),int(r['y'])) for r in j.load(a.replay) if r['status'] in ['reference','checked','outside']}
    todo=[(k,x,y) for k,x,y in todo if (tasks[k]['id'],x,y) in old]
def run(q):
    k,x,y=q
    start=time.monotonic()
    try:
        v=j.check(tasks[k],x,y)
        assert v['id']==tasks[k]['id'] and (v['x'],v['y'])==(x,y) and v['frozen']==j.digest(j.E/'freeze.json')
        print(k,x,y,round(time.monotonic()-start,2),v.get('counts'),v['reason'],flush=True)
    except Exception:
        print('UNRESOLVED',q,traceback.format_exc(),flush=True)
        raise
for k in all_tasks:
    if not (j.E/'checks'/tasks[k]['id']/'0_0/verdict.json').exists():run((k,0,0))
need=[q for q in todo if not (j.E/'checks'/tasks[q[0]]['id']/f'{q[1]}_{q[2]}'/'verdict.json').exists()]
print('new queue',len(need),'limit',a.limit,flush=True)
with cf.ThreadPoolExecutor(a.workers) as pool:
    for _ in pool.map(run,need[:a.limit],buffersize=2*a.workers):pass
