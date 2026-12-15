"""Independent stability checks of preselected counterexamples. Outside the denominator."""
from env0b import *
import lzma,json,concurrent.futures as cf
rows=j.read(out/'data/examples.json')
source=j.E
output=source/'counterchecks';output.mkdir(exist_ok=True)
for f in ['split.csv','freeze.json','provenance.csv']:j.shutil.copyfile(source/f,output/f)
if not (output/'original').exists():(output/'original').symlink_to('../original')
scratch=j.W/'counterchecks';scratch.mkdir(exist_ok=True)
if not (scratch/'geometry').exists():(scratch/'geometry').symlink_to('../geometry')
j.W=scratch;j.E=output
# Distinct matched and unwaived positive controls already received independent
# replays in confirm.py. Here we check only the rejected counterexamples.
jobs=[(r['id'],r['x'],r['y']) for r in rows if r['ABCDE'][3]=='0']
def group(t):
    i=t['id'];moves=[(x,y) for a,x,y in jobs if a==i]
    if not moves:return []
    records=[]
    for x,y in [(0,0)]+moves:
        run=run_check(t,x,y)
        assert run
        location=Path('checks')/i/f'{x}_{y}'
        v=j.read(source/location/'verdict.json')
        same=lambda k:run.get(k)==v.get(k)
        assert same('raw_sha')
        fp=(output/location/'drc.json')
        raw=j.read(fp)
        assert j.counts(raw)==run['counts'] and j.hits(raw,t)==run['target']
        rec=dict(id=i,x=x,y=y,same_counts=int(same('counts')),same_marker_multiset=int(j.issue(j.read(source/location/'drc.json'))==j.issue(raw)),
                 same_target=int(same('target')),same_contacts_delta=int(same('changed_contacts')),same_decision=int(same('accepted')),same_reason=int(same('reason')),
                 errors=run['counts'][0],warnings=run['counts'][1],opens=run['counts'][2],reason=run['reason'],digest=j.digest(fp))
        records.append((rec,run,fp))
        print(rec,flush=True)
    return records
with cf.ThreadPoolExecutor(2) as pool:records=sum(pool.map(group,tasks),[])
j.table(out/'data/counterchecks.csv',[r for r,v,f in records])
with lzma.open(out/'data/counterchecks.xz','wb',preset=2) as arc:
    for r,v,f in records:
        buf=f.read_bytes()
        arc.write((json.dumps(dict(v=v,nbytes=len(buf)),sort_keys=True)+'\n').encode()+buf)
