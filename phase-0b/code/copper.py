"""Native pad/track witnesses for just R2 and R44, under scripts/k9 py."""
from pathlib import Path
import csv,sys,json,itertools,collections
sys.path.insert(0,str(Path('scripts').resolve()))
import native as n
import pcbnew as k
out=Path('../../phase-0b/data')
tasks=n.load('evidence/tasks.csv')
data=n.load(out/'native.csv')
rows=[]
# Exact UUID pairs with a raw KiCad violation in the archived probe set.
tests={2:[('2','130f4ff1-94c1-48f9-b61e-33d8acaaa14b'),('2','bb62851a-b0f4-4ac3-93e2-763373381102'),
          ('1','3caa7901-505a-4453-9c7e-915e914f14a6'),('1','bb62851a-b0f4-4ac3-93e2-763373381102')],
       7:[('1','8da6a969-feba-4be4-b4af-bb1b4bfa8113')]}
for ix,tests0 in tests.items():
    t=tasks[ix];i=t['id']
    assert i in n.dev()
    b=k.LoadBoard(str((n.folder(i)/'board.kicad_pcb').resolve()))
    f=next(f for f in b.GetFootprints() if n.uid(f)==t['uid'])
    assert f.GetLayer()==k.F_Cu and not f.IsNetTie()
    pos=k.VECTOR2I()
    pro=n.read(n.folder(i)/'board.kicad_pro')
    design=pro['board']['design_settings']
    assert not design.get('drc_exclusions')
    eps=b.GetDesignSettings().GetDRCEpsilon()
    assert eps==500
    kinds={'hole_clearance'} if ix==7 else {'clearance','shorting_items'}
    ref=n.read(n.E/'checks'/i/'0_0/drc.json')
    for kind in kinds:
        assert design['rule_severities'][kind]=='error'
        assert sum(v['type']==kind for v in ref['violations'])<199
    if ix==2:
        assert not (n.folder(i)/'board.kicad_dru').exists()
        assert {r['clearance'] for r in pro['net_settings']['classes']}=={0.2}
    else:
        assert design['rules']['min_hole_clearance']==.25
    items=[]
    for num,v in tests0:
        a=next(p for p in f.Pads() if p.GetNumber()==num);p=n.uid(a)
        q=next(c for c in b.GetTracks() if n.uid(c)==v)
        assert a.GetNetname()!=q.GetNetname() and a.FlashLayer(k.F_Cu) and not a.IsFreePad()
        assert not any({p,v}=={m['uuid'] for m in z['items']} and z['type'] in kinds for z in ref['violations'])
        if ix==2:
            assert q.GetClass()=='PCB_TRACK' and q.GetLayer()==k.F_Cu
            B=q.GetEffectiveShape(k.F_Cu)
        else:
            assert isinstance(q,k.PCB_VIA) and q.IsOnLayer(k.F_Cu)
            B=q.GetEffectiveHoleShape()
        items.append((p,v,a.GetEffectiveShape(k.F_Cu),B))
    left=[]
    for r in data:
        if r['id']!=i:continue
        x,y=int(r['x']),int(r['y'])
        witnesses=[]
        for p,v,A,B in items:
            a=A.Clone();a.Move(k.VECTOR2I(25000*x,25000*y))
            u,w=(a,B) if ix==7 or p<v else (B,a)
            if u.Collide(w,(200000 if ix==2 else 250000)-eps,None,pos):
                witnesses.append(p+'/'+v)
        if not witnesses and not r['lost_edges'] and not int(r['court_hit']):left.append((x,y))
        rows.append(dict(id=i,x=x,y=y,rule='hole_clearance' if ix==7 else 'clearance_or_short',copper_witness=' '.join(witnesses)))
    print(i, 'unresolved',len(left),left[:15],flush=True)
n.table(out/'copper.csv',rows)
