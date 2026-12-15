"""Prioritize the task ceiling, then sample across the support and exhaust it."""
from env0b import *
from predicates import certificate
import argparse, concurrent.futures as cf, time, fcntl, random, traceback
p=argparse.ArgumentParser()
p.add_argument('--workers',type=int,default=2)
p.add_argument('--limit',type=int)
p.add_argument('--diagnostics',action='store_true')
a=p.parse_args()
rows=certificate()
# No overlapping work with the exploratory sweep. One verdict per unique input.
lock=open('run.lock','a')
fcntl.flock(lock,fcntl.LOCK_EX)
def cached(q):
    i,x,y=q
    return (j.E/'checks'/i/f'{x}_{y}'/'verdict.json').exists()
byid={t['id']:t for t in tasks}
ids=list(byid)
assert set(q[0] for q in rows)==set(ids)
for t in tasks:
    if not cached((t['id'],0,0)): j.check(t,0,0)
def evaluate(q):
    i,x,y=q
    st=time.monotonic()
    try:
        v=run_check(byid[i],x,y)
        if not v:return
        assert v['frozen']==j.digest(j.E/'freeze.json') and q==(v['id'],v['x'],v['y'])
        print(ids.index(i),x,y,round(time.monotonic()-st,2),v.get('counts'),v['reason'],flush=True)
    except Exception:
        print('UNRESOLVED',q,traceback.format_exc(),flush=True)
        raise
def queue():
    # Complete the small unresolved unwaived task before increasing density on wins.
    for taskid in [13]:
        for q,r in rows.items():
            if q[0]==ids[taskid] and not r['flags']:yield q
    if a.diagnostics:
        # Exercise negative witnesses where no full DRC exists. No inference
        # from a successful cross-check to a different site.
        classes={}
        for q,r in rows.items():
            if q[1:]==(0,0) or not r['inside'] or not r['flags']:continue
            cls=(q[0],tuple(r['flags']))
            classes.setdefault(cls,[]).append(q)
        for qs in classes.values():
            if not any(cached(q) for q in qs):yield min(qs,key=lambda q:q[1]**2+q[2]**2)
        for k in [2,7]:
            for x,y in [(-10,-15),(-10,0),(-12,8),(-5,16),(12,-5),(0,-20),(-3,-6),(1,-3)]:
                yield ids[k],x,y
    for gap in [5,2,1]:
        for x,y in sorted(j.itertools.product(range(-20,21,gap),repeat=2),key=lambda p:p[0]**2+p[1]**2):
            for i in ids:
                q=(i,x,y)
                if not rows[q]['flags']:yield q
sel=list(dict.fromkeys(queue()))
assert all(q in sel for q,r in rows.items() if not r['flags'])
todo=[q for q in sel if not cached(q)]
print('scheduled after cache',len(todo),'limit',a.limit,'by index',j.co.Counter(ids.index(q[0]) for q in todo),flush=True)
with cf.ThreadPoolExecutor(a.workers) as pool:
    for _ in pool.map(evaluate,todo[:a.limit],buffersize=a.workers*2):pass
