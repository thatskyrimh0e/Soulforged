# Turns the cabin model into Skyrim SE meshes (.nif) with collision.
import re,sys,math,struct,os,random,numpy as np,json,time
import bpy
from mathutils import Vector as V, Matrix, noise
from mathutils.bvhtree import BVHTree
SRC=open('../cabin4f.py').read(); pre=SRC[:SRC.index('# ---------- shell')]; pre=pre[pre.index('random.seed'):].replace("bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene","")
NW=SRC[:SRC.index("# ================= WING")]; 
exec(pre)
S=1.25; H=10.5
GRP=['x']; PIECES={}; REAL=[False]
def grp(n,real=False): GRP[0]=n; REAL[0]=real
MATMAP={'strawb':'straw','straw2':'straw','brown':'leather','steel':'iron','chairdk':'logdk','ice':'glass','beam':'log','beamdk':'logdk','deckside':'deck','stonebk':'rock','stonecap':'rock','door':'plank','cabdoor':'plank','chair':'deck','poolbed':'rock','hide':'leather'}
SCALE={**{k:(.22,.22) for k in('featred','featblue','featgold')},'blackcloth':(.45,.45),'gold':(.3,.3),'leafy':(.3,.3),**{k:(.35,.35) for k in('bread','apple','cheese','clay','glaze','copper','stew')},'wax':(.4,.4),'silvercloth':(.4,.4),'silver':(.6,.6),'straw':(.8,.8),'dirt':(2.5,2.5),'leather':(.6,.6),'log':(1.7,.85),'logdk':(1.7,.85),'plank':(1.8,.9),'floor':(1.8,.9),'deck':(1.7,.85),'stone':(2.6,2.6),'tile':(2.2,2.2),'rock':(1.7,1.7),'metal':(2,2),'snow':(2.5,2.5),'cabdoor':(1.7,.85),'iron':(.5,.5),'soot':(1,1),'glow':(1,1),'glass':(3,3)}
# Skyrim's own wood: single boards get one painted board, logs and beams use the squared-post part of the farmhouse timber sheet
WALLB=[(.008,.219),(.238,.438),(.465,.676),(.699,.824),(.848,.992)]; FLOORB=[(.006,.137),(.152,.273),(.297,.422),(.438,.570),(.582,.711),(.723,.848),(.867,.992)]
def vanilla(m,uv):   # uv in metres: first along the grain, second across it
    c=[v for f in uv for _,v in f]; lo,w=min(c),max(max(c)-min(c),1e-6)
    if m in('log','logdk'): k=min(.70,w/1.55); o=.02+R(0,.70-k); return [[(o+(v-lo)/w*k,u/1.9) for u,v in f] for f in uv]
    if w<=.55: a,b=random.choice(WALLB if m=='plank' else FLOORB); g=lambda v:a+(v-lo)/w*(b-a)
    else: g=lambda v:v/2.1
    return [[(g(v),u/2.1) if m=='plank' else (u/2.1,g(v)) for u,v in f] for f in uv]
def put(m,vs,fs,uv,smooth=False,norm=False):
    if m in('fire','flame','bulb'): return
    m=MATMAP.get(m,m)
    if not norm and m in('log','logdk','plank','floor','deck'): uv=vanilla(m,uv); norm=True
    if m=='logend' and norm: uv=[[(.836+.265*(u-.5),.848+.265*(v-.5)) for u,v in f] for f in uv]
    m=MATMAP.get(m,m); sx,sy=(1,1) if norm else SCALE.get(m,(1,1)); P=PIECES.setdefault((GRP[0],m),[])
    P.append((np.array(vs,float),[tuple(f) for f in fs],[[(u/sx,v/sy) for u,v in f] for f in uv],smooth,R(.86,1.10)))
def box(m,c,s,rot=None,taper=1,jit=0):   # long pieces get cut up so the baked shading has somewhere to live
    hx,hy,hz=[a/2 for a in s]; L=max(range(3),key=lambda i:s[i]); n=max(1,round(s[L]/1.1)); ou,ov=R(0,50),R(0,50); rot=rot or Matrix.Identity(3); c=V(c); vs=[];fs=[];uv=[]
    for k in range(3):
        for sg in(-1,1):
            ax=[i for i in range(3) if i!=k]; 
            if ax[1]==L: ax.reverse()
            N_=[n if a==L else 1 for a in ax]; o=len(vs); h=(hx,hy,hz)
            for i in range(N_[0]+1):
                for j in range(N_[1]+1):
                    p=[0,0,0]; p[k]=sg*h[k]; p[ax[0]]=(i/N_[0]*2-1)*h[ax[0]]; p[ax[1]]=(j/N_[1]*2-1)*h[ax[1]]
                    if taper!=1 and p[2]>0: p[0]*=taper; p[1]*=taper
                    vs.append(tuple(rot@V(p)+c)); uv.append((p[ax[0]]+ou,p[ax[1]]+ov))
            fl=(sg>0)==((ax[1]-ax[0])%3==1)
            for i in range(N_[0]):
                for j in range(N_[1]): q=[o+i*(N_[1]+1)+j,o+(i+1)*(N_[1]+1)+j,o+(i+1)*(N_[1]+1)+j+1,o+i*(N_[1]+1)+j+1]; fs.append(q if fl else q[::-1])
    put(m,vs,fs,[[uv[i] for i in f] for f in fs])
_log=log
def log(m,a,b,r,n=12,seg=None,wob=.04,r2=None,cap='logend'):
    a,b=V(a),V(b); d=b-a; L=d.length; q=d.to_track_quat('Z','Y').to_matrix(); n=min(n,12 if r>.1 else 8 if r>.05 else 6); seg=seg or max(1,round(L/1.1)); o=R(0,90); r2=r2 or r; vs=[]
    for i in range(seg+1):
        t=i/seg
        for j in range(n): an=6.28318*j/n; rr=(r+(r2-r)*t)*(1+wob*2*noise.noise(V((math.cos(an)*1.3+o,math.sin(an)*1.3,t*L*.9)))); vs.append(tuple(a+q@V((rr*math.cos(an),rr*math.sin(an),t*L))))
    fs=[];uv=[]; C=max(1,round(6.28318*r/.85))*.85/n
    for i in range(seg):
        for j in range(n): k=(j+1)%n; fs.append((i*n+j,i*n+k,i*n+n+k,i*n+n+j)); u0,u1=i*L/seg+o,(i+1)*L/seg+o; uv.append([(u0,j*C),(u0,(j+1)*C),(u1,(j+1)*C),(u1,j*C)])
    put(m,vs,fs,uv,True)
    for e in(0,seg):
        ring=vs[e*n:e*n+n]; f=tuple(range(n)) if e else tuple(range(n))[::-1]; put('logend' if r>.05 else m,ring,[f],[[(.5+.49*math.cos(6.28318*j/n),.5+.49*math.sin(6.28318*j/n)) for j in f]],False,True)
_ball=ball
def ball(m,c,s,n=10,k=7,jit=0,sq=1,rot=None):
    if m=='stone' : m,n,k='rock',min(n,8),min(k,5)
    if m=='snow': n,k=min(n,10),4
    _ball(m,c,s,n,k,jit,sq,rot)
_stones=stones
def stones(org,u,v,w,h,skip=None,t=.16,sz=(.22,.5)):
    if REAL[0]: return _stones(org,u,v,w,h,skip,t,(max(.28,sz[0]),.55))
    org,u,v=V(org),V(u),V(v); n=u.cross(v); g=.15; nx,ny=max(1,round(w/g)),max(1,round(h/g)); gx,gy=w/nx,h/ny; ou,ov=R(0,9),0; on=lambda i,j:0<=i<nx and 0<=j<ny and not(skip and skip((i+.5)*gx,(j+.5)*gy)); T=.07; vs=[];fs=[];uv=[]
    P=lambda a,b,d:tuple(org+u*a+v*b+n*d)
    for j in range(ny):
        i=0
        while i<nx:
            if not on(i,j): i+=1; continue
            k=i
            while k<nx and on(k,j) and k-i<7: k+=1
            a,b,c_,d=i*gx,k*gx,j*gy,(j+1)*gy; o=len(vs); vs+=[P(a,c_,T),P(b,c_,T),P(b,d,T),P(a,d,T)]; fs.append((o,o+1,o+2,o+3)); uv.append([(a+ou,-c_),(b+ou,-c_),(b+ou,-d),(a+ou,-d)]); i=k
    for i in range(nx):
        for j in range(ny):
            if on(i,j):
                for di,dj,(a0,b0),(a1,b1) in((1,0,(1,0),(1,1)),(-1,0,(0,1),(0,0)),(0,1,(1,1),(0,1)),(0,-1,(0,0),(1,0))):
                    if not on(i+di,j+dj): A=((i+a0)*gx,(j+b0)*gy); B_=((i+a1)*gx,(j+b1)*gy); o=len(vs); vs+=[P(*A,T),P(*A,-.1),P(*B_,-.1),P(*B_,T)]; fs.append((o,o+1,o+2,o+3)); uv.append([(A[0]+ou,-A[1]),(A[0]+ou+(.17 if di else 0),-A[1]-(.17 if dj else 0)),(B_[0]+ou+(.17 if di else 0),-B_[1]-(.17 if dj else 0)),(B_[0]+ou,-B_[1])])
    put('stone',vs,fs,uv); m2=[tuple(V(p)-n*(2*(V(p)-org).dot(n))) for p in vs]; put('stone',m2,[f[::-1] for f in fs],[u_[::-1] for u_ in uv])
def barrel(c,rr=.3,h=.85,m='log',lid=True):   # staves, lid, and iron bands that sit just proud of the wood
    n=20; prof=lambda t:rr*(.82+.18*math.sin(math.pi*t)); ring=lambda q,z:[(c[0]+q*math.cos(6.2831853*j/n),c[1]+q*math.sin(6.2831853*j/n),c[2]+z) for j in range(n)]
    def turned(mm,P,du): vs=[v for q,z in P for v in ring(q,z)]; put(mm,vs,[(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for i in range(len(P)-1) for j in range(n)],[[(P[i][1],j*du),(P[i][1],j*du+du),(P[i+1][1],j*du+du),(P[i+1][1],j*du)] for i in range(len(P)-1) for j in range(n)],True)
    turned(m,[(prof(i/10),h*i/10) for i in range(11)],.09)
    if lid: v=ring(rr*.82,h-.03); put('plank',v,[tuple(range(n))],[[(p[0],p[1]) for p in v]])
    for t in(.10,.33,.67,.90): w=.020; z=h*t; turned('iron',[(prof(t-w/h)-.01,z-w),(prof(t-w/h)+.006,z-w),(prof(t+w/h)+.006,z+w),(prof(t+w/h)-.01,z+w)],.05)
# ------------------------------------------------ take just the shell out of the full model
cutp=lambda a,b:SRC[SRC.index(a):SRC.index(b,SRC.index(a))]
sh=cutp('# ---------- shell','# ---------- loft')
for a,g_ in(("for i in range(70):   # floorboards",'floor'),("for s in(-1,1):   # roof",'roof'),("for s in(-1,1):   # side walls",'walls'),("stones((-W+.02,-.2,0)",'stone'),("def gable(",'ends'),("def window(",'front')): assert a in sh,a; sh=sh.replace(a,"grp('%s')\n%s"%(g_,a),1)
sh=sh.replace("box('door',(0,F,1.16),(1.18,.09,2.32)); ","").replace("box('glass',(0,F-.06,1.45),(.72,.02,1.5)); box('door',(0,F-.075,1.45),(.05,.03,1.5)); ball('iron',(.48,F-.1,1.1),(.04,.05,.04))","")
exec(sh); grp('loft'); exec(cutp('# ---------- loft','# ---------- fireplace')); grp('hearth',True); exec(cutp('# ---------- fireplace','# ---------- dormer')); grp('roof'); exec(cutp('# ---------- dormer','# ---------- deck')); grp('deck'); exec(cutp('# ---------- deck','def adir('))
LT=[]; grp('front'); exec(cutp('def dragon(','# --- great room').replace('def dragon','def dragon')) if 0 else None
w_=cutp('# ================= WING','def bunk('); w_=w_.replace("for i in range(38): y=Y0","grp('wingfloor')\nfor i in range(38): y=Y0",1).replace("def wall(a,b,hole","grp('wing')\ndef wall(a,b,hole",1); exec(w_)
grp('winghearth',True); wf=cutp('fx=X0+.15','LT.append((V((X0+1.05').replace("fx=X0+.15\n",""); exec(wf)
grp('bath',True); b_=cutp('bcx,bcy=','stones((Xb+.16,Y1-.2,0)'); b_=b_.replace("ball('poolbed',(bcx,bcy,-.95),(1.6,1.65,.85),30,10,.05)","box('poolbed',(bcx,bcy,-1.12),(3.5,3.6,.2))").replace('for k in range(3):','for k in range(5):').replace('1.5-k*.03','1.5').replace('1.55-k*.03','1.55'); b_=re.sub(r"put\('pool'.*?\n","",b_); b_=re.sub(r"for i in range\(7\): candle.*?\n","",b_); exec(b_); grp('bath'); [box('rock',(-12.2,9.1+(.33+i*.3)/2,-.02-i*.25-.15),(1.1,.33+i*.3,.3)) for i in range(4)]; box('rock',(-13.42,10.5,-.84),(.62,1.5,.48)); box('rock',(-12.2,11.78,-.84),(1.5,.60,.48)); stones((Xb+.16,Y1-.2,0),(0,-1,0),(0,0,1),5.2,2.7,None,.1)
# ---- stable
def needles(c,n,s,m='straw',l=.2):   # loose straw: a low mound plus some stray stalks
    c=V(c); s=V(s)
    if n>400: ball('strawb',c,(s.x,s.y,max(.05,s.z)),14,5,.12)
    for i in range(min(160,n//5)):
        a=R(0,6.283); q=math.sqrt(random.random()); p_=V((c.x+s.x*q*math.cos(a),c.y+s.y*q*math.sin(a),c.z+max(.05,s.z)*math.sqrt(max(0,1-q*q))*(n>400)+.012)); d=R(0,6.283); u=V((math.cos(d),math.sin(d),R(-.1,.25)))*l*.5; w=V((-math.sin(d),math.cos(d),0))*.012; P=[p_-u-w,p_+u-w,p_+u+w,p_-u+w]; U_=[(0,0),(l,0),(l,.03),(0,.03)]; put('strawb',[tuple(x) for x in P],[(0,1,2,3),(3,2,1,0)],[U_,U_[::-1]])
def tuft(*a,**k): pass
def fn(n): return re.search(r'def %s\(.*?\n(?=\S)'%n,SRC,re.S)[0]
for n_ in('curve','dragon','lantern'): exec(fn(n_))
def both(m,vs,fs,uv,sm=False):   # leather with a little thickness, showing from above and below
    n=[V((0,0,0)) for _ in vs]
    for f in fs:
        q=(V(vs[f[2]])-V(vs[f[0]])).cross(V(vs[f[3]])-V(vs[f[1]]))
        for k in f: n[k]+=q
    for d in(1,-1): put(m,[tuple(V(v)+(q.normalized() if q.length>1e-9 else V((0,0,0)))*d*.007) for v,q in zip(vs,n)],[f[::d] for f in fs],[list(u_)[::d] for u_ in uv],sm)
LT=[]; grp('roof'); dragon((0,-8.7,H-.15),(0,-1,0),1.15); grp('stable'); st=cutp('# ================= STABLE','# ---------- land, trees'); st=st.replace("put('brown',vs,","both('brown',vs,"); cut=st.index('# fenced yard'); exec(st[:cut]); grp('fence'); exec(st[cut:])
# ---- close the light gaps around the front and back windows
grp('front'); box('logdk',(0,F,3.25),(10.6,.24,.22)); [box('logdk',((x0+x1)/2,y,z),(x1-x0+.1,.26,.24)) for x0,x1,z0,z1,y in((-4,-1.7,.75,2.55,F),(1.7,4,.75,2.55,F),(-1.1,1.1,1.15,2.45,K)) for z in(z0-.13,z1+.13)]
# ---- what sits underneath: a dark bed under the boards, and a stone footing down to the snow
grp('floor'); box('logdk',(0,.1,-.2),(10.9,14.6,.12))
grp('wingfloor'); box('logdk',(-6.0,10.1,-.16),(8.0,6.0,.08)); [box('rock',c,s_) for c,s_ in(((-12.1,8.1,-.16),(4.4,1.9,.1)),((-12.1,12.5,-.16),(4.4,1.0,.1)),((-14.0,10.5,-.16),(.7,3.2,.1)),((-10.3,10.5,-.16),(1.0,3.2,.1)))]
grp('footing')
for a_,b_ in(((-5.55,-7.2),(5.55,-7.2)),((5.55,-7.2),(5.55,7.3)),((5.55,7.3),(-2,7.3)),((-5.55,7.3),(-5.55,-7.2)),((-1.95,7.2),(-1.95,13.05)),((-1.95,13.05),(-14.35,13.05)),((-14.35,13.05),(-14.35,7.2)),((-14.35,7.2),(-5.5,7.2))): stones((*a_,-1.3),V((*b_,0))-V((*a_,0)) and (V((*b_,0))-V((*a_,0))).normalized(),(0,0,1),math.hypot(b_[0]-a_[0],b_[1]-a_[1]),1.33)
# ------------------------------------------------ shading: how closed-in is each spot?
t0=time.time(); AV=[];AF=[]
for (g_,m),P in PIECES.items():
    if m in('glass','glow'): continue
    for vs,fs,uv,sm,rn in P: o=len(AV); AV+=[tuple(v) for v in vs]; AF+=[tuple(i+o for i in f) for f in fs]
bvh=BVHTree.FromPolygons(AV,AF); rs=np.random.RandomState(1); D=[V(x).normalized() for x in rs.normal(size=(22,3))]
def ao(p,n):
    p=V(p)+V(n)*.03; n=V(n); hit=w=0
    for d in D:
        c=d.dot(n); d2=d
        if c<0: d2=-d; c=-c
        q=bvh.ray_cast(p,d2,1.6); w+=c; 
        if q[3] is not None: hit+=c*(1-q[3]/1.6*.75)
    return 1-.5*hit/w
def mesh(P):   # -> list of vertex arrays, split so each stays under the limit
    out=[];VV=[];TT=[];n0=0
    for vs,fs,uv,sm,rn in P:
        fn=[]; vn=np.zeros_like(vs)
        for f in fs:
            p=vs[list(f)]; nn=np.zeros(3)
            for i in range(len(f)): nn+=np.cross(p[i],p[(i+1)%len(f)])
            l=np.linalg.norm(nn); nn=nn/l if l>1e-12 else np.array((0,0,1.)); fn.append(nn)
            for i in f: vn[i]+=nn*max(l,1e-9)
        vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-9); key={}; aoc={}
        if n0+sum(len(f) for f in fs)>60000: out.append((VV,TT)); VV,TT,n0=[],[],0
        for f,u,n in zip(fs,uv,fn):
            idx=[]
            for i,q in zip(f,u):
                nr=vn[i] if sm else n; k=(i,round(q[0],4),round(q[1],4),tuple(np.round(nr,2)))
                if k not in key:
                    ak=(i,k[3]); aoc.setdefault(ak,None)
                    if aoc[ak] is None: aoc[ak]=ao(vs[i],nr)
                    key[k]=n0; n0+=1; VV.append((*vs[i],*q,*nr,min(1,aoc[ak]*rn)))
                idx.append(key[k])
            for i in range(1,len(idx)-1):
                a,b,c=idx[0],idx[i],idx[i+1]; A,B_,C=[np.array(VV[x][:3]) for x in(a,b,c)]
                if np.linalg.norm(np.cross(B_-A,C-A))>1e-9: TT.append((a,b,c))
    out.append((VV,TT)); return out
def tang(VA,T):
    p=VA[:,:3]; t=VA[:,3:5]; n=VA[:,5:8]; e1=p[T[:,1]]-p[T[:,0]]; e2=p[T[:,2]]-p[T[:,0]]; d1=t[T[:,1]]-t[T[:,0]]; d2=t[T[:,2]]-t[T[:,0]]; det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; det=np.where(abs(det)<1e-12,1e-12,det); tu=(e1*d2[:,1:]-e2*d1[:,1:])/det[:,None]; tv=(e2*d1[:,:1]-e1*d2[:,:1])/det[:,None]; X=np.zeros_like(n); Y=np.zeros_like(n)
    tu/=np.maximum(np.linalg.norm(tu,axis=1,keepdims=True),1e-9); tv/=np.maximum(np.linalg.norm(tv,axis=1,keepdims=True),1e-9)
    for k in range(3): np.add.at(X,T[:,k],tu); np.add.at(Y,T[:,k],tv)
    def orth(x): x=x-n*(x*n).sum(1,keepdims=True); l=np.linalg.norm(x,axis=1,keepdims=True); return np.where(l>1e-6,x/np.maximum(l,1e-6),np.roll(n,1,1))
    return orth(X),orth(Y)
if __name__=='__main__':
    import pickle; out={}
    for (g_,m),P in PIECES.items():
        for VV,TT in mesh(P):
            VA,T=np.array(VV),np.array(TT); tu,tv=tang(VA,T); out.setdefault(g_,[]).append((m,VA,T,tu,tv))
    pickle.dump(out,open('meshes.pkl','wb')); tot=0
    for g_,L in out.items(): n=sum(len(x[2]) for x in L); tot+=n; print(g_,n,'tris',sum(len(x[1]) for x in L),'verts',[x[0] for x in L],'ao %.2f'%np.mean(np.concatenate([x[1][:,8] for x in L])))
    print('total',tot,'%.0fs'%(time.time()-t0))
