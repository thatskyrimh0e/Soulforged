# Our own horse movements, worked out from how a horse moves (no keyframes from any other animation). numpy only.
# Skeleton: {'bones':[names],'parents':[..],'t':[[x,y,z]..],'q':[[x,y,z,w]..]}. The horse faces +Y, Z is up, left is -X.
import numpy as np
rad=np.radians
def rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def q2m(q): x,y,z,w=np.array(q,float)/np.linalg.norm(q); return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def m2q(m):
    K=np.array([[m[0,0]-m[1,1]-m[2,2],0,0,0],[m[0,1]+m[1,0],m[1,1]-m[0,0]-m[2,2],0,0],[m[0,2]+m[2,0],m[1,2]+m[2,1],m[2,2]-m[0,0]-m[1,1],0],[m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],m.trace()]])/3
    return np.linalg.eigh(K)[1][:,-1]
def keys(K,period=1.):   # smooth loop through (when, value) points, without overshoot
    K=sorted(K); x=np.array([k[0] for k in K],float); y=np.array([k[1] for k in K],float); x=np.r_[x[-1]-period,x,x[0]+period]; y=np.r_[y[-1],y,y[0]]; h=np.diff(x); d=np.diff(y)/h; n=len(x); m=np.zeros(n)
    for i in range(1,n-1):
        if d[i-1]*d[i]>0: a,b=2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i]=(a+b)/(a/d[i-1]+b/d[i])
    m[0]=m[-2]; m[-1]=m[1]
    def f(u):
        u=(u-x[1])%period+x[1]; i=min(max(np.searchsorted(x,u,'right')-1,0),n-2); t=(u-x[i])/h[i]; return (2*t**3-3*t*t+1)*y[i]+(t**3-2*t*t+t)*h[i]*m[i]+(-2*t**3+3*t*t)*y[i+1]+(t**3-t*t)*h[i]*m[i+1]
    return f
LEG={'LF':('HorseLScapula','HorseLHumerus','HorseLRadius','HorseLMetacarpus','HorseLPhalangesManus','HorseLFrontHoof'),'RF':('HorseFrontRLegScapula','HorseFrontRLegHumerus','HorseFrontRLegRadius','HorseFrontRLegMetacarpus','HorseFrontRLegPhalangesManus','HorseFrontRLegFrontHoof'),
 'LH':('HorseLFemur','HorseLTibia','HorseLLargeCannon','HorseLPhalanxPrima','HorseLRearHoof'),'RH':('HorseRFemur','HorseRTibia','HorseRLargeCannon','HorseRPhalanxPrima','HorseRRearHoof')}
class Rig:
    def __init__(s,sk):
        s.n=sk['bones']; s.p=sk['parents']; s.t=np.array(sk['t'],float); s.L=[q2m(q) for q in sk['q']]; s.i={b:k for k,b in enumerate(s.n)}; s.B=[]; s.b=[]
        for k,p in enumerate(s.p): s.B.append(s.L[k] if p<0 else s.B[p]@s.L[k]); s.b.append(s.t[k] if p<0 else s.b[p]+s.B[p]@s.t[k])
def yz(v): return np.array([0,v[1],v[2]])
def ang(v): return np.arctan2(v[2],v[1])
def solve(G,rig,ph):   # one moment of the gait -> local turns for every bone, plus where everything ended up
    n,i=rig.n,rig.i; D=[None]*len(n); W=[None]*len(n); P=[None]*len(n); S={'short':{}, 'flex':{}}; turn=G.body(ph); move=turn.pop('move'); loc=G.loc; done={b for v in LEG.values() for b in v}
    def place(k,d): D[k]=d; W[k]=d@rig.B[k]; p=rig.p[k]; P[k]=(rig.t[k] if p<0 else P[p]+W[p]@loc.get(n[k],rig.t[k]))+(move if n[k]=='Horse_COM' else 0)
    for k,b in enumerate(n):
        if b in done: continue
        a=turn.get(b); d=np.eye(3) if rig.p[k]<0 else D[rig.p[k]]
        place(k,d if a is None else d@(rz(rad(a[2]))@ry(rad(a[1]))@rx(rad(a[0]))))
    for L,bs in LEG.items():
        K=[i[b] for b in bs]; front=L[1]=='F'; g=G.leg(L,ph); hoof,hp,pp=g['hoof'],rad(g['hoofpitch']),rad(g['pastern']); par=rig.p[K[0]]; root=P[par]+W[par]@rig.t[K[0]]
        seg=[yz(rig.b[K[j+1]]-rig.b[K[j]]) for j in range(len(K)-1)]; side=[(rig.b[K[j+1]]-rig.b[K[j]])[0] for j in range(len(K)-1)]; fet=hoof-rx(pp)@(rig.b[K[-1]]-rig.b[K[-2]]); want=fet.copy(); ab=0.
        for _ in range(6):
            if front:
                sc=rad(g['scapula']); sh=root+rx(sc)@seg[0]; c=rad(g['carpus']); low=seg[2]+rx(-c)@seg[3]; v=yz(want-sh); d=np.linalg.norm(v); l1,l2=np.linalg.norm(seg[1]),np.linalg.norm(low); m=min(max(d,abs(l1-l2)+.01),l1+l2-.001); S['short'][L]=d-m
                e=np.arccos(np.clip((l1*l1+m*m-l2*l2)/(2*l1*m),-1,1)); a1=ang(v)-e; hv=l1*np.array([0,np.cos(a1),np.sin(a1)]); r=ang(v*m/d-hv)-ang(low); A=[sc,a1-ang(seg[1]),r,r-c]; S['flex'][L]=(np.degrees(A[1]-sc),np.degrees(r-A[1]),np.degrees(c))
            else:
                v=yz(want-root); d=np.linalg.norm(v); kk=G.hock; ln=lambda s:seg[0]+rx(-s)@seg[1]+rx(-s+kk*s)@seg[2]; lo,hi=rad(-22),rad(95); S['short'][L]=max(0,d-np.linalg.norm(ln(lo)))
                for _ in range(40):
                    mi=(lo+hi)/2
                    if np.linalg.norm(ln(mi))>d: lo=mi
                    else: hi=mi
                s=lo; a=ang(v)-ang(ln(s)); A=[a,a-s,a-s+kk*s]; S['flex'][L]=(np.degrees(a),np.degrees(s),np.degrees(kk*s))
            R=ry(ab); q=root.copy()
            for a,b0,x0 in zip(A,seg,side): q=q+R@(rx(a)@b0+np.array([x0,0,0]))
            er=fet-q; h=max(20,root[2]-fet[2]); ab-=er[0]/h; want=want+yz(er)
        place(K[0],np.eye(3)); R=ry(ab)
        for k,a in zip(K,A): place(k,R@rx(a))
        place(K[-2],R@rx(pp)); place(K[-1],rx(hp)); S[L]=P[K[-1]]; S['miss_'+L]=np.linalg.norm(P[K[-1]]-hoof)
    Lo=[W[k] if rig.p[k]<0 else W[rig.p[k]].T@W[k] for k in range(len(n))]; T=[rig.t[k]+(move if n[k]=='Horse_COM' else 0) if n[k] not in loc else loc[n[k]] for k in range(len(n))]
    return Lo,T,P,W,S
def bake(G,rig,frames):   # every frame; the last one is the first again, so it loops cleanly
    Q=np.zeros((frames,len(rig.n),4)); T=np.zeros((frames,len(rig.n),3)); I=[]
    for f in range(frames):
        Lo,t,P,W,S=solve(G,rig,(f/(frames-1))%1.); I.append((P,W,S)); T[f]=t
        for k,m in enumerate(Lo): q=m2q(m); Q[f,k]=-q if (q@(Q[f-1,k] if f else np.array(G.q0[k])))<0 else q
    return Q,T,I
