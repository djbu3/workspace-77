from common import *
S=split()
def one(i):
    hold=S[i]['split']=='final'
    out=(W/'sealed' if hold else E)/mode
    out.mkdir(exist_ok=True,parents=True)
    p=out/(i+'.json')
    if not p.is_file() or '--redo' in sys.argv:
        with tempfile.TemporaryDirectory(dir=W) as tmp:
            t=Path(tmp).resolve()
            for f in folder(i).glob('board.kicad_*'):
                if mode=='default' and f.suffix!='.kicad_pcb' or mode=='nodru' and f.suffix=='.kicad_dru':continue
                shutil.copyfile(f,t/f.name)
            args=['scripts/k9','pcb','drc','--format','json','--severity-error','--units','mm']
            if mode=='all':args+=['--all-track-errors']
            if mode=='excluded':args[4:]=['json','--severity-exclusions','--units','mm']
            r=sp.run(args+['-o',p,t/'board.kicad_pcb'],capture_output=True,text=True,timeout=600,env={**os.environ,'K9_HOME':str(t/'cfg')})
            (out/(i+'.log')).write_text(r.stderr+r.stdout)
            if r.returncode!=0 or not p.exists():raise RuntimeError(i,r.stderr)
    d=read(p);assert d['kicad_version']=='9.0.8'
    a,b=len(d['violations']),len(d['unconnected_items'])
    return dict(id=i,reported=M[i]['ref_drv'],errors=a,reported_open=M[i]['ref_open'],opens=b,delta=a-M[i]['ref_drv'],matches=int((a,b)==(M[i]['ref_drv'],M[i]['ref_open'])),sha256=digest(p),**co.Counter(v['type'] for v in d['violations']))
if __name__=='__main__':
    for mode in sys.argv[1:]:
        if mode.startswith('-'):continue
        ids=dev()
        if mode=='original':ids+=sorted(set(M)-set(ids))
        if mode=='nodru':ids=[i for i in ids if (folder(i)/'board.kicad_dru').exists()]
        if mode=='excluded':ids=[x['id'] for x in load(E/'provenance.csv') if x['id'] in ids and int(x['exceptions'])]
        with cf.ThreadPoolExecutor(3) as pool:
            results=[]
            for n,r in enumerate(pool.map(one,ids)):
                results.append(r)
                if n%10==0:print(mode,n,len(ids),flush=True)
        table(E/(mode+'.csv'),[r for r in results if r['id'] in dev()])
        if mode=='original':table(W/'sealed/original.csv',[r for r in results if r['id'] not in dev()])
        stats=dict(boards=len(results),matches=sum(r['matches'] for r in results),errors=sum(r['errors'] for r in results),opens=sum(r['opens'] for r in results),clean=sum(r['errors']==r['opens']==0 for r in results),reported=sum(r['reported'] for r in results))
        dump(E/(mode+'_summary.json'),stats);print(stats,flush=True)
