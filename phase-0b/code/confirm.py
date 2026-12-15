"""Mirror scripts/replicate.py with a new configuration and reference per task.
A separate process owns the second cache, so it cannot supply proposals.
"""
from env0b import *
import concurrent.futures as cf, fcntl,sys,time
lock=open('confirm.lock','a')
fcntl.flock(lock,fcntl.LOCK_EX)
source=j.E
output=source/'replication';output.mkdir(exist_ok=True)
for f in ['split.csv','freeze.json','provenance.csv']:
    j.shutil.copyfile(source/f,output/f)
if not (output/'original').exists():(output/'original').symlink_to('../original')
scratch=j.W/'replication';scratch.mkdir(exist_ok=True)
if not (scratch/'geometry').exists():(scratch/'geometry').symlink_to('../geometry')
j.W=scratch;j.E=output
byid={t['id']:t for t in tasks}
def confirm(first):
    v=run_check(byid[first['id']],first['x'],first['y'])
    if not v:return
    print(first['id'],first['x'],first['y'],v['accepted'],v['counts']==first['counts'],v['raw_sha']==first['raw_sha'],v['reason'],flush=True)
known=set()
def batch():
    wins=[]
    for i,t in byid.items():
        for f in sorted((source/'checks'/i).glob('*/verdict.json')):
            if f in known:continue
            try:v=j.read(f)
            except j.json.JSONDecodeError:continue
            known.add(f)
            if not v['accepted']:continue
            if not (output/'checks'/i/f.parent.name/'verdict.json').exists():
                j.check(t,0,0)
                wins.append(v)
    with cf.ThreadPoolExecutor(1 if '--follow' in sys.argv else 2) as pool:
        list(pool.map(confirm,wins))
if '--follow' in sys.argv:
    # End automatically once the primary process has released its lock.
    primary=open('run.lock','a')
    while True:
        batch()
        try:fcntl.flock(primary,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:time.sleep(25)
        else:break
batch()
