from common import *
sources=dict(pcbworld='2607.05915v5',place='2602.23540v1',omni='2607.03261v3',evodrc='2607.20019v1',agentdrc='2611.31876v2',aid='2607.22761v1',incremental='https://cwpui.com/doc/c1.pdf',pivot='2402.07872v1',neu='1810.00337v5',les='2211.11260v3',alpha='2506.13131v1',evox='2602.23413v2',dgm='2505.22954v3',hyper='2603.19461v2')
def fetch(k):
    u=sources[k]
    if not u.startswith('https'):u='https://arxiv.org/pdf/'+u
    path=W/'papers'/k
    f=path.with_suffix('.pdf')
    if not f.exists():sp.run(['curl','--retry','2','-fsSL','--max-time','140',u,'-o',f])
    if f.exists() and f.read_bytes()[:4]==b'%PDF':return dict(id=k,url=u,sha256=digest(f))
    print('failed',k,flush=True);return dict(id=k,url=u,sha256='')
if __name__=='__main__':
    (W/'papers').mkdir(exist_ok=True)
    if '--text' in sys.argv:
        import pymupdf
        index=[]
        for r in load(E/'papers.csv'):
            p=W/'papers'/r['id']
            if not r['sha256']:continue
            assert r['sha256']==digest(p.with_suffix('.pdf'))
            with pymupdf.open(p.with_suffix('.pdf')) as doc:
                txt='\n'.join(f'PAGE {i+1}\n{page.get_text()}' for i,page in enumerate(doc))
                p.with_suffix('.txt').write_text(txt)
                index.append(dict(id=r['id'],pages=len(doc),first_text=txt[:100].replace('\n',' ')))
        table(E/'paper_index.csv',index)
    else:
        with cf.ThreadPoolExecutor(4) as pool:table(E/'papers.csv',pool.map(fetch,sources))
