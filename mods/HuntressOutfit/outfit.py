# The hunter's outfit, built on the measured body. +y front, +x wearer's right (left side of the picture).
import numpy as np,math,pickle,random
from body import T,L,nrm,TH,TC,LH,LC,TR,LR
P_={}; GRP=['top']; rnd=random.Random(5); D=math.radians; A=np.array; un=lambda v:v/(np.linalg.norm(v)+1e-12)
TG={}; TAG=['']; META={}
def put(m,vs,fs,uv,c=None): TG.setdefault((GRP[0],m),[]).append(TAG[0]); P_.setdefault((GRP[0],m),[]).append((A(vs,float),fs,uv,A(c,float) if c is not None else np.ones(len(vs))))
def grid(m,P,UV,C=None,flip=False,wrap=False):   # P[i][j]; i along, j across
    n,k=len(P),len(P[0]); I=lambda i,j:i*k+j; fs=[];uv=[]
    for i in range(n-1):
        for j in range(k-1):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; q=q[::-1] if flip else q; fs.append([I(*t) for t in q]); uv.append([UV[a][b] for a,b in q])
    put(m,[p for r in P for p in r],fs,uv,[c for r in C for c in r] if C else None)
Tt=lambda z,a:T(z,a,1); BTOP=50.6; BT=lambda z:.40*(1/(1+math.exp((z-BTOP-.3)/.35)))+.10*math.exp(-((z-11.6)/3.5)**2)
def LB(z,a,s):   # leg with the boot on it
    p=L(z,a,s,1); c=L(z,a,s,1)-L(z,a+math.pi,s,1); c=c/(np.linalg.norm(c)+1e-9); return p+c*BT(z)
Lr=lambda z,a:LB(z,a,1); Ll=lambda z,a:LB(z,a,-1)
def cr(pts,n):   # smooth path through points
    p=A(pts,float); p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(p)-2):
        for k in range(n): t=k/n; a,b,c,d=p[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[p[-2]]
def onto(f,z,a,dv):   # slide from (z,a) by a small 3d step, staying on the body
    fz=(f(z+.2,a)-f(z-.2,a))/.4; fa=(f(z,a+.02)-f(z,a-.02))/.04; s=np.linalg.lstsq(np.c_[fz,fa],dv,rcond=None)[0]; return z+s[0],a+s[1]
PRO=[(-1,0),(-1,.75),(-.93,1),(-.5,1.05),(0,1.08),(.5,1.05),(.93,1),(1,.75),(1,0)]
def strap(m,f,pts,w,off=.25,th=.22,n=8,tile=4,taper=0,smooth=True):   # leather strap lying on the body; pts are (height,angle in degrees)
    q=cr([(z,D(a)) for z,a in pts],n) if smooth else [(z,D(a)) for z,a in pts]; C=[f(z,a) for z,a in q]; N=[nrm(f,z,a) for z,a in q]
    N=[un(sum(N[max(0,i-1):i+2])) for i in range(len(N))]; P=[];U=[];K=[];l=0
    for i,(z,a) in enumerate(q):
        t=un(C[min(i+1,len(C)-1)]-C[max(i-1,0)]); s=un(np.cross(t,N[i])); l+=np.linalg.norm(C[i]-C[i-1]) if i else 0; ww=w/2*(1-taper*max(0,(i/(len(q)-1)-.85)/.15)**2); r=[]
        for u,h in PRO: zz,aa=onto(f,z,a,s*u*ww); b=f(zz,aa); b=b*.6+(C[i]+s*u*ww)*.4; r.append(b+N[i]*(off+h*th))
        P.append(r); U.append([(l/(tile*w),.5+u/2*.98) for u,h in PRO]); K.append([.45,.8,1,.92,.9,.92,1,.8,.45])
    grid(m,P,U,K); return [(c+n_*(off+th),n_,un(C[min(i+1,len(C)-1)]-C[max(i-1,0)])) for i,(c,n_) in enumerate(zip(C,N))]
def panel(m,f,a0,a1,lo,hi,off=.22,th=.2,nu=24,nv=10,sc=14,shade=None,puff=0):   # shaped leather piece
    P=[];U=[];K=[]
    for i in range(nu+1):
        a=D(a0+(a1-a0)*i/nu); z0,z1=lo(math.degrees(a)),hi(math.degrees(a)); r=[];u_=[];k_=[]
        for j in range(-1,nv+2): t=min(1,max(0,j/nv)); z=z0+(z1-z0)*t; e=min(t,1-t,i/nu,1-i/nu); o=off-.1 if j in(-1,nv+1) else off+th*min(1,.55+e*9)+puff*math.sin(math.pi*t); p=f(z,a)+nrm(f,z,a)*o; r.append(p); u_.append((a*9/sc,z/sc)); k_.append((.55+.45*min(1,e*7))*(shade(math.degrees(a),t) if shade else 1))
        P.append(r);U.append(u_);K.append(k_)
    grid(m,P,U,K,flip=a1<a0)
def tube(m,pts,r,n=7,sc=6,closed=False,c=1):
    p=[A(q,float) for q in pts]; k=len(p); R=[];U=[];l=0; up=None
    for i in range(k):
        t=un(p[(i+1)%k]-p[i-1]) if closed else un(p[min(i+1,k-1)]-p[max(i-1,0)])
        if up is None: up=un(np.cross(t,A((.31,.52,.79))))
        up=un(up-t*np.dot(up,t)); s=np.cross(t,up); l+=np.linalg.norm(p[i]-p[i-1]) if i else 0; rr=r(i/(k-1)) if callable(r) else r
        R.append([p[i]+(up*math.cos(6.2831853*j/n)+s*math.sin(6.2831853*j/n))*rr for j in range(n+1)]); U.append([(l/sc,j/n*.25) for j in range(n+1)])
    if closed: R.append(R[0]); U.append([(l/sc+.1,b) for a,b in U[0]])
    grid(m,R,U,[[c]*(n+1)]*len(R),flip=True)
class Fr:   # a little stage standing on the body: x right as you look at it, y up, z outwards
    def __init__(s,p,n,up=(0,0,1),roll=0):
        s.n=un(A(n)); u=A(up,float); u=un(u-s.n*np.dot(u,s.n)); x=np.cross(u,s.n); c,q=math.cos(D(roll)),math.sin(D(roll)); s.x=x*c+u*q; s.y=u*c-x*q; s.p=A(p,float)
    def __call__(s,x,y,z=0): return s.p+s.x*x+s.y*y+s.n*z
def on(f,z,a,off=.5,up=(0,0,1),roll=0): return Fr(f(z,D(a))+nrm(f,z,D(a))*off,nrm(f,z,D(a)),up,roll)
def ring(m,F,R,r,x=0,y=0,z=0,n=28,tilt=0,sx=1,k=8): tube(m,[F(x+R*sx*math.cos(t),y+R*math.sin(t)*math.cos(D(tilt)),z+R*math.sin(t)*math.sin(D(tilt))) for t in[6.2831853*i/n for i in range(n)]],r,k,closed=True)
def lathe(m,F,prof,x=0,y=0,z=0,n=12,ax='z',sc=5,bend=0,sq=1,uvd=0):   # prof [(radius,height)]; ax z: out of the body, y: downwards
    R=[];U=[]
    for i,(r,h) in enumerate(prof):
        row=[]
        for j in range(n+1): t=6.2831853*j/n; c,s=r*math.cos(t),r*math.sin(t)*sq; row.append(F(x+c,y+s,z+h) if ax=='z' else F(x+c+bend*h*h,y-h,z+s))
        R.append(row); U.append([(.5+r*math.cos(6.2831853*j/n)*uvd,.5+r*math.sin(6.2831853*j/n)*uvd) if uvd else (j/n,h/sc+r*.1) for j in range(n+1)])
    grid(m,R,U,flip=ax=='z' or False)
def rivet(F,x,y,r=.28,m='brass',z=0): lathe(m,F,[(r*1.15,-.05),(r*1.1,.05),(r*.85,r*.38),(r*.45,r*.6),(.001,r*.68)],x,y,z,10)
def eyelet(F,x,y,r=.30,m='brass',z=0): ring(m,F,r,.10,x,y,z+.03,14,k=6); lathe('dark',F,[(r*.95,.02),(.001,.01)],x,y,z,10)
def fang(F,x,y,l=3.4,r=.5,m='bone',z=.35,bend=.02,cap='brass'): lathe(m,F,[(r*.86,0),(r,l*.15),(r*.86,l*.42),(r*.55,l*.72),(r*.22,l*.93),(.001,l)],x,y,z,10,'y',4,bend); lathe(cap,F,[(.001,-.34),(r*.5,-.32),(r*1.0,-.05),(r*1.16,.12),(r*1.10,.42),(r*.98,.5)],x,y,z,10,'y',4); ring(cap,F,.20,.07,x,y+.5,z,12,k=5)
def spike(F,x,y,l,r,m='silver',z=.35): lathe(m,F,[(.001,-.2),(r*.6,-.15),(r*.6,.1),(r*1.15,.2),(r,.45),(r*.7,l*.6),(.001,l)],x,y,z,8,'y',4); ring(m,F,.16,.055,x,y+.33,z,10,k=5)
def buckle(F,w,h,m='brass',x=0,y=0,z=.1): P=[]; [P.append(F(x+w/2*(abs(math.cos(t))**.35)*math.copysign(1,math.cos(t)),y+h/2*(abs(math.sin(t))**.35)*math.copysign(1,math.sin(t)),z)) for t in[6.2831853*(i+.5)/28 for i in range(28)]]; tube(m,P,.15,7,closed=True); tube(m,[F(x-w/2,y,z+.02),F(x,y,z+.17),F(x+w/2+.06,y,z+.14)],.10,6)
def chain(pts,m='brass',s=.62,r=.075):   # links along a path
    p=[A(q,float) for q in pts]; d=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(p,p[1:])])]; k=max(2,int(d[-1]/(s*.74)))
    for i in range(k): at=lambda q:A([np.interp(q,d,[v[c] for v in p]) for c in range(3)]); l=d[-1]*(i+.5)/k; t=un(at(min(d[-1],l+.1))-at(max(0,l-.1))); u=un(np.cross(t,A((.2,.9,.1)))); v=np.cross(t,u); u=u*math.cos(i*1.5708+.5)+v*math.sin(i*1.5708+.5); c=at(l); tube(m,[c+t*s*.5*math.cos(q)+u*s*.30*math.sin(q) for q in[6.2831853*j/10 for j in range(10)]],r,5,closed=True)
def sag(a,b,d,out=.0,n=12): a,b=A(a),A(b); return [a+(b-a)*t-A((0,0,d*4*t*(1-t)))+un(A((a[0]+b[0],a[1]+b[1]+5,0)))*out*4*t*(1-t) for t in[i/n for i in range(n+1)]]
def star(F,R,w,h,m='silver',z=0,dn=1.3,y0=0):   # four-pointed star, standing proud in the middle
    O=[]; 
    for i in range(8): t=i*math.pi/4; r=(R*(dn if i==6 else 1.0) if i%2==0 else w); O.append((r*math.cos(t),y0+r*math.sin(t)))
    vs=[F(x,y,z) for x,y in O]+[F(0,y0,z+h)]+[F(x*1.02,y*1.02,z-.12) for x,y in O]; fs=[[(i+1)%8,i,8] for i in range(8)]+[[i,(i+1)%8,9+(i+1)%8,9+i] for i in range(8)]; put(m,vs,fs,[[(vs[k][0]/5+.3,vs[k][2]/5) for k in f] for f in fs])
# ------------------------------------------------ bra
B=lambda z,a:T(z,a)*.82+T(z,a,1)*.18
hiC=lambda a:np.interp(a,[-8,10,30,46,54,66,78,88],[93.6,95.0,98.4,101.4,101.6,98.6,95.2,92.6]); loC=lambda a:np.interp(a,[-8,10,30,50,70,80,88],[88.9,88.8,88.9,89.3,90.0,90.7,91.4])
mir=lambda f:(lambda a:f(180-a)); rest=[]
for s in(0,1):
    m_=(lambda a:180-a) if s else (lambda a:a); h_,l_=(mir(hiC),mir(loC)) if s else (hiC,loC)
    panel('blk',B,m_(88),m_(-8),l_,h_,.24,.16,40,18,13,puff=.10)
    for a0 in(34,58): pts=[(z,m_(a0+(a0-48)*.25*((z-95)/6))) for z in np.linspace(loC(a0)+.2,hiC(a0)-.2,9)]; tube('dark',[B(z,D(a))+nrm(B,z,D(a))*.44 for z,a in pts],.075,5); [tube('cord',[B(z,D(a+e))+nrm(B,z,D(a+e))*.45 for z,a in[pts_]],.05) for pts_ in() for e in()]; [strap('sblk',B,[(z,a+e) for z,a in pts],.5,.30,.10,3) for e in()]
    for a0 in(34,58):   # stitches either side of each seam
        for z in np.arange(loC(a0)+.7,hiC(a0)-.6,.55):
            for e in(-2.1,2.1): a=m_(a0+(a0-48)*.25*((z-95)/6)+e); p=on(B,z,a,.47); tube('thread',[p(0,-.16),p(0,0,.05),p(0,.16)],.045,4)
    strap('tool',B,[(hiC(a)-.35,m_(a)) for a in(88,80,71,62,54)],1.15,.40,.16,6); strap('tool',B,[(hiC(a)-.35,m_(a)) for a in(54,44,30,12,-8)],1.0,.40,.14,6); strap('tan',B,[(loC(a)+.35,m_(a)) for a in(86,74,58,40,20,-6)],.9,.40,.14,6)
    X=6.9; f=T; path=[]   # shoulder straps: over the top at a fixed distance from the neck
    for z in np.linspace(101.0,111.4,15): r=[(abs(f(z,a)[0]-X),a) for a in np.linspace(0.0,1.45,120)]; q=min(r); q[0]<.15 and path.append((z,math.degrees(q[1])))
    top=path[-1]; bk=[]
    for z in np.linspace(111.2,88.2,24): r=[(abs(f(z,a)[0]-X+(111-z)*.13),a) for a in np.linspace(-1.5,-.02,120)]; q=min(r); q[0]<.2 and bk.append((z,math.degrees(q[1])))
    i=min(range(len(path)),key=lambda k:abs(path[k][0]-104.2)); strap('sbrn',f,[(z,m_(a)) for z,a in path[:i]],1.7,.42,.22,3); strap('sblk',f,[(z,m_(a)) for z,a in path[i:]]+[(z,m_(a)) for z,a in bk],1.9,.34,.24,3)
    F=on(f,path[i][0]-.35,m_(path[i][1]),.95); ring('brass',F,1.25,.17); F=on(f,path[i+3][0],m_(path[i+3][1]),.66); buckle(F,2.3,1.5); [eyelet(on(f,path[k][0],m_(path[k][1]),.64),0,0,.2) for k in(i+5,i+6) if k<len(path)]; F=on(f,path[1][0],m_(path[1][1]),.66); rivet(F,0,0)
bd=[(91.4,90),(89.9,72),(88.2,48),(87.0,24),(86.6,0)]
for s in(0,1):
    m_=(lambda a:180-a) if s else (lambda a:a); panel('blk',Tt,m_(-4),m_(-91),lambda a:86.9,lambda a:90.6+3.0*max(0,math.cos(D(a))*(1 if not s else -1))**1.6,.22,.16,24,7,13); strap('tool',Tt,[(90.35+3.0*max(0,math.cos(D(a)))**1.6,m_(a)) for a in(-3,-20,-40,-62,-91)],.9,.38,.14,5)
    strap('sbrn',Tt,[(z,m_(a)) for z,a in bd]+[(87.0,m_(-30)),(87.6,m_(-60)),(87.8,m_(-91))],1.75,.42,.24,8)
    for a in((60,66,72) if not s else(36,42,66,72)): z=np.interp(a,[0,24,48,72,90],[86.6,87.0,88.2,89.9,91.4]); eyelet(on(Tt,z,m_(a),.70),0,0,.22)
    a=24 if not s else 52; z=np.interp(a,[0,24,48,72,90],[86.6,87.0,88.2,89.9,91.4]); F=on(Tt,z,m_(a),.72,roll=0 if not s else -14 ); buckle(F,1.9,2.3)
F=Fr(A((0,max((B(z,D(a))+nrm(B,z,D(a))*.6)[1] for z in(91.5,92.5,93.5) for a in(90,84,78))+.25,91.9)),(0,1,0)); star(F,2.1,.55,.8,dn=1.0); ring('brass',F,1.15,.15,0,-1.5,-.05); spike(F,0,-3.1,3.6,.40)
# ------------------------------------------------ choker
from body import NECK as NK; GRP[0]='choker'
nk=lambda z0,d:[(z0-d*(.5+.5*math.sin(D(a))),a) for a in range(-90,275,12)]
strap('tool',NK,nk(115.9,2.4),1.9,.30,.26,2,3); strap('sblk',NK,nk(114.35,2.35),1.2,.36,.2,2,4)
for k in(0,1,2): tube('cord',[NK(z,D(a))+nrm(NK,z,D(a))*(.72+.17*math.cos(D(a*9)+k*2.094))+A((0,0,.2*math.sin(D(a*9)+k*2.094))) for z,a in[(113.35-2.15*(.5+.5*math.sin(D(a))),a) for a in np.arange(-90,271,4)]],.17,6)
z0=NK(113.2,D(90)); F=Fr(z0+A((0,1.02,0)),(0,1,.16)); ring('brass',F,1.15,.17); lathe('brass',F,[(.52,-.1),(.5,.1),(.3,.22),(.001,.28)],n=14); [tube('brass',[F(.45*math.cos(t),.45*math.sin(t)),F(1.15*math.cos(t),1.15*math.sin(t))],.10,5) for t in[i*math.pi/4 for i in range(8)]]; TAG[0]='pend'; META['pend']=(F(0,-1.1,.05),F(0,-4.6,.3)); ring('brass',F,1.0,.15,0,-2.0,.05)
fang(F,0,-3.9,3.5,.52); [(chain([F(s*.75,-2.7,.1),F(s*1.25,-3.1,.1)],s=.4,r=.05),spike(F,s*1.3,-3.45,1.5,.26,'silver')) for s in(-1,1)]; TAG[0]=''; [rivet(on(NK,115.9-2.4*(.5+.5*math.sin(D(a))),a,.60),0,0,.2) for a in(20,45,62,118,135,160)]
# skirt envelope: clears the hips and both thighs, then falls straight with a slight flare
E0=[]; an=np.arange(64)*math.pi/32
for z in range(18,77):
    Q=[]
    if z>=64: Q+=[T(z,a,1)[:2] for a in an]
    if 30<=z<=66: Q+=[L(z,a,s,1)[:2] for a in an for s in(1,-1)]
    if Q: q=A(Q)-A((0,-3.0)); E0.append([(q@A((math.cos(a),math.sin(a)))).max() for a in an])
    else: E0.append([0]*64)
E0=A(E0)
for k in range(len(E0)-2,-1,-1): E0[k]=np.maximum(E0[k],E0[k+1]+.045)
for a_ in(0,): RS=np.zeros_like(E0); 
for k in range(len(E0)):   # support widths back to an outline
    c=np.cos(an[:,None]-an[None]); r=np.where(c>.05,E0[k][:,None]/np.maximum(c,.05),1e9).min(0); RS[k]=r
def E(z,a): f=min(max(z-18,0),len(RS)-1.001); i=int(f); f-=i; t=(a/(math.pi/32))%64; j=int(t); u=t-j; r=(RS[i][j]*(1-u)+RS[i][(j+1)%64]*u)*(1-f)+(RS[i+1][j]*(1-u)+RS[i+1][(j+1)%64]*u)*f; return A((r*math.cos(a),-3.0+r*math.sin(a),z))
# ------------------------------------------------ belts and coins
# ------------------------------------------------ corset
GRP[0]='corset'; ctop=lambda a:84.6-2.2*math.exp(-((a-90)/20)**2)*0+(-1.3*math.exp(-((abs(a-90)-0)/14)**2)); cbot=lambda a:72.2+1.6*abs(math.cos(D(a)))**2
panel('blk',Tt,80,-260,cbot,ctop,.26,.2,110,14,13)
panel('dark',Tt,101,79,lambda a:73.4,lambda a:82.4,.20,.1,8,8)
for s in(0,1):
    m_=(lambda a:180-a) if s else (lambda a:a); cz=mir if s else (lambda f:f)
    fl=lambda t:12+3.5*t*t; w_=lambda z:max(0,min(1,(z-73.4)/9.4))
    P=[];U=[];K=[]   # front lacing panels, flaring towards the top
    for i in range(13):
        z=73.5+9.0*i/12+0; r=[];u_=[];k_=[]
        for j in range(-1,8): t=min(1,max(0,j/6)); a=D(m_(81-t*(13+9*w_(z)**1.4))); zz=z+t*1.1*w_(z); r.append(Tt(zz,a)+nrm(Tt,zz,a)*(.35 if j in(-1,7) else .60)); u_.append((t*.25,zz/13)); k_.append(.6 if j in(-1,0,6,7) else .95)
        P.append(r);U.append(u_);K.append(k_)
    grid('tan',P,U,K,flip=bool(s)); strap('sbrn',Tt,[(z+w_(z)*.1,m_(79.6)) for z in np.linspace(73.6,82.6,6)],1.3,.52,.16,4); strap('sblk',Tt,[(z+1.1*w_(z),m_(68-9*w_(z)**1.4)) for z in np.linspace(73.5,82.9,6)],.8,.52,.15,4)
    for a0 in(38,12,-18,-48): strap('sblk',Tt,[(z,m_(a0+(a0-10)*.0)) for z in np.linspace(cbot(a0)+.2,ctop(a0)-.2,6)],.85,.40,.16,4)
    panel('brn',Tt,m_(55),m_(40),lambda a:73.8,lambda a:84.0,.42,.12,8,10)
    strap('tool',Tt,[(ctop(a)-.1,m_(a)) for a in(90,80,68,52,30,0,-30,-60,-91)],1.15,.44,.16,5)
EY=[74.6,76.7,78.8,80.9,82.4][:5]; ly=lambda z,s:(z,90-s*(10.6))
for z in EY: [eyelet(on(Tt,z,90-s*10.6,.72),0,0,.30) for s in(1,-1)]
cp=lambda z,a,o:Tt(z,D(a))+nrm(Tt,z,D(a))*o
for i in range(4):
    for s in(1,-1): tube('cord',[cp(EY[i]+(EY[i+1]-EY[i])*t,90-s*10.6*(1-2*t),.80+.22*math.sin(math.pi*t)+(.10*s*math.exp(-((t-.5)/.15)**2))) for t in np.linspace(0,1,9)],.15,6)
BY=[74.4,76.6,78.8,81.0,83.2]   # laced up the back too
panel('dark',Tt,-98,-82,lambda a:73.2,lambda a:84.0,.46,.06,6,8)
for s in(1,-1): strap('sbrn',Tt,[(z,-90-s*10.2) for z in np.linspace(73.0,84.0,6)],1.7,.50,.18,4); [eyelet(on(Tt,z,-90-s*9.4,.74),0,0,.28) for z in BY]; [tube('cord',[cp(BY[i]+2.2*t,-90-s*9.4*(1-2*t),.84+.2*math.sin(math.pi*t)+.1*s*math.exp(-((t-.5)/.15)**2)) for t in np.linspace(0,1,9)],.14,6) for i in range(4)]
tube('cord',[cp(BY[0],-90-9.4*(1-2*t),.86) for t in np.linspace(0,1,7)],.14,6); TAG[0]='skirt'; [tube('cord',[cp(BY[0]-.1,-90-s*1.5,1.0),E(71,D(-90-s*3))+A((0,-1.9,0)),E(66,D(-90-s*4))+A((s*.3,-1.9,0)),E(62+s,D(-90-s*3))+A((0,-1.9,0))],.14,6) for s in(1,-1)]; TAG[0]=''
tube('cord',[cp(EY[0],90-10.6*(1-2*t),.86) for t in np.linspace(0,1,7)],.15,6); tube('cord',[cp(EY[4],90-10.6*(1-2*t),.86) for t in np.linspace(0,1,7)],.15,6)
GRP[0]='belt'; bz=lambda a:74.0-2.6*max(0,math.sin(D(a)))**2+.3*math.cos(D(a)); b0=[(bz(a),a) for a in range(-90,276,15)]
strap('sbrn',E,b0,2.5,.95,.3,5); BF=Fr(E(bz(90),D(90))+A((0,1.62,0)),(0,1,0)); ring('silver',BF,2.25,.30,n=40,k=10); strap('sbrn',E,[(bz(a),a) for a in(101,95,90,85,79)],1.9,1.36,.25,5); [rivet(on(E,bz(a)+d,a,1.28),0,0,.26,'silver') for a in(62,66,112,116,128) for d in(-.6,.6)]
for a in(40,140): buckle(on(E,bz(a),a,1.28),2.0,3.1)
for a in(66,116): strap('tan',E,[(bz(a)-1.45,a),(bz(a),a),(bz(a)+1.45,a)],1.0,1.22,.14,4)
[eyelet(on(E,bz(a),a,1.27),0,0,.22) for a in(48,54,130,150,156)]
S2=[(70.2,97),(68.4,110),(66.6,124),(65.4,138),(65.6,160),(68,185),(71,210)]
strap('tool',E,S2[:],2.0,1.35,.22,8,3); [rivet(on(E,z,a,1.6),0,0,.3,'silver') for z,a in((69.5,102),(67.6,116),(65.8,132),(65.4,146))]
for a,z in((109,68.5),(131,66.0)): strap('tan',E,[(z-1.15,a),(z,a),(z+1.15,a)],.9,1.52,.14,3)
GRP[0]='skirt'; panel('blk',E,98,150,lambda a:np.interp(a,[98,112,128,150],[68.8,64.0,61.2,66.0]),lambda a:72,.55,.2,16,8)
# ------------------------------------------------ ripped cloth
def rag(m,a,wt,wb,zb,off,amp=.5,sd=0,lean=0,c=1,u0=0,u1=1,zt=73.4,ch=None):   # a, widths in units along the hips; lean: degrees of sideways hang
    zb+=2.; P=[];U=[];K=[]; nu,nv=10,16
    for i in range(nv+1):
        t=i/nv; z=zt+(zb-zt)*t; w=wt+(wb-wt)*t; r=[];u_=[];k_=[]
        for j in range(nu+1): s=j/nu-.5; aa=D(a+lean*t)+s*w/12.5; fo=math.sin(s*8+sd+t*1.1); o=off+amp*(.15+t)*fo*.9+.30*t*math.sin(s*15+sd*2.1)+.5*t*t*math.sin(sd*3.3); p=E(z,aa)+nrm(E,z,aa)*max(off*.55,o); r.append(p); u_.append((u0+(u1-u0)*(j/nu),.012+.976*t)); k_.append(c*(.70+.30*math.cos(s*8+sd+t*1.1+.6))*(.70+.30*min(1,t*5)))
        P.append(r);U.append(u_);K.append(k_)
    grid(m,P,U,K); RAGS.append((len(P_[(GRP[0],m)])-1,m,a,lean))
RAGS=[]
# front: one long dark tongue with shorter scraps beside it, thighs showing through
rag('rag1',92,6.4,5.0,39.5,.42,.45,1.0,-3); rag('rag4',83,5.0,4.6,46.5,.62,.4,2.2,3,.95); rag('rag3',103,3.6,3.2,51,.74,.4,4.0,-4,.95,.0,.5); rag('rag1',74,4.4,4.0,58,.40,.4,3.0,6,.9,.5,1)
# wearer's right hip (under the feathers)
rag('rag2',60,7.6,7.2,57.5,.92,.6,.2,2); rag('rag3',52,6.5,7.0,51.5,.58,.5,1.8,-3); rag('rag2',37,5.6,5.6,62,1.02,.5,2.9,-4,.92,1,0); rag('rag4',27,7.5,8,47.5,.48,.5,4.4,-5); rag('rag3',9,6.6,7.5,50.5,.80,.5,3.3,-7,.95,1,0); rag('rag1',-4,7,8,43,.42,.5,5.1,-5)
# wearer's left hip
rag('rag2',147,6.8,7,58.5,.98,.6,2.4,3,1,1,0); rag('rag3',155,6.0,7,50,.60,.5,.6,7); rag('rag2',170,6.6,7.2,54.5,.95,.55,1.1,5,.95); rag('rag4',173,8,9,44,.45,.5,5.6,6); rag('rag1',189,7,8,40.5,.62,.5,3.7,7,1,1,0)
# back: layered dark shreds of every length, with a few pale scraps thrown over
for a,m,w,zb,of,ln,fl in((-20,'rag3',7,47,.72,-3,0),(-31,'rag4',8,40.5,.46,2,1),(-46,'rag1',7.5,45.5,.64,-3,0),(-58,'rag3',7,39,.50,4,1),(-72,'rag4',7.5,46.5,.74,-4,0),(-84,'rag1',8,37.5,.44,3,0),(-99,'rag3',7,44,.66,-4,0),(-112,'rag4',8,38.5,.48,4,1),(-126,'rag1',7.5,46,.72,-3,1),(-140,'rag3',7.5,40.5,.50,4,0),(-154,'rag4',7.5,45.5,.66,-3,0)): rag(m,a,w,w*1.06,zb,of,.6,a*.37,ln,1,*((1,0) if fl else (0,1)))
for a,w,zb,ln,u0,u1 in((-38,5.2,57,5,0,.52),(-66,7.4,60.5,-5,1,0),(-118,4.6,55.5,6,.46,1),(-137,6.6,61,-4,0,1)): rag('rag2',a,w,w*.95,zb,1.05,.55,a*.21,ln,.95,u0,u1)
# ------------------------------------------------ feathers on the right hip
GRP[0]='feathers'
def feather(m,p,q,w,n,roll=0,cv=1.2):
    p,q=A(p,float),A(q,float); t=un(q-p); n=un(A(n,float)-t*np.dot(n,t)); s=np.cross(t,n); s=s*math.cos(D(roll))+n*math.sin(D(roll)); n=np.cross(s,t); P=[];U=[];K=[]
    for i in range(15): k=i/14; c=p+(q-p)*k+n*cv*(k*k-.0)*.9+s*.6*math.sin(k*2.6); P.append([c+s*w*.5*u-n*.22*w*(u*u)*.5 for u in(-1,-.5,0,.5,1)]); U.append([((u+1)/2,k) for u in(-1,-.5,0,.5,1)]); K.append([.9,1,1,1,.9])
    grid(m,P,U,K)
for fi,(m,a,z0,a2,z1,w,o) in enumerate((('fdark',22,69.6,2,41,4.0,1.9),('fdark',29,69.5,10,48.0,4.2,2.3),('fbar',36,68.6,20,46.5,4.5,2.9),('fdark',45,68.4,37,48.5,3.9,2.5),('fdark',16,70,-8,46,4.0,1.5),('fbar',10,69.6,-20,49,3.8,1.6))):
    TAG[0]='f%d'%fi; p=E(z0,D(a))+nrm(E,z0,D(a))*o; q=E(z1,D(a2))+nrm(E,z1,D(a2))*(o+2.2); feather(m,p,q,w,nrm(E,z0,D(a)),rnd.uniform(-8,8)); t=un(p-q); b=E(bz(a)-1.0,D(a))+nrm(E,72,D(a))*1.35; TAG[0]='f%d'%fi; META[TAG[0]]=(b,p+(q-p)*.55,p,q); chain([b,p+t*.9],'brass',.5,.06); tube('brass',[p+t*.9,p-t*1.0],lambda k:.2+.05*math.sin(k*19),7); tube('bone',[p-t*.5,p+(q-p)*.25],.09,5)
# ------------------------------------------------ hanging bits at the front
TAG[0]='fang'; META['fang']=(BF(1.0,-2.1,.1),BF(1.05,-9.5,.3)); GRP[0]='charms'; ring('brass',BF,.62,.12,1.0,-2.7,.1); chain([BF(1.0,-3.2,.15),BF(1.05,-6.6,.2)],'brass',.85,.11); F=Fr(BF(1.05,-7.5,.25),BF.n); fang(F,0,0,5.0,.72); TAG[0]=''
chain(sag(BF(1.9,-1.2,.2),on(E,bz(133),133,1.7)(0,-1.2),2.2,.9),'silver',.62,.07); chain(sag(BF(-1.9,-1.2,.2),on(E,bz(50),50,1.8)(0,-1.2),3.2,.9),'brass',.62,.07); chain(sag(BF(-1.5,-1.6,.2),on(E,bz(38),38,1.9)(0,-1.2),5.2,1.1),'brass',.55,.06); chain([BF(-1.2,-1.9,.1),BF(-1.5,-6,.3)],'brass',.5,.055)
cz=[(85.6,127),(82.6,127),(79.3,125),(76.2,122),(73.2,119)]; cp_=[(cp if z>75 else lambda z,a,o:E(z,D(a))+nrm(E,z,D(a))*(o+.3))(z,a,1.35) for z,a in((87.2,128),*cz)]; chain(cp_,'silver',.5,.06)
for i,(z,a) in enumerate(cz[:5]): F=Fr((cp(z-.5,a,1.5) if z>75 else E(z-.5,D(a))+nrm(E,z,D(a))*1.75),nrm(Tt,z,D(a)),roll=(5,-6,4,-3,6)[i]); lathe('coin',F,[(.001,-.12),(1.12,-.12),(1.18,0),(1.12,.10),(.001,.10)],n=24,uvd=.43); ring('silver',F,1.14,.10,n=24,k=6); ring('silver',F,.22,.06,0,1.35,0,10)
# ------------------------------------------------ right thigh: harness and pouches
GRP[0]='pouches'
for z,w in((53.6,1.7),(46.6,2.1),(40.2,2.1)): strap('sbrn',Lr,[(z,a) for a in range(-90,276,15)],w,.22,.24,3)
strap('sblk',Lr,[(z,106) for z in np.linspace(55.0,35.2,10)],2.3,.48,.24,3); [rivet(on(Lr,z,106,.78),0,0,.32) for z in(54,51.6,49.2,43.6,37.2)]
for z in(46.6,40.2): buckle(on(Lr,z,128,.52),2.2,2.7); strap('tan',Lr,[(z,a) for a in(97,104,111,117)],2.4,.62,.18,4,1.4); [eyelet(on(Lr,z,a,.50),0,0,.2) for a in(142,149,156)]; rivet(on(Lr,z,101,.85),0,0,.26)
F=on(Lr,35.0,106,.75); ring('brass',F,1.15,.17,0,-1.0)
panel('brn',Lr,96,-8,lambda a:35.8,lambda a:54.4,.45,.2,24,12); strap('tool',Lr,[(54.0,a) for a in(96,80,60,40,20,0,-8)],1.5,.66,.18,5)
def pouch(z,a,w,h,d,side=0):
    F=on(Lr,z,a,.5); se=lambda c,e:math.copysign(abs(c)**e,c)
    P=[];U=[];K=[]
    for i in range(13):
        v=-1+2*i/12; k=(1-abs(v)**5)**.5 if abs(v)<1 else .0; k=max(k,.0); r=[];u_=[];k_=[]
        for j in range(25): t=6.2831853*j/24; x=se(math.cos(t),.38)*w/2*(.80+.20*k)*(1-.05*v); o=se(math.sin(t),.38)*d/2*(.35+.65*k); r.append(F(x,v*h/2,d/2+o*(1+.10*math.sin(x*1.3)*(v<0)))); u_.append((j/24*(w+d)*2/13,v*h/26)); k_.append(.62+.38*k)
        P.append(r);U.append(u_);K.append(k_)
    grid('brn',P,U,K,flip=False)
    fl=[(-.02,h/2-.2),(.15*d,h/2+.12),(.55*d,h/2+.22),(d*.95,h/2+.02),(d+.22,h/2-.55),(d+.34,h*.22),(d+.36,-h*.02),(d+.30,-h*.10)]; P=[];U=[];K=[]   # flap
    for th in(0,1):
        P=[[F((j/8-.5)*(w+.35)*(1-.10*(i==7)*(abs(j-4)==4)),y-(.55*(1-((j-4)/4)**2) if i>=6 else 0),z_+.14*th) for j in range(9)] for i,(z_,y) in enumerate(fl)]; grid('brn',P,[[(j/8*w/10,i*.09) for j in range(9)] for i in range(8)],[[.72 if j in(0,8) or i==7 else 1.0 for j in range(9)] for i in range(8)],flip=not th)
    ed=[F(-(w+.35)/2,fl[i][1],fl[i][0]+.12) for i in range(2,7)]+[F((j/8-.5)*(w+.35),fl[7][1]-.55*(1-((j-4)/4)**2),fl[7][0]+.12) for j in range(9)]+[F((w+.35)/2,fl[i][1],fl[i][0]+.12) for i in range(6,1,-1)]; tube('sblk',ed,.17,6)
    sp=[(d*.3,h/2+.40),(d*.9,h/2+.24),(d+.42,h/2-.6),(d+.52,h*.1),(d+.48,-h*.18),(d+.30,-h*.42)]; W=.55; grid('sbrn',[[F(x*W,y,z_+(.0 if abs(x)>1 else .14)) for x in(-1.02,-1,0,1,1.02)] for z_,y in sp],[[(i*.3,.5+x*.48) for x in(-1.02,-1,0,1,1.02)] for i in range(6)],flip=False)
    buckle(F,1.5,1.5,'brass',0,-h*.20,d+.60); [rivet(F,s*w*.40,h*.30,.2,'brass',d+.33) for s in(-1,1)]
    for k in(0,1): tube('silver',[F(-.85,h*.12-.55*k,d+.50),F(0,h*.12+.55-.55*k,d+.68),F(.85,h*.12-.55*k,d+.50)],.085,5)
TAG[0]='rigid'; pouch(48.4,62,6.2,7.0,3.0); pouch(40.0,60,5.6,6.4,2.7); pouch(46.0,8,5.2,6.8,2.6); pouch(38.6,8,5.0,6.0,2.4)
# ------------------------------------------------ left thigh: garter and knife
TAG[0]=''; GRP[0]='garter'
for z in(47.6,41.4): strap('sbrn',Ll,[(z+.5*math.sin(D(a)),a) for a in range(-90,276,15)],2.1,.22,.24,3); buckle(on(Ll,z+.45,48,.52),2.2,2.7); [eyelet(on(Ll,z+.48,a,.50),0,0,.2) for a in(28,34,64)]; rivet(on(Ll,z+.45,40,.5),0,0,.26)
ga=98; gx=Ll(54.6,D(ga))[0]; gb=min(range(95,150),key=lambda a:abs(E(64,D(a))[0]-gx)); strap('tool',E,[(z,gb) for z in np.linspace(72.5,62.5,6)],2.2,1.30,.22,4,3); G=on(E,62.4,gb,1.60); rivet(G,0,1.2,.36); pts=[G(0,0)]
K1=Fr(A(G(0,-2.6)),G.n); ring('brass',K1,2.15,.26,n=34,k=9); [ring('brass',K1,.31,.09,2.15*math.cos(t),2.15*math.sin(t),0,10) for t in()]
K2=on(Ll,54.6,ga,.95); ring('brass',K2,1.55,.22,n=30,k=8); a_,b_=K1(0,-2.1,.1),K2(0,1.5,.1)
def link(a,b,w,m,n_): F=Fr((a+b)/2,n_,a-b); l=np.linalg.norm(a-b)/2; grid(m,[[F(u*w/2,l*v,h*.2+.12) for u,h in PRO] for v in np.linspace(-1,1,6)],[[(v*l/(4*w),.5+u*.49) for u,h in PRO] for v in np.linspace(-1,1,6)],[[.5,.8,1,.95,.95,.95,1,.8,.5]]*6,flip=True)
link(a_+A((0,0,.7)),b_-A((0,0,.5)),1.7,'sblk',K1.n)
strap('sblk',Ll,[(z,ga) for z in np.linspace(53.6,43.0,8)],2.0,.62,.24,3); F=on(Ll,51.2,ga,1.0); buckle(F,2.6,1.1,'brass'); rivet(F,0,0,.34,'brass',.1); F=on(Ll,46.8,ga,.95); [tube('silver',[F(-.7,y),F(0,y-.6,.1),F(.7,y)],.10,5) for y in(.5,0)]
TAG[0]='rigid'; F=on(Ll,37.6,ga,.80); O=[(-1.9,4.4),(1.9,4.4),(2.0,1.2),(1.55,-3.0),(0,-5.8),(-1.55,-3.0),(-2.0,1.2)]   # sheath
for k,(s,z_,m) in enumerate(((1.0,0,'blk'),)): vs=[F(x,y,0) for x,y in O]+[F(x*.94,y*.96,.42) for x,y in O]+[F(x*.45,y*.55,.58) for x,y in O]; n=7; fs=[[i,(i+1)%n,n+(i+1)%n,n+i][::-1] for i in range(n)]+[[n+i,n+(i+1)%n,2*n+(i+1)%n,2*n+i][::-1] for i in range(n)]+[list(range(2*n,3*n))[::-1]]; put(m,vs,fs,[[((vs[q]-F.p)@F.x/12+.3,(vs[q]-F.p)@F.y/12) for q in f] for f in fs])
tube('sbrn',[F(x*.97,y*.98,.40) for x,y in O],.14,6,closed=True); grid('tool',[[F(x,y,.62 if abs(x)<1.9 else .3) for y in(1.6,2.0,3.9,4.3)] for x in(-2.1,-1.85,0,1.85,2.1)],[[(.1+x*.05,(y-1.6)/2.7) for y in(1.6,2.0,3.9,4.3)] for x in(-2.1,-1.85,0,1.85,2.1)],flip=True); [rivet(F,x,y,.22,'silver',.62) for x in(-1.5,1.5) for y in(2.0,3.9)]; star(F,.8,.3,.3,y0=1.0,z=.66,dn=1)
F.p=F.p+F.y*0; [tube('tan',[F(-1.0,y,.62),F(0,y-.9,.72),F(1.0,y,.62)],.10,5) for y in(-.3,-1.3,-2.3)]; lathe('silver',F,[(.001,-1.0),(.45,-.95),(.3,-.1),(.001,.35)],0,-5.0,.3,8,'y')
# ------------------------------------------------ panties
from body import HI,HR
TAG[0]=''; GRP[0]='panties'; PW=lambda ph:np.interp(ph,[-180,-165,-150,-130,-112,-95,-80,-60,-42,-25,-10,0],[8.0,7.4,6.0,4.0,2.3,1.55,1.5,1.9,2.9,4.4,6.3,7.5])
def hip(x,ph,o):   # cloth bridges the crease instead of diving between the legs
    p=HI(x,D(ph),0); r=np.linalg.norm(p-A((x,-3,72))); k=max(0,1-((ph+92)/52)**2); r0=np.linalg.norm(HI(0.03,D(ph),0)-A((.03,-3,72))); r=r*(1-k)+min(r,r0+.12*x*x)*k+o; return A((x,-3+r*math.cos(D(ph)),72+r*math.sin(D(ph))))
ph=np.linspace(0,-180,49); uu=np.linspace(-1,1,15)
grid('blk',[[hip(u*PW(p),p,.13+.05*min(1,(1-abs(u))*6)) for u in uu] for p in ph],[[(u*PW(p)/14,p/180*2.1) for u in uu] for p in ph],[[.62+.38*min(1,(1-abs(u))*5) for u in uu] for p in ph],flip=True)
for s in(1,-1): tube('sblk',[hip(s*PW(p),p,.16) for p in np.linspace(0,-180,40)],.13,6); [tube('thread',[hip(s*(PW(p)-.38),p+d,.21) for d in(-1.3,0,1.3)],.035,3) for p in np.arange(-4,-178,-5.5)]
strap('sblk',Tt,[(72.1,a) for a in range(-90,276,15)],1.3,.16,.12,4)
# ------------------------------------------------ thigh-high boots (right one built, left one mirrored)
GRP[0]='boots'; from body import FY,FC,FR,LC as lc_,LR as lr_; Q0={k:len(v) for k,v in P_.items()}
def inside(p):   # in the foot or the lower leg?
    x,y,z=p; an_=lambda c,s:(math.atan2(s,c)/(math.pi/32))%64; v=False
    if FY[0]<=y<=FY[-1]: f=(y-FY[0])/.5; i=min(int(f),len(FY)-2); f-=i; c=FC[i]*(1-f)+FC[i+1]*f; rr=FR[i]*(1-f)+FR[i+1]*f; t=an_(x-c[0],z-c[1]); j=int(t); t-=j; v=math.hypot(x-c[0],z-c[1])<rr[j]*(1-t)+rr[(j+1)%64]*t
    if not v and z>=6.2: f=z-6; i=min(int(f),60); f-=i; c=lc_[i]*(1-f)+lc_[i+1]*f; rr=lr_[i]*(1-f)+lr_[i+1]*f; t=an_(x-c[0],y-c[1]); j=int(t); t-=j; v=math.hypot(x-c[0],y-c[1])<rr[j]*(1-t)+rr[(j+1)%64]*t
    return v
from body import taut
def cut(c,u,v,k=64):   # outline of the foot on the plane through c
    o=[]
    for i in range(k):
        t=i*2*math.pi/k; d=u*math.cos(t)+v*math.sin(t); g=0.; h=12.
        while h>0 and not inside(c+d*h): h-=.5
        lo,hi=max(h,0),h+.5
        for _ in range(6): m=(lo+hi)/2; lo,hi=(m,hi) if inside(c+d*m) else (lo,m)
        o.append(max(lo,.3))
    return taut(A(o))
X1=A((1.,0,0)); sec=[]   # (centre, axis u, axis v)
PV=A((0,-.3,10.4))
for th in np.linspace(0,90,11): e=A((0,-math.cos(D(th)),-math.sin(D(th)))); d=np.interp(th,[0,45,90],[4.6,5.6,6.4]); sec.append((PV+e*d,X1,-e))
for y in np.linspace(1.0,7.0,7): sec.append((A((0,y,np.interp(y,[1,7],[2.2,1.0]))),X1,A((0,0,1.))))
xc=lambda y,z:np.interp(y,FY,FC[:,0]) if z<7 else L(z,0,1)[0]*.5+L(z,math.pi,1)[0]*.5
ROW=[]; C0=[]
for k,(c,u,v) in enumerate(sec): c=c.copy(); c[0]=xc(c[1],c[2]); rr=cut(c,u,v); C0.append((c,u,v)); ROW.append(rr)
from scipy.ndimage import gaussian_filter1d as g1
ROW=g1(g1(A(ROW),.8,axis=0,mode='nearest'),1.2,axis=1,mode='wrap'); foot=[]
for k,(c,u,v) in enumerate(C0):
    r=[]
    for i in range(0,66,2): t=(i%64)*math.pi/32; p=c+(u*math.cos(t)+v*math.sin(t))*(ROW[k][i%64]+.42+.08*math.exp(-(k/3.)**2)); p[2]=max(p[2],.02); r.append(p)
    foot.append(r)
y9=foot[-1]; cn=A(y9[:-1]).mean(0)   # rounded toe cap
for q in(.35,.65,.86,.97): foot.append([A((cn[0]+(p[0]-cn[0])*math.sqrt(1-q*q),p[1]+q*2.0,max(.02,cn[2]+(p[2]-cn[2])*math.sqrt(1-q*q)))) for p in y9])
foot.append([A((cn[0],cn[1]+2.02,cn[2]))]*33)
sh=[]; zs=[BTOP+.25,BTOP+.3,BTOP,*np.linspace(BTOP-1,12.0,34)]   # shaft; first rows turn inwards at the top
for i,z in enumerate(zs):
    r=[]
    for j in range(33): a=2*math.pi*j/32; p=L(min(z,BTOP+.3),a,1,1)*.72+L(min(z,BTOP+.3),a,1)*.28; q=L(z,a,1,1)-L(z,a+math.pi,1,1); q/=np.linalg.norm(q); w=.10*math.exp(-((z-29)/4)**2)*math.sin(z*2.6+math.sin(a)*2)+.13*math.exp(-((z-13.5)/2.5)**2)*math.sin(z*3.4+math.cos(a)*1.5); r.append(p+q*((.10 if i==0 else max(.4,BT(z)))+w))
    sh.append(r)
smo=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
from scipy.interpolate import CubicSpline,PchipInterpolator
# wrinkled, slouching shaft, with the two slits at the knee
SL=[(lambda a:33.9+1.5*math.cos(D(a-50)),lambda a:31.9-.9*math.cos(D(a-50))),(lambda a:30.3+.9*math.cos(D(a-35)),lambda a:28.6-1.1*math.cos(D(a-35)))]   # upper and lower lip of each slit
SA=[(-28,104),(-38,88)]; LIP=lambda s,a:(lambda t:max(0,1-t*t))((a-sum(SA[s])/2)/((SA[s][1]-SA[s][0])/2)); lipz=lambda s,a,e:(lambda m,h:m+h*e*LIP(s,a)**.6)((SL[s][0](a)+SL[s][1](a))/2,(SL[s][0](a)-SL[s][1](a))/2)
zs=[BTOP+.25,BTOP+.3,BTOP,*np.linspace(BTOP-.6,12.2,86)]; sh=[]
def skin(z,a,o=None):
    zz=min(z,BTOP+.3); p_=L(zz,a,1,1)*.72+L(zz,a,1)*.28; q=L(z,a,1,1)-L(z,a+math.pi,1,1); q/=np.linalg.norm(q); g=lambda c,s:math.exp(-((z-c)/s)**2)
    w=(.012+.02*g(14,3))*(math.sin(z*1.75+1.5*math.sin(a+.4)+.7*math.sin(2*a))+.4*math.sin(z*2.7-1.2*math.cos(a)+1)); return p_+q*(max(.4,BT(z))+w if o is None else o)
for i_,z in enumerate(zs): sh.append([skin(z,2*math.pi*j/48,.10 if i_==0 else None) for j in range(49)])
# the shoe: drawn from its side view, a back/under line and a front/top line, with a width at each step
LS=A(sh[-1]); bk,fr=LS[36],LS[12]; c0=(LS[0]+LS[24])/2; w0=np.linalg.norm(LS[0]-LS[24])/2; b_,f_=bk[1],fr[1]; OUT=math.tan(D(9))
SIDE=[((0,12.2),(0,12.2),w0),((.15,10.3),(.05,10.5),w0*.95),((-.05,8.3),(.3,8.7),w0*.97),((-.55,6.0),(.7,7.1),w0),((-.9,3.9),(1.1,5.6),w0*1.02),((-.85,2.1),(1.45,4.1),w0*1.02),((-.2,1.0),(1.75,2.7),w0*1.01),((1.4,.3),(1.95,1.25),w0*.98),((3.1,-1.4),(2.35,-.35),w0*.95),((4.8,-4.1),(2.9,-2.2),w0*.99),((6.4,-6.9),(3.5,-4.1),w0*1.08),((8.0,-9.3),(4.3,-5.95),w0*1.16),((9.9,-10.45),(5.4,-7.45),w0*1.12),((12.0,-10.55),(6.7,-8.5),w0*.97),((13.7,-10.55),(8.0,-9.2),w0*.74),((15.0,-10.52),(9.2,-9.75),w0*.44),((15.5,-10.4),(15.5+b_-f_,-10.3),.02)]
ks_=np.arange(len(SIDE)); cB=PchipInterpolator(ks_,A([(b_+q[0][0],q[0][1]) for q in SIDE])); cF=PchipInterpolator(ks_,A([(f_+q[1][0],q[1][1]) for q in SIDE])); cW=PchipInterpolator(ks_,[q[2] for q in SIDE]); NF=52; ts=np.r_[np.linspace(0,14,42),np.linspace(14.2,16,NF-42)]
gB,gF,gW=[g1(f(np.linspace(0,16,321)),5,axis=0,mode='nearest') for f in(cB,cF,cW)]; at=lambda G,t:A([np.interp(t,np.linspace(0,16,321),G[:,c]) for c in range(G.shape[1])]) if G.ndim>1 else np.interp(t,np.linspace(0,16,321),G)
CXL=lambda y:c0[0]+(y-c0[1])*OUT
ft=[]
for t in ts:
    B2,F2,w=at(gB,t),at(gF,t),(at(gW,t) if t<15 else float(cW(t))); e=smo(4.5,7.5,t); r=[]
    for j in range(49):
        a=2*math.pi*j/48; c,n_=math.cos(a),math.sin(a); n_=n_ if n_>0 else -abs(n_)**(1-.48*e); m=(B2+F2)/2+(F2-B2)/2*n_; r.append(A((CXL(m[0])+w*math.copysign(abs(c)**(1-.22*e*(n_<0)),c),m[0],m[1])))
    u=1-smo(0,1.6,t); r=[q*(1-u)+(LS[j]+A((0,np.mean([B2[0]-b_,F2[0]-f_]),q[2]-LS[j][2])))*u for j,q in enumerate(r)]; ft.append(r)
both=A(sh+ft[1:]); k0=len(sh); W_=g1(both,2.5,axis=0,mode='nearest')
for i_ in range(k0-10,k0+10): u=math.exp(-((i_-k0)/5.)**4); both[i_]=both[i_]*(1-u)+W_[i_]*u
ft=[ft[0]]+[list(r) for r in both[k0:]]; both=[list(r) for r in both]; KT=lambda t:float(np.interp(t,ts,np.arange(NF)))
l=0; UU=[]
for i_,r in enumerate(both): l+=np.linalg.norm(A(r)-A(both[i_-1]),axis=1).mean() if i_ else 0; UU.append([(j/48*3,l/9) for j in range(49)])
vs=[q for r in both for q in r]; fs=[];uv=[]; cut_=lambda z,a:any(SA[s][0]<a<SA[s][1] and lipz(s,a,-1)<z<lipz(s,a,1) for s in(0,1))
for i_ in range(len(both)-1):
    for j in range(48):
        a=(j+.5)*7.5; a-=360*(a>250)
        if i_<len(sh)-1 and cut_((zs[i_]+zs[i_+1])/2,a): continue
        q=[(i_,j),(i_+1,j),(i_+1,j+1),(i_,j+1)]; fs.append([x*49+y for x,y in q]); uv.append([UU[x][y] for x,y in q])
TAG[0]=''; put('blk',vs,fs,uv,[(.55 if i_<3 else .92) for i_ in range(len(both)) for _ in range(49)])
S9=lambda z,a:skin(z,a,BT(z)+.01 if z<46 else .42)
B_='sblk'; bs=lambda pts,w,off=.04,th=.11,n=3:strap(B_,S9,pts,w,off,th,n,4)
for s in(0,1):   # leather lips round the slits, running on round the leg as straps
    for e,wd in((1,1.25),(-1,1.25)):
        pts=[(lipz(s,a,e)+e*.42,a) for a in np.linspace(SA[s][0],SA[s][1],11)]; z0,z1=pts[0][0],pts[-1][0]; a1,a0_=SA[s][1],SA[s][0]+360; pts+=[(z1+(z0-z1)*t+(.5*e+.3)*math.sin(math.pi*t),a1+(a0_-a1)*t) for t in np.linspace(.12,1,8)]; bs(pts,wd,.06 if e>0 else .01)
    for a in((60,) if s else (20,76)): F=on(S9,lipz(s,a,1)+.42,a,.34); buckle(F,1.5,1.55)
    for a in((20,30) if s else (36,45)): eyelet(on(S9,lipz(s,a,1)+.42,a,.30),0,0,.15)
ringz=lambda z,t,ph:[(z+t*math.sin(D(a-ph)),a) for a in range(-90,276,15)]
strap('tool',S9,ringz(BTOP-.6,0,0),1.5,.04,.15,3,3); bs(ringz(BTOP-2.3,.35,20),1.5); [rivet(on(S9,BTOP-2.3+.35*math.sin(D(a-20)),a,.34),0,0,.17) for a in range(0,360,40)]
for z,t,ph,w in((38.4,.9,200,1.5),(36.4,-1.1,160,1.3),(26.3,1.3,30,1.4),(24.4,-1.5,10,1.3),(22.6,1.1,60,1.5),(20.1,-1.0,20,1.25),(17.9,1.2,-20,1.35),(15.9,-.9,40,1.2)): bs(ringz(z,t,ph),w,.03+.05*(t>0),.10)   # wrapped round and round
for z,t,ph,a in((26.3,1.3,30,58),(22.6,1.1,60,30),(17.9,1.2,-20,70),(38.4,.9,200,150)): F=on(S9,z+t*math.sin(D(a-ph)),a,.44); buckle(F,1.5,1.7); [eyelet(on(S9,z+t*math.sin(D(a+d-ph)),a+d,.36),0,0,.15) for d in(-14,-21)]
# ankle: cords crossed over the front of the foot, tied in a bow with hanging ends
def onft(k,j,o):   # a spot on the foot: section k, place round it j (0..48, 12 = top)
    i_=min(int(k),len(ft)-2); f=k-i_; r0,r1=A(ft[i_][:-1]),A(ft[i_+1][:-1]); J=j%48; q=int(J); t=J-q; g=lambda r:r[q]*(1-t)+r[(q+1)%48]*t; p_=g(r0)*(1-f)+g(r1)*f; c=r0.mean(0)*(1-f)+r1.mean(0)*f; return p_+un(p_-c)*o,un(p_-c)
TAG[0]='foot'
from scipy.interpolate import CubicSpline
def curl(P,n): P=A(P); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return list(CubicSpline(t,P)(np.linspace(0,t[-1],n)))
def wrap(m,ks,js,w,o=.05,th=.11,n=40,tc=1):   # strap lying on the foot
    C=[];Nn=[]
    for t in np.linspace(0,1,n): p_,n_=onft(np.interp(t,np.linspace(0,1,len(ks)),ks),js[0]+(js[1]-js[0])*t,0); C.append(p_); Nn.append(n_)
    P=[];U=[];l=0
    for i_ in range(n):
        t=un(C[min(i_+1,n-1)]-C[max(i_-1,0)]); s=un(np.cross(t,Nn[i_])); N_=un(np.cross(s,t)); l+=np.linalg.norm(C[i_]-C[i_-1]) if i_ else 0; k_=np.interp(i_/(n-1),np.linspace(0,1,len(ks)),ks); j_=js[0]+(js[1]-js[0])*i_/(n-1); e=lambda d:onft(min(max(k_+d,0),len(ft)-1.01),j_,0)[0]; sp=np.linalg.norm(e(.5)-e(-.5)); sg=1 if (e(.5)-e(-.5))@s>0 else -1
        P.append([onft(min(max(k_+sg*max(-4,min(4,u*w/2/max(sp,.1))),0),len(ft)-1.01),j_,o+h*th)[0] for u,h in PRO]); U.append([(l/(4*w),.5+u/2*.98) for u,h in PRO])
    grid(m,P,U,[[.45,.8,1,.92,.9,.92,1,.8,.45]]*n); return C,Nn
wv=lambda a,b:[KT(a+(b-a)*math.sin(math.pi*min(1,max(0,(q*49.2-1.2)/48)))**2) for q in np.linspace(0,1,25)]
wrap(B_,wv(1.3,1.5),(-12,37.2),1.35); wrap(B_,wv(2.3,5.3),(-12,37.2),1.2); wrap(B_,wv(8.3,9.3),(-12,37.2),1.15)
for k,j in((1.45,4),(4.6,4),(9.0,4)): p_,n_=onft(KT(k),j,.24); F=Fr(p_,n_,(0,-.5,1)); buckle(F,1.3,1.35)
for s in(1,-1):
    for k0,k1 in((1.6,3.6),(3.6,5.6),(5.6,7.6)): tube('lace',[onft(KT(k0+(k1-k0)*t),12+s*5*(1-2*t),.26+.05*math.sin(math.pi*t)+.06*s*math.exp(-((t-.5)/.15)**2))[0] for t in np.linspace(0,1,9)],.13,5)
p_,n_=onft(KT(1.5),12,.42); F=Fr(p_,n_); tube('lace',[F(-.35,0,.1),F(0,.2,.25),F(.35,0,.1),F(0,-.2,.2)],.16,5,closed=True)
for s in(1,-1): tube('lace',curl([F(s*x,y,z) for x,y,z in((0,0,.1),(1.0,.9,.5),(2.3,1.0,.7),(2.7,.2,.7),(1.9,-.5,.5),(.8,-.3,.3),(0,0,.15))],20),.12,5); tube('lace',[F(s*x,y,z) for x,y,z in((0,0,.1),(.7,-1.0,.5),(1.0,-2.4,.5),(1.35,-3.9,.35))],.11,5); tube('silver',[F(s*1.33,-3.8,.36),F(s*1.48,-4.5,.33)],.13,6)
# thin sole with a small welt, following the under line
P=[];U=[];K=[]; T_s=np.r_[np.linspace(5.75,15,35),np.linspace(15.1,15.9,8)]
for t in T_s:
    q=at(gB,t); d_=at(gB,min(t+.15,16))-at(gB,t-.15); d_=d_/np.linalg.norm(d_); n_=A((d_[1],-d_[0])); n_=n_ if n_[1]<0 else -n_; w=(at(gW,t) if t<15 else float(cW(t))); e=smo(8,11,t); w=w*(.86+.12*e)+.05; w*=math.sqrt(max(.12,1-max(0,(6.9-t)/1.25)**2)) if t<6.9 else 1; th=.34+.30*e; r_=[]
    for u,d in((-.8,-.34),(-.96,-.26),(-1.03,-.06),(-1.03,.08),(-.98,.14),(-.97,th),(-.5,th+.02),(.5,th+.02),(.97,th),(.98,.14),(1.03,.08),(1.03,-.06),(.96,-.26),(.8,-.34)): p_=q+n_*(d-(.10*smo(12.8,15.3,t) if d<.1 else 0)); y_=p_[0]+.12*(t>15.9); r_.append(A((CXL(y_)+u*w,y_,p_[1])))
    P.append(r_); U.append([(t*.5,.06*c) for c in range(14)]); K.append([.5,.6,.8,.9,.7,.9,.55,.55,.9,.7,.9,.8,.6,.5])
GROUND=min(q[2] for r in P for q in r); P=[[sum(P[0])/14]*14]+P+[[sum(P[-1])/14]*14]; U=[U[0]]+U+[U[-1]]; K=[K[0]]+K+[K[-1]]; grid('gloss',P,U,K,flip=False)
R=[];U=[]; ya,yb=b_-.42,b_+3.0
for t in(0,.05,.12,.22,.36,.52,.70,.86,.95,1.0):   # heel: cups the seat, then tapers to a small squared foot
    f=(1-smo(0,.75,t)); rx=w0*(.70+.14*f); y0,y1=b_-.05+(ya-b_+.05)*f,b_+2.75+(yb-b_-2.75)*f; row=[]
    for q in np.linspace(0,2*math.pi,25):
        c,n_=math.cos(q),math.sin(q); y_=(y0+y1)/2+(y1-y0)/2*math.copysign(abs(n_)**(.42+.4*f),n_); top=float(np.interp(y_,gB[105:181,0],gB[105:181,1]))-.02; row.append(A((CXL(y_)+rx*math.copysign(abs(c)**(.42+.4*f),c),y_,top*(1-t)+GROUND*t)))
    R.append(row); U.append([(q/24,t*.7) for q in range(25)])
R.append([A(R[-1][:-1]).mean(0)]*25); U.append(U[-1]); grid('blk',R,[[(u*1.4,v*1.3) for u,v in q] for q in U],[[.92]*25]*10+[[.5]*25],flip=True)
META_H=-GROUND; TAG[0]=''
for (g,m),V in list(P_.items()):   # the other foot
    if g=='boots':
        for v,f,uv,c in list(V[Q0.get((g,m),0):]): TG[(g,m)].append(TG[(g,m)][V.index(next(z_ for z_ in V if z_[0] is v))] if 0 else ('foot' if v[:,2].max()<11.6 else '')); V.append((v*[-1,1,1],[q[::-1] for q in f],[q[::-1] for q in uv],c))
for (g,m),V in list(P_.items()):   # black boots
    if g=='boots' and m in('blk','sblk'): V[:]=[(v,f,uv,c*(.34 if m=='blk' else .30)) for v,f,uv,c in V]
    if g=='boots' and m=='tool': V[:]=[(v,f,uv,c*.45) for v,f,uv,c in V]
for k,V in P_.items(): assert all(np.isfinite(v[0]).all() for v in V),k
pickle.dump(P_,open(__import__('os').environ.get('OUT','outfit.pkl'),'wb')); pickle.dump((TG,META,META_H,{z:[E(z,a) for a in an] for z in range(40,76)}),open('tags.pkl','wb')); n=0; G_={}
for (g,m),V in P_.items(): t=sum(len(f)-2 for v in V for f in v[1]); G_[g]=G_.get(g,0)+t; n+=t
print(n,'triangles',G_)
