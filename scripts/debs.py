from pathlib import Path
import subprocess as sp,hashlib,concurrent.futures as cf,sys,re
base=Path('work/debs');base.mkdir(parents=True,exist_ok=True)
out=Path('evidence/debs.tsv')
if not out.exists() or not out.stat().st_size:
    req=sp.check_output('apt-get --simulate --no-install-recommends install kicad'.split(),text=True)
    pkgs=re.findall(r'^Inst ([^ ]+) \(([^ ]+)',req,re.M)
    raw=sp.check_output(['apt-cache','show']+[p+'='+v for p,v in pkgs],text=True)
    out.write_text(''.join(a+'\t'+b+'\n' for a,b in re.findall(r'^Filename: (\S+)\nSize: \d+\nMD5sum: \w+\nSHA1: \w+\nSHA256: (\w+)',raw,re.M)))
    assert len(pkgs)==len(out.read_text().splitlines())
def get(line):
    name,sha=line.split();file=base/Path(name).name
    for h in ('archive.ubuntu.com','mirrors.edge.kernel.org','security.ubuntu.com'):
        if file.exists() and hashlib.sha256(file.read_bytes()).hexdigest()==sha:break
        sp.run(['curl','--retry','1','--max-time','600','-fsSL','https://'+h+'/ubuntu/'+name,'-o',str(file)])
    if file.exists() and hashlib.sha256(file.read_bytes()).hexdigest()==sha:return file
    print('FAILED',name,flush=True)
if 'plan' not in sys.argv:
    with cf.ThreadPoolExecutor(7) as pool:
        for f in pool.map(get,out.read_text().splitlines()):
            if f:sp.run(['dpkg-deb','-x',f,'work/kicad'],check=True)
