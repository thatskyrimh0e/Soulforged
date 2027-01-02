# the same pretend player, in the hidden level
import math,numpy as np; from scipy.spatial import ConvexHull; from place import turn,FSOLID; from solid2 import *
F_={**FSOLID,**UF}; C={**UC,**{'%s %d'%(g,i):[(m,turn(P,q,a)) for m,P in F_[g]] for i,(g,q,a) in enumerate(UPLACE) if g in F_}}
EQ=[(g,m,ConvexHull(np.array(P)).equations) for g,L in C.items() for m,P in L]
def inside(q): return [g for g,m,E in EQ if (E[:,:3]@q+E[:,3]<1e-6).all()]
def down(x,y,z):   # floor under a point
    best=None
    for g,m,E in EQ:
        a=E[:,0]*x+E[:,1]*y+E[:,3]; c=E[:,2]; lo,hi=-99,99
        for A,c_ in zip(a,c):
            if abs(c_)<1e-9: 
                if A>1e-6: lo=99
            elif c_>0: hi=min(hi,-A/c_)
            else: lo=max(lo,-A/c_)
        if lo<hi and hi<=z+1e-6 and (best is None or hi>best[0]): best=(hi,g)
    return best or (-.45,'snow')
RAD=.27; TALL=1.5; STEP=.3   # player in cabin metres (x1.25 in game)
def walk(name,P):
    z=down(P[0][0],P[0][1],P[0][2])[0]; x,y=P[0][:2]; err=None
    for tx,ty in P[1:]:
        n=max(1,int(math.hypot(tx-x,ty-y)/.05)); 
        for i in range(1,n+1):
            a,b=x+(tx-x)*i/n,y+(ty-y)*i/n; nz=down(a,b,z+STEP)[0]
            if nz<z-.35: err='falls at %.2f %.2f from %.2f to %.2f'%(a,b,z,nz); break
            z=nz
            for k in range(8):
                for h in(.4,.9,TALL):
                    c=inside(np.array((a+RAD*math.cos(k*.785),b+RAD*math.sin(k*.785),z+h)))
                    if c: err='blocked at %.2f %.2f %.2f by %s'%(a,b,z+h,c)
            if err: break
        if err: break
        x,y=tx,ty
    print('OK ' if not err else 'BAD',name,err or 'ends at height %.2f'%z); return not err

ok=[walk('secret door, down the steps, into the armory',[(0,LY0+.75,4),(0,Y0+.6),(0,-2.2),(1.3,-1.9),(1.3,1.3),(0,1.3),(-1.3,1.3),(-1.3,5.0),(1.3,5.0),(1.3,1.3)]),walk('and back up',[(0,-2.2,1),(0,LY0+.75)]),walk('cellar',[(0,1.3,1),(-5.9,1.3),(-5.9,3.4),(-8.9,3.6),(-9.0,.6),(-7.0,-.7),(-5.9,.3),(-5.9,1.3),(-3,1.3)]),walk('workshop',[(0,1.3,1),(5.9,1.3),(5.9,3.7),(7.0,3.4),(7.0,2.35),(9.3,2.3),(9.4,-.3),(9.3,-1.3),(9.3,-.1),(7.0,-.3),(5.9,1.3)])]
for n,a_,b_,z in(('armory wall',(3,2.5),(7,2.5),1),('cellar end',(-8,1),(-13,1),1),('workshop end',(8,-1.3),(13,-1.3),1),('far wall',(0,5),(0,8),1),('door at the top',(0,-9),(0,-11.5),4),('display case',(-2,3.5),(2,3.5),.5),('stairwell side',(0,-6),(2,-6),2.5),('forge',(8,3.6),(10.5,3.6),.5),('enchanting table',(6.5,1.1),(8,1.1),.5)):
    hit=any(inside(np.array((a_[0]+(b_[0]-a_[0])*t,a_[1]+(b_[1]-a_[1])*t,z))) for t in np.linspace(0,1,300)); print('OK ' if hit else 'BAD','stops you:',n); ok.append(hit)
from works import WORK
for g,q,a in UPLACE:
    if g in WORK and WORK[g][1][0][2]==0:
        for m in WORK[g][1]: x,y,_=turn([(m[0]/87.5,m[1]/87.5,0)],q,a)[0]; c=[k for h in(.5,1.,1.5) for k in inside(np.array((x,y,q[2]+h)))]; c=[k for k in c if g!='grindstone']; print('OK ' if not c else 'BAD','room to work at',g,c,(round(x,2),round(y,2))); ok.append(not c)
# nothing may overlap a neighbour or poke through a wall
bad=[]; 
for i,(g,q,a) in enumerate(UPLACE):
    for m,P in F_.get(g,[]):
        c=np.array(turn(P,q,a)).mean(0); w=[x for x in inside(c) if x!='%s %d'%(g,i)]; w and bad.append((g,q,w))
print('overlaps',bad); print('ALL GOOD' if all(ok) and not bad else 'PROBLEMS')
