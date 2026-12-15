"""Blind replay of every gate-accepted translation with a new config and independent reference."""
from common import *
import judge
judge.checkfreeze()
output=E/'replication';output.mkdir(exist_ok=True)
for f in ['split.csv','freeze.json','provenance.csv']:
    shutil.copyfile(E/f,output/f)
if not (output/'original').exists():(output/'original').symlink_to('../original')
scratch=W/'replication';scratch.mkdir(exist_ok=True)
if not (scratch/'geometry').exists():(scratch/'geometry').symlink_to('../geometry')
judge.W=scratch;judge.E=output
rows=[]
for t in load(E/'tasks.csv'):
    i=t['id']
    for f in sorted((E/'checks'/i).glob('*/verdict.json')):
        first=read(f)
        if not first['accepted']:continue
        base=judge.check(t,0,0);second=judge.check(t,first['x'],first['y'])
        row=dict(id=i,x=first['x'],y=first['y'],same_raw=first['raw_sha']==second['raw_sha'],same_counts=first['counts']==second['counts'],accepted=second['accepted'],reason=second['reason'])
        print(row,flush=True);rows.append(row)
table(E/'confirmation.csv',rows)
