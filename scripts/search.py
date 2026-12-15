"""Search sees KiCad geometry only. Emits one integer move or abstains. No access to judge scores."""
from common import *
from tasks import getgeo
import numpy as np, random
from scipy.optimize import milp,Bounds,LinearConstraint
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
import shapely as sh
def union(c):return unary_union([Polygon(x[0],x[1:]) for x in c])
Q=.025;R=20;N=2*R+1
grid=np.asarray(list(itertools.product(range(-R,R+1),repeat=2)))
X,Y=grid.T;dx=X*Q;dy=Y*Q;dist=np.hypot(dx,dy);center=len(X)//2
def mip(bounds,obs,anchors):
    # Integer site coordinates; nonoverlap is a four-way disjunction per AABB.
    # A fixed contact proxy must stay inside its translated pad bounding box.
    low=[-R,-R,0,0];high=[R]*4;ineq=[];cost=[.0001,.00001,1.,1.]
    for j in (0,1):
        for sign in [-1,1]:ineq.append(({j:sign,j+2:-1},0.))
    for x,y,(l,b,r,t) in anchors:
        for j,lo,hi in [(0,x-r,x-l),(1,y-t,y-b)]:
            ineq += [({j:Q},hi+1e-8),({j:-Q},-lo+1e-8)]
    l,b,r,t=bounds
    for a,c,e,f in obs:
        start=len(low);big=1000.
        low+=[0]*4;high+=[1]*4;cost+=[0]*4
        for k,(j,sign,rhs) in enumerate([(0,1,a-r),(0,-1,l-e),(1,1,c-t),(1,-1,b-f)]):
            ineq.append(({j:sign*Q,start+k:big},big+rhs+1e-8))
        ineq.append(({start+k:-1 for k in range(4)},-1))
    mat=np.zeros((len(ineq),len(low)))
    for m,(d,rhs) in enumerate(ineq):
        for j,a in d.items():mat[m,j]=a
    ans=milp(cost,integrality=np.ones(len(low)),bounds=Bounds(low,high),constraints=LinearConstraint(mat,-np.inf,[a for _,a in ineq]),options={'mip_rel_gap':0.0})
    if not ans.success:return center,str(ans.message)
    a,b=np.rint(ans.x[:2]).astype(int);return (a+R)*N+b+R,'optimum of box model'
def solve(t):
    i=t['id'];g=getgeo(i);ob=g['objects'];u=t['uid'];v=t['neighbor'];f=ob[u];side=f['layer'][0]
    mover=union(f['court'][side]);l,b,r,h=mover.bounds
    moved=sh.box(l+dx,b+dy,r+dx,h+dy)
    obs=[];total=np.zeros(len(dx));bad=np.zeros(len(dx),dtype=int)
    for k,o in ob.items():
        if k==u or o['kind']!='fp' or not o['court'][side]:continue
        sh2=union(o['court'][side]);a,c,e,j=sh2.bounds
        if a>r+.501 or c>h+.501 or e<l-.501 or j<b-.501:continue
        obs.append(sh2.bounds)
        area=np.maximum(0,np.minimum(e,r+dx)-np.maximum(a,l+dx))*np.maximum(0,np.minimum(j,h+dy)-np.maximum(c,b+dy))
        if k==v:target=area
        total+=area;bad+=(area>1.e-9)
    anchors=[]
    for pk in f['pads']:
        p=ob[pk];pad=union(p['polygon']);point=Point(p['pos'])
        for o in ob.values():
            if o['kind']!='PCB_TRACK' or o['layer']!=f['layer'] or o['net']!=p['net']:continue
            for xy in (o['start'],o['end']):
                if point.distance(Point(xy))<2 and pad.covers(Point(xy)):anchors.append((*xy,pad.bounds))
    lost=np.zeros(len(dx),int)
    for x,y,(a,c,e,j) in anchors:lost+=((x<a+dx)|(x>e+dx)|(y<c+dy)|(y>j+dy))
    area0=max(.01,(r-l)*(h-b))
    energy=8*(target>1e-9)+3*bad+15*lost+20*(total+target)/area0+dist
    solved=(target<=1e-9)
    def best(ids):
        return min(ids,key=lambda k:(dist[k],X[k],Y[k]),default=center)
    def row(method,idx,examined,why='',seed=''):
        return dict(id=i,method=method,seed=seed,x=int(X[idx]),y=int(Y[idx]),mm=round(float(dist[idx]),6),states=examined,box_contacts=int(bad[idx]),predicted_lost=int(lost[idx]),anchors=len(anchors),target_box_area_mm2=round(float(target[idx]),7),note=why)
    yield row('identity',center,1)
    m=best(np.where(solved)[0]);yield row('minimum_L2',m,len(X),'no separating site' if m==center else '')
    def nei(z):
        return [(x+R)*N+y+R for x in range(max(-R,X[z]-1),min(R,X[z]+1)+1) for y in range(max(-R,Y[z]-1),min(R,Y[z]+1)+1)]
    k=center;seen=set()
    while True:
        nn=nei(k);seen.update(nn);w=min(nn,key=lambda a:energy[a])
        if energy[w]>=energy[k]-1e-10:break
        k=w
    yield row('greedy',k,len(seen))
    for seed in [17,42,91]:
        rng=random.Random(seed);k=a=center;seen={k}
        for z in range(600):
            temp=4*.001**(z/599)
            w=rng.randrange(len(X)) if rng.random()<.12 else rng.choice(nei(k));seen.add(w)
            if energy[w]<energy[k] or rng.random()<math.exp((energy[k]-energy[w])/temp):k=w
            if energy[k]<energy[a]:a=k
        yield row('annealing',a,len(seen),seed=seed)
    m,msg=mip(mover.bounds,obs,anchors);yield row('MILP_L1',m,'',msg)
    # Tetris row scan in a bounded local window. Frozen placements block occupied sites.
    free=(bad==0)&sh.covers(union(g['outline']),moved)
    rbest=[best(np.where((Y==y)&free)[0]) for y in range(-R,R+1)]
    m=best([z for z in rbest if z!=center])
    yield row('Tetris_rows',m,len(X),'no free site' if m==center else '')
if __name__=='__main__':
    assert (E/'freeze.json').exists()
    rows=[]
    for t in load(E/'tasks.csv'):
        r=list(solve(t));rows+=r;print(t['id'],[(z['x'],z['y']) for z in r],flush=True)
    table(E/'proposals.csv',rows)
