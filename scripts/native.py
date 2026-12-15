"""Native board reader and isolated zone refill via KiCad 9's Python module."""
from common import *
import pcbnew as k
def uid(t):return t.m_Uuid.AsString()
def mm(x):return round(x/1e6,6)
def pt(v):return [mm(v.x),mm(v.y)]
def chain(c):return [pt(v) for v in c.CPoints()]
def poly(p):return [[chain(p.COutline(j))]+[chain(p.CHole(j,h)) for h in range(p.HoleCount(j))] for j in range(p.OutlineCount())]
def shape(p,l):
    a=k.SHAPE_POLY_SET()
    p.TransformShapeToPolygon(a,l,0,5000,k.ERROR_OUTSIDE)
    return poly(a)
def box(t):
    b=t.GetBoundingBox()
    return pt(b.GetOrigin())+pt(b.GetEnd())
def graph(b):
    assert b.BuildConnectivity()
    con=b.GetConnectivity()
    inv={};touch={}
    for f in b.GetFootprints():
        inv[uid(f)]=[f.GetReference(),str(f.GetFPID().GetLibItemName()),f.GetValue(),f.GetLayerName(),f.IsLocked(),pt(f.GetPosition())]
        for p in f.Pads():
            inv[uid(p)]=[uid(f),p.GetNumber(),p.GetNetname(),p.GetNetCode()]
            touch[uid(p)]=sorted(uid(t) for t in list(con.GetConnectedTracks(p))+list(con.GetConnectedPads(p)) if uid(t)!=uid(p))
    for t in b.GetTracks():inv[uid(t)]=[t.GetClass(),t.GetNetname(),t.GetNetCode(),pt(t.GetStart()),pt(t.GetEnd()),t.GetWidth(k.F_Cu) if isinstance(t,k.PCB_VIA) else t.GetWidth(),t.GetLayerName(),t.IsLocked()]
    return dict(inventory=inv,contacts=touch)
def export(b):
    out=k.SHAPE_POLY_SET();valid=b.GetBoardPolygonOutlines(out)
    objs={}; sides={k.F_CrtYd:'F',k.B_CrtYd:'B'}
    for f in b.GetFootprints():
        f.BuildCourtyardCaches()
        q=dict(kind='fp',ref=f.GetReference(),value=f.GetValue(),lib=str(f.GetFPID().GetLibItemName()),pos=pt(f.GetPosition()),locked=f.IsLocked(),group=bool(f.GetParentGroup()),layer=f.GetLayerName(),pads=[],court={s:poly(f.GetCourtyard(l)) for l,s in sides.items()})
        objs[uid(f)]=q
        for p in f.Pads():
            q['pads'].append(uid(p))
            objs[uid(p)]=dict(kind='pad',parent=uid(f),ref=f.GetReference(),name=p.GetNumber(),net=p.GetNetname(),pos=pt(p.GetPosition()),box=box(p),layer='*' if p.IsOnLayer(k.F_Cu) and p.IsOnLayer(k.B_Cu) else p.GetLayerName(),drill=pt(p.GetDrillSize()),locked=p.IsLocked(),smd=p.GetAttribute()==k.PAD_ATTRIB_SMD,polygon=shape(p,f.GetLayer()))
        for t in f.GraphicalItems():objs[uid(t)]=dict(kind='graphic',layer=t.GetLayerName(),parent=uid(f),box=box(t))
    for t in b.GetTracks():
        q=dict(kind=t.GetClass(),net=t.GetNetname(),start=pt(t.GetStart()),end=pt(t.GetEnd()),layer=t.GetLayerName(),width=mm(t.GetWidth(k.F_Cu) if isinstance(t,k.PCB_VIA) else t.GetWidth()),locked=t.IsLocked())
        if isinstance(t,k.PCB_VIA):q.update(drill=mm(t.GetDrillValue()),layer='*')
        if isinstance(t,k.PCB_ARC):q['mid']=pt(t.GetMid())
        objs[uid(t)]=q
    for t in b.GetDrawings():
        q=dict(kind='drawing',box=box(t),layer=t.GetLayerName())
        if isinstance(t,k.PCB_SHAPE):q['polygon']=shape(t,t.GetLayer())
        objs[uid(t)]=q
    for z in b.Zones():
        objs[uid(z)]=dict(kind='zone',layer=z.GetLayerName(),net=z.GetNetname(),box=box(z),polygon=poly(z.Outline()),priority=z.GetAssignedPriority(),keepout=z.GetIsRuleArea())
    return dict(objects=objs,valid=valid,outline=poly(out))
def emit(i):
    p=W/'geometry'/(i+'.json')
    if p.exists() and '--force' not in sys.argv:return
    b=k.LoadBoard(str((folder(i)/'board.kicad_pcb').resolve()))
    info=export(b)
    assert len([t for t in info['objects'].values() if t['kind']=='fp'])==M[i]['footprints']
    p.write_text(json.dumps(info,separators=(',',':')))
if __name__=='__main__':
    if sys.argv[1]=='extract':
        (W/'geometry').mkdir(exist_ok=True)
        for i in dev():
            if len(sys.argv)>2 and '--force' not in sys.argv and not any(a in i for a in sys.argv[2:]):continue
            if not M[i]['ref_drv']:continue
            print(i,flush=True)
            try:emit(i)
            except Exception as ex:print('FAIL',i,repr(ex),flush=True)
    elif sys.argv[1]=='refill':
        path=Path(sys.argv[2]).resolve()
        b=k.LoadBoard(str(path));assert b.BuildConnectivity()
        fill=k.ZONE_FILLER(b)
        if b.Zones():assert fill.Fill(b.Zones())
        info=graph(b);dump(path.with_suffix('.graph.json'),info)
        assert k.SaveBoard(str(path),b,True)
