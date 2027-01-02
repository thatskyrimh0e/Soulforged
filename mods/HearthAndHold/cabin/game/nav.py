# Walking maps (navmesh): where followers can go, outside, indoors, up the stairs, and in the hideout.
import struct,math,pickle,numpy as np,triangle
from scipy.spatial import ConvexHull,cKDTree
from shapely.geometry import Polygon,Point,box as sbox,MultiPolygon
from shapely.ops import unary_union
p=struct.pack; U=87.5; ST=.25
class Grid:
    def __init__(s,C,x0,x1,y0,y1,ground=None):   # every solid's bottom and top at every spot
        s.x=np.arange(x0,x1,ST); s.y=np.arange(y0,y1,ST); s.at={}; s.g=ground
        for L in C.values():
            for m,P in L:
                Q=np.array(P); E=np.unique(np.round(ConvexHull(Q).equations,6),axis=0); I=np.where((s.x>=Q[:,0].min())&(s.x<=Q[:,0].max()))[0]; J=np.where((s.y>=Q[:,1].min())&(s.y<=Q[:,1].max()))[0]
                if not len(I) or not len(J): continue
                X,Y=np.meshgrid(s.x[I],s.y[J],indexing='ij'); lo=np.full(X.shape,-99.); hi=np.full(X.shape,99.)
                for a,b,c,d in E:
                    A=a*X+b*Y+d
                    if abs(c)<1e-6: lo[A>1e-6]=99
                    elif c>0: hi=np.minimum(hi,-A/c)
                    else: lo=np.maximum(lo,-A/c)
                for i,j in zip(*np.where(lo<hi)): s.at.setdefault((I[i],J[j]),[]).append((lo[i,j],hi[i,j]))
    def stand(s,n,z):   # height you would stand at coming from height z, or None
        L=s.at.get(n,()); g=s.g(s.x[n[0]],s.y[n[1]]) if s.g else None; t=[h for l,h in L if h<=z+.31]+([g] if g is not None and g<=z+.31 else [])
        if not t: return None
        q=max(t)
        return None if q<z-.36 or any(l<q+1.5 and h>q+.31 for l,h in L) else q
    def flood(s,start,z,skip=[],inside=None):
        n=(int(round((start[0]-s.x[0])/ST)),int(round((start[1]-s.y[0])/ST))); z=s.stand(n,z); assert z is not None,start; Z={n:z}; Q=[n]; sk=unary_union(skip) if skip else None
        while Q:
            a=Q.pop()
            for d in((1,0),(-1,0),(0,1),(0,-1)):
                b=(a[0]+d[0],a[1]+d[1])
                if b in Z or not(0<=b[0]<len(s.x) and 0<=b[1]<len(s.y)): continue
                pt=Point(s.x[b[0]],s.y[b[1]])
                if sk is not None and sk.contains(pt) or inside is not None and not inside.contains(pt): continue
                h=s.stand(b,Z[a])
                if h is not None: Z[b]=h; Q.append(b)
        return Z
    def cells(s,N): h=ST/2+1e-4; return unary_union([sbox(s.x[i]-h,s.y[j]-h,s.x[i]+h,s.y[j]+h) for i,j in N])
def split(dom,zf,pts=1.7):   # polygon -> triangles, keeping its outline exactly
    if dom.geom_type=='Polygon': dom=[dom]
    else: dom=list(dom.geoms)
    VV=[];TT=[];ix={}
    def v(x,y):
        k=(round(x,4),round(y,4)); 
        if k not in ix: ix[k]=len(VV); VV.append((x,y,zf(x,y)))
        return ix[k]
    for D in dom:
        if D.area<.25: continue
        V=[];S=[];H=[]
        for r in[D.exterior,*D.interiors]:
            c=list(r.coords)[:-1]; o=len(V); V+=c; S+=[(o+i,o+(i+1)%len(c)) for i in range(len(c))]
        for r in D.interiors: H.append(Polygon(r).representative_point().coords[0])
        x0,y0,x1,y1=D.bounds; D_=D.buffer(-.55); V+=[(x,y) for x in np.arange(x0+.6,x1,pts) for y in np.arange(y0+.6,y1,pts) if D_.contains(Point(x,y))]
        q=dict(vertices=np.array(V),segments=np.array(S)); 
        if H: q['holes']=np.array(H)
        r=triangle.triangulate(q,'p'); W=r['vertices']
        for t in r['triangles']:
            a,b,c=[W[i] for i in t]; ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            if abs(ar)<1e-4: continue
            i=[v(*W[k]) for k in(t if ar>0 else t[::-1])]; len(set(i))==3 and TT.append(tuple(i))
    return VV,TT
def nearest(Z,G): K=list(Z); T=cKDTree([(G.x[i],G.y[j]) for i,j in K]); H=[Z[k] for k in K]; return lambda x,y:H[T.query((x,y))[1]]
def free(G,Z,keep=None,pad=.10): # the walkable spots as a tidy outline
    a=G.cells(Z); a=a.buffer(-pad,join_style=2); a=a.simplify(.11); return a.buffer(0)
def edges(T):   # who is next to whom
    E={}
    for t,(a,b,c) in enumerate(T):
        for k,(x,y) in enumerate(((a,b),(b,c),(c,a))): E.setdefault((min(x,y),max(x,y)),[]).append((t,k))
    return E
def pack(V,T,parent,links=(),ext={},cov={},cover=b'\0\0\0\0',doors=(),flags={},gridn=None):   # V world units; T vertex triples; ext {(tri,edge):link}
    E=edges(T); N=[[-1]*3 for _ in T]
    for e,L in E.items():
        assert len(L)<=2,('edge shared by',len(L),e)
        if len(L)==2: (a,i),(b,j)=L; N[a][i]=b; N[b][j]=a
    out=p('<II',12,0xA5E9A03C)+parent+p('<I',len(V))+b''.join(p('<3f',*v) for v in V)+p('<I',len(T)); dt={d[0] for d in doors}
    for t,(a,b,c) in enumerate(T):
        f=0x800|(0x400 if t in dt else 0)|flags.get(t,0)
        for k in range(3):
            if (t,k) in ext: assert N[t][k]==-1,(t,k); N[t][k]=ext[t,k]; f|=1<<k
        out+=p('<6h2H',a,b,c,*N[t],f,cov.get(t,0))
    out+=p('<I',len(links))+b''.join(p('<IIh',*l) for l in links)+p('<I',len(doors))+b''.join(p('<hII',t,0xE48B73F3,r) for t,r in doors)+cover
    A=np.array(V); lo,hi=A.min(0),A.max(0); g=gridn or max(1,min(12,int(math.sqrt(len(T))/2))); sx,sy=(hi[0]-lo[0])/g,(hi[1]-lo[1])/g; out+=p('<I8f',g,sx,sy,*lo,*hi)
    B=[(min(A[i][0] for i in t),max(A[i][0] for i in t),min(A[i][1] for i in t),max(A[i][1] for i in t)) for t in T]
    for j in range(g):
        for i in range(g): x0,y0=lo[0]+i*sx,lo[1]+j*sy; L=[k for k,b in enumerate(B) if b[0]<=x0+sx and b[1]>=x0 and b[2]<=y0+sy and b[3]>=y0]; out+=p('<I',len(L))+p('<%dh'%len(L),*L)
    return out
def parse(x):
    nV=struct.unpack_from('<I',x,16)[0]; V=[struct.unpack_from('<3f',x,20+12*i) for i in range(nV)]; q=20+12*nV; nT=struct.unpack_from('<I',x,q)[0]; q+=4; T=[struct.unpack_from('<6h2H',x,q+16*i) for i in range(nT)]; q+=16*nT; ne=struct.unpack_from('<I',x,q)[0]; q+=4; L=[struct.unpack_from('<IIh',x,q+10*i) for i in range(ne)]; q+=10*ne; nd=struct.unpack_from('<I',x,q)[0]; q+=4+10*nd; nc=struct.unpack_from('<I',x,q)[0]; return V,T,L,x[q:q+4+2*nc]
def find(V,T,x,y):
    for t,(a,b,c) in enumerate(T):
        P=[V[a],V[b],V[c]]; s=[(P[(k+1)%3][0]-P[k][0])*(y-P[k][1])-(P[(k+1)%3][1]-P[k][1])*(x-P[k][0]) for k in range(3)]
        if min(s)>=-1e-6: return t
def pieces(T):   # how many separate islands
    E=edges(T); adj={}; 
    for L in E.values():
        if len(L)==2: adj.setdefault(L[0][0],[]).append(L[1][0]); adj.setdefault(L[1][0],[]).append(L[0][0])
    seen=set(); out=[]
    for t in range(len(T)):
        if t in seen: continue
        Q=[t]; seen.add(t); k=0
        while Q:
            a=Q.pop(); k+=1
            for b in adj.get(a,()):
                if b not in seen: seen.add(b); Q.append(b)
        out.append(k)
    return sorted(out,reverse=True)
def outside(C):
    from site_ import D,OX,OY,Z0,FLAT,ground,orig,gm,KEEP,NEWT,YARD,U as _u
    b=D['NAVM']; V,T,L,cover=parse(b[6:6+struct.unpack_from('<H',b,4)[0]]); loc=[((x-OX)/U,(y-OY)/U) for x,y,z in V]; ext={(t,k):T[t][3+k] for t in range(len(T)) for k in range(3) if T[t][6]>>k&1}
    area=FLAT.buffer(.25); rem=[t for t in range(len(T)) if Polygon([loc[i] for i in T[t][:3]]).intersects(area)]
    hole=unary_union([Polygon([loc[i] for i in T[t][:3]]) for t in rem]).buffer(0); parts=hole.geoms if hole.geom_type!='Polygon' else[hole]
    dom=unary_union([Polygon(q.exterior) for q in parts]); kept=set(range(len(T)))-set(rem); inner=[t for t in kept if dom.buffer(-.01).intersects(Polygon([loc[i] for i in T[t][:3]]).buffer(-.02))]; rem+=inner; kept-=set(inner)
    dom=dom.union(FLAT.intersection(dom)); x0,y0,x1,y1=dom.union(FLAT).bounds; G=Grid(C,x0-1,x1+1,y0-1,y1+1,gm)
    stair=sbox(3.55,-2.6,5.2,2.15); dstair=sbox(11.75,4.6,13.25,9.3); Z=G.flood((0,-16),-.45,[stair,dstair]); far=dom.difference(FLAT.buffer(-1))
    ok=free(G,Z); blocked=dom.difference(ok)
    # out in the trees the old outline is kept to the letter: only trunks and walls are cut from it
    rim=dom.exterior if dom.geom_type=='Polygon' else None; wall=unary_union([sbox(*Polygon(P).bounds) for k,Lh in C.items() if k.startswith(('yard_wall','gate_')) for m,P in[(m,[q[:2] for q in P]) for m,P in Lh]]).buffer(.3); trunks=unary_union([Point(k[1],k[2]).buffer(.55,2) for k in KEEP if k[3]]+[Point(t[0],t[1]).buffer(.55,2) for t in NEWT])
    yard=Polygon(YARD); inside=ok.intersection(yard.buffer(.9)); outer=dom.difference(yard.buffer(-.0)).difference(wall).difference(trunks); walk=unary_union([inside.difference(trunks),outer]).buffer(0)
    walk=unary_union([walk,sbox(3.98,-3.3,4.85,-2.6),sbox(12.05,3.9,12.95,4.6)]).difference(unary_union([sbox(3.55,-2.6,5.2,2.15),dstair]))
    zn=nearest(Z,G); inY=yard.buffer(1.); zf=lambda x,y:(zn(x,y) if inY.contains(Point(x,y)) else gm(x,y)); nv,nt=split(walk,zf)
    def sheet(start,z,skip,patch,bb):
        Zz=G.flood(start,z,skip,bb); a=unary_union([free(G,Zz),patch]).difference(unary_union(skip)); return split(a,nearest(Zz,G),1.5)
    parts=[(nv,nt),sheet((-1.9,3.4),3.1,[stair],sbox(3.98,2.15,4.85,2.9),sbox(-5.3,1.0,5.3,7.2)),sheet((12.5,11.5),2.55,[dstair],sbox(12.05,9.3,12.95,9.9),sbox(10.2,9.2,14.8,13.4))]
    # put it all in one map: old triangles keep their numbers, freed numbers are used first
    NV=[(x,y,z+((ground(x,y) or 0)-(orig(x,y) or 0))) for x,y,z in V]; key={(round(a,4),round(b_,4)):i for i,(a,b_) in enumerate(loc)}; used={i for t in kept for i in T[t][:3]}|{T[t][q] for t,k in ext for q in(k,(k+1)%3)}; spare=[i for i in range(len(V)) if i not in used]; NT=[T[t][:3] if t in kept else None for t in range(len(T))]; slots=sorted(rem); snap=cKDTree([loc[i] for i in sorted(used)]); su=sorted(used)
    add=[]
    for s,(vv,tt) in enumerate(parts):
        m=[]
        for x,y,z in vv:
            d,i=snap.query((x,y)); 
            if s==0 and d<2e-3: m.append(su[i]); continue
            k=(s if not(abs(x-3.98)<1e-3 or abs(x-4.85)<1e-3) or 1 else 9,round(x,3),round(y,3)); w=(OX+x*U,OY+y*U,Z0+z*U+2)
            if spare: j=spare.pop(0); NV[j]=w
            else: j=len(NV); NV.append(w)
            m.append(j)
        add.append((vv,m,tt))
    def at(s,x,y):
        vv,m,_=add[s]; i=min(range(len(vv)),key=lambda i:math.hypot(vv[i][0]-x,vv[i][1]-y)); assert math.hypot(vv[i][0]-x,vv[i][1]-y)<.01,(s,x,y,vv[i]); return m[i]
    new=[tuple(m[i] for i in t) for vv,m,tt in add for t in tt]
    for s,x0,x1,ya,yb in((1,3.98,4.85,-2.6,2.15),(2,12.05,12.95,4.6,9.3)): a,b_,c,d=at(0,x0,ya),at(0,x1,ya),at(s,x1,yb),at(s,x0,yb); new+=[(a,b_,c),(a,c,d)]
    for (t,k),l in [q for q in ext.items() if q[0][0] not in kept]:   # a triangle on the cell's border was redrawn: whoever owns that edge now takes its number, so the next cell still finds it
        e={T[t][k],T[t][(k+1)%3]}; own=[n for n in new if e<=set(n)]; assert len(own)==1,('border edge lost',t,len(own),[[(round((NV[i][0]-OX)/U,2),round((NV[i][1]-OY)/U,2)) for i in n] for n in own],[loc[i] for i in e],dom.geom_type,walk.geom_type); n=own[0]; new.remove(n); slots.remove(t); NT[t]=n; del ext[t,k]; ext[t,[kk for kk in range(3) if {n[kk],n[(kk+1)%3]}==e][0]]=l
    for t in new:
        if slots: NT[slots.pop(0)]=t
        else: NT.append(t)
    assert not slots and not spare,(len(slots),len(spare))
    return NV,NT,L,ext,{t:T[t][7] for t in kept},cover,{t:T[t][6]&~0xC07 for t in kept},G,Z
def hideout():
    from place import turn,FSOLID; from solid2 import UC,UF,UPLACE
    F={**FSOLID,**UF}; C={**UC,**{'%s %d'%(g,i):[(m,turn(P,q,a)) for m,P in F[g]] for i,(g,q,a) in enumerate(UPLACE) if g in F}}; G=Grid(C,-12,12.5,-12,8); Z=G.flood((0,1.3),0); v,t=split(free(G,Z),nearest(Z,G),1.5); return [(x*U,y*U,z*U+2) for x,y,z in v],t
