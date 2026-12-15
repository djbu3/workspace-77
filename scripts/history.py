from common import *
from urllib.parse import quote
picks={'OpenLightingProject':[0,1,5],'diminDDL':[3],'Pippadi':[2,3],'niw__':[1],'skot__':[0,11],'transistorfet__z280':[3],'gcormier':[14]}
history=read(E/'history_search.json')
pairs=[]; jobs={}
for key,nums in picks.items():
    h=next(r for r in history if r['board'].startswith(key))
    i=h['board'];assert i in dev()
    for n in nums:
        new,dt,msg,old=h['commits'][n]
        pairs.append(dict(id=i,new=new,old=old,date=dt,subject=msg))
        for a in [new,old,M[i]['commit']]:
            jobs[(i,a)]=W/'history'/i/a
def get(j):
    i,a=j;b=M[i];d=jobs[j]; d.mkdir(exist_ok=True,parents=True)
    row=dict(id=i,rev=a)
    for ext in ['kicad_pcb','kicad_pro','kicad_dru']:
        name=str(Path(b['path']).with_suffix('.'+ext))
        url=f"https://raw.githubusercontent.com/{b['repo']}/{a}/"+quote(name)
        f=d/('board.'+ext)
        if not f.is_file() and not f.with_suffix('.missing').exists():
            c=sp.run(['curl','--retry','2','--max-time','110','-sSL','-o',str(f)+'.tmp','-w','%{http_code}',url],capture_output=True,text=True)
            if c.returncode==0 and c.stdout=='200':Path(str(f)+'.tmp').rename(f)
            elif c.stdout=='404' and ext=='kicad_dru':f.with_suffix('.missing').write_text(url)
            else:print(i,a,ext,c.stdout,c.stderr,flush=True)
        row[ext]=digest(f)
        if a==b['commit']:row[ext+'_pin_match']=int(digest(f)==digest(folder(i)/f.name))
    return row
def run(i,a,rules):
    board=jobs[i,a];r=jobs[i,rules]
    d=E/'history'/i;d.mkdir(exist_ok=True,parents=True)
    name=a[:10]+'_'+rules[:10]
    p=d/(name+'.json')
    if not (board/'board.kicad_pcb').exists() or not (r/'board.kicad_pro').exists():return dict(status='files missing')
    if not p.is_file():
        with tempfile.TemporaryDirectory(dir=W) as tmp:
            t=Path(tmp).resolve()
            for ext in ['kicad_pcb','kicad_pro','kicad_dru']:
                f=(board if ext=='kicad_pcb' else r)/('board.'+ext)
                if f.exists():shutil.copyfile(f,t/f.name)
            cmd=['scripts/k9','pcb','drc','--format','json','--severity-error','--units','mm','-o',p,t/'board.kicad_pcb']
            z=sp.run(cmd,capture_output=True,text=True,timeout=600,env={**os.environ,'K9_HOME':str(t/'cfg')})
            p.with_suffix('.log').write_text(z.stderr+z.stdout)
            if z.returncode:return dict(status='load failed')
    x=read(p);return dict(status='ok',errors=len(x['violations']),opens=len(x['unconnected_items']),types=dict(co.Counter(v['type'] for v in x['violations'])),file=str(p))
def single(pair):
    i,old,new=map(pair.get,['id','old','new'])
    def rules(a):
        p=jobs[i,a];f=p/'board.kicad_pro'
        if not f.exists():return {}
        x=read(f);y=x.get('board',{}).get('design_settings',{})
        return dict(severities=y.get('rule_severities'),rules=y.get('rules'),exclusions=y.get('drc_exclusions'),net=x.get('net_settings'),dru=digest(p/'board.kicad_dru'))
    x,y=map(rules,[old,new]);row=dict(**pair,changed='|'.join(k for k in sorted(set(x)|set(y)) if x.get(k)!=y.get(k)))
    dump(E/('policy_'+new[:10]+'.json'),dict(old=x,new=y))
    for flag,a,r in [('before',old,old),('after',new,new),('new_on_old',new,old)]:
        result=run(i,a,r) if flag!='new_on_old' or row['changed'] else prev
        row.update({flag+'_'+k:v for k,v in result.items()});prev=result
    print(i,new[:8],row.get('before_errors'),row.get('after_errors'),row['changed'],flush=True)
    return row
if __name__=='__main__':
    if 'get' in sys.argv:
        with cf.ThreadPoolExecutor(5) as pool:table(E/'upstream_files.csv',pool.map(get,jobs))
    else:
        for x in load(E/'upstream_files.csv'):
            assert all(digest(jobs[x['id'],x['rev']]/('board.'+ext))==x[ext] for ext in ['kicad_pcb','kicad_pro','kicad_dru'])
        table(E/'history.csv',map(single,pairs))
