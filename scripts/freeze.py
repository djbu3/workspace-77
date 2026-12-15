from common import *
files=[Path('scripts')/f for f in ['common.py','k9','judge.py','native.py','tasks.py']]+[E/p for p in ['split.csv','commit','provenance.csv','tasks.csv','debs.tsv','requirements.txt']]+[W/'kicad/usr'/f for f in ['bin/kicad-cli','lib/kicad/_pcbnew.kiface','lib/python3/dist-packages/_pcbnew.so']]
for t in load(E/'tasks.csv'):
    i=t['id'];files.extend([W/'geometry'/(i+'.json'),E/'original'/(i+'.json')])
assert all(p.is_file() for p in files)
out=E/'freeze.json';frozen={str(p):digest(p) for p in files}
if out.exists():assert read(out)==frozen
else:dump(out,frozen)
print('Gate',digest(out))
