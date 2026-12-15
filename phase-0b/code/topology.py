"""Local robustness to discrete perturbations, descriptive only."""
from analyze import *
cells=read(data/'lattice.csv');rows=[];site_rows=[]
for t in read(out/'EXHAUSTIVE_RESULTS.csv'):
    i=t['id'];rs=[r for r in cells if r['id']==i]
    assert all(r['verified']!='' or r['status']=='reference' for r in rs)
    wins={xy(r) for r in rs if r['verified']=='1'}
    fail={xy(r) for r in rs}-wins
    assert len(wins)+len(fail)==1681
    if not wins:continue
    pts=[]
    for x,y in sorted(wins):
        n=sum((x+dx,y+dy) in wins for dx,dy in [(1,0),(0,1),(-1,0),(0,-1)])
        d,a,b=closest(fail,x,y)
        pts.append(dict(id=i,x=x,y=y,accepted_axial_neighbors=n,first_nonpass_mm=d,nearest_nonpass_x=a,nearest_nonpass_y=b,displacement_mm=dist(x*x+y*y)))
    site_rows+=pts
    closest_win=min(pts,key=lambda s:s['displacement_mm'])
    robust=max(pts,key=lambda s:(s['first_nonpass_mm'],-s['displacement_mm']))
    def coord(field):return [r[field] for r in pts]
    rows.append(dict(id=i,waiver=t['waiver'],sites=len(wins),x_min=min(coord('x')),x_max=max(coord('x')),y_min=min(coord('y')),y_max=max(coord('y')),
                     components4=len(components(wins)),components8=len(components(wins,True)),interior=coord('accepted_axial_neighbors').count(4),
                     minima=coord('displacement_mm').count(closest_win['displacement_mm']),min_x=closest_win['x'],min_y=closest_win['y'],
                     min_neighbors=closest_win['accepted_axial_neighbors'],min_radius_mm=closest_win['first_nonpass_mm'],
                     most_interior_x=robust['x'],most_interior_y=robust['y'],max_radius_mm=robust['first_nonpass_mm']))
write(data/'regions.csv',rows);write(data/'verified_sites.csv',site_rows)
