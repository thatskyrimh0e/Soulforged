# Meshes for the hidden level: stairwell, vaulted armory, cellar, workshop, and what stands in them.
import sys
_fs=open('furn.py').read(); _k=_fs.index("if __name__=='__main__':"); _main=_fs[_k:]; exec(_fs[:_k]); _keep={k:v for k,v in PIECES.items() if k[0] in()}; PIECES.clear(); EXTRA.clear(); NORM.clear()
from solid2 import *; random.seed(77); SCALE['gem']=(.3,.3)
def moved(fn,M=I,c=(0,0,0)):   # run fn, then turn and shift whatever it made
    n={k:len(v) for k,v in PIECES.items()}; fn(); c=V(c)
    for k,L in PIECES.items():
        for P in L[n.get(k,0):]: P[0][:]=[tuple(M@V(v)+c) for v in P[0]]
def face(m,P,uv,to):   # one flat patch that looks towards the point "to"
    a,b_,c,d=[V(p) for p in P]; n=(c-a).cross(d-b_); f=(0,1,2,3) if n.dot(V(to)-(a+b_+c+d)/4)>0 else (3,2,1,0); put(m,P,[f],[[uv[i] for i in f]])
def tiles(x0,x1,y0,y1,z=0,s=.78):
    box('soot',((x0+x1)/2,(y0+y1)/2,z-.09),(x1-x0,y1-y0,.06)); nx,ny=round((x1-x0)/s),round((y1-y0)/s); gx,gy=(x1-x0)/nx,(y1-y0)/ny
    for i in range(nx):
        for j in range(ny): box('rock',(x0+(i+.5)*gx,y0+(j+.5)*gy,z-.04+R(-.006,.004)),(gx-.014,gy-.014,.08))
def candles3(c,h=.15):
    for dx,q in((-.085,.8),(0,1.15),(.085,.95)): log('wax',(c[0]+dx,c[1],c[2]),(c[0]+dx,c[1],c[2]+h*q),.022,8,1,.05,cap='wax'); ball('glow',(c[0]+dx,c[1],c[2]+h*q+.032),(.010,.010,.028),7,6)
def torus(m,c,r,w,M=I,n=28,k=8): tube(m,[tuple(V(c)+M@V((r*math.cos(6.2831853*i/n),r*math.sin(6.2831853*i/n),0))) for i in range(n+1)],w,k)
# ---- the rooms
Z_=(0,0,1)
grp('hide_stairs')
for i in range(N): y=LY1+i*RUN; z=3.0-i*RISE; box('rock',(0,y+RUN/2,z-RISE-.10),(1.98,RUN+.03,.2)) if i<N-1 else None
box('rock',(0,LY1-.02,2.9),(1.98,.10,.2)); tiles(-1,1,LY0,LY1-.05,3.0,.66)
for s in(-1,1): stones((s*1.02,LY0,-.1),(0,1,0),Z_,Y0-LY0,5.75)
stones((-1.05,LY0,2.9),(1,0,0),Z_,2.1,2.75)
face('plank',[(-1.05,LY0,5.55),(1.05,LY0,5.55),(1.05,LY1,5.55),(-1.05,LY1,5.55)],[(0,0),(0,2.1),(1.7,2.1),(1.7,0)],(0,LY0+1,4)); L_=math.hypot(LY1-Y0,3); face('plank',[(-1.05,LY1,5.55),(1.05,LY1,5.55),(1.05,Y0,2.55),(-1.05,Y0,2.55)],[(1.7,0),(1.7,2.1),(1.7+L_,2.1),(1.7+L_,0)],(0,-6,1.5))
for i in range(6): y=LY0+.25+i*1.2; z=5.5 if y<LY1 else 5.5-(y-LY1)*3/(Y0-LY1); log('log',(-1.0,y,z),(1.0,y,z),.085,10,1)
grp('hide_armory'); tiles(-HX,HX,Y0,Y1)
for s in(-1,1): stones((s*(HX+.05),Y0,0),(0,1,0),Z_,Y1-Y0,VS+.15,lambda a,c:DY0<a+Y0<DY1 and c<DH)
stones((-HX,Y0-.02,0),(1,0,0),Z_,2*HX,VT+.05,lambda a,c:abs(a-HX)<1.0 and c<2.5); stones((-HX,Y1+.04,0),(1,0,0),Z_,2*HX,VT+.05)
n=24; l=0; T_=[math.pi*i/n for i in range(n+1)]; A_=[(-HX*math.cos(t),VS+(VT-VS)*math.sin(t)) for t in T_]
for (x0,z0),(x1,z1) in zip(A_,A_[1:]):
    d=math.hypot(x1-x0,z1-z0)
    for j in range(8): a,c=Y0+(Y1-Y0)*j/8,Y0+(Y1-Y0)*(j+1)/8; face('stone',[(x0,a,z0),(x1,a,z1),(x1,c,z1),(x0,c,z0)],[(a,l),(a,l+d),(c,l+d),(c,l)],(0,(a+c)/2,1.2))
    l+=d
REAL[0]=True
for y in(-3.55,-.6,3.1,5.95):   # stone ribs on pillars
    for s in(-1,1): box('rock',(s*(HX-.13),y,.12),(.44,.62,.24)); [box('rock',(s*(HX-.11+R(-.01,.01)),y,.24+.392*k+.196),(.34,.46,.382)) for k in range(6)]; box('rock',(s*(HX-.14),y,VS+.05),(.46,.62,.14))
    for i in range(0,n,2):
        (x0,z0),(x1,z1)=A_[i],A_[min(n,i+2)]; t=math.atan2(z1-z0,x1-x0); c=V(((x0+x1)/2,y,(z0+z1)/2)); c-=V((-math.sin(t),0,math.cos(t)))*.09; box('rock',c,(math.hypot(x1-x0,z1-z0)+.02,.40,.30),ry(-t))
for s in(-1,1):   # doorways to the side rooms
    for y in(DY0,DY1): log('log',(s*(HX+.15),y,0),(s*(HX+.15),y,DH),.15,12,3)
    box('rock',(s*(HX+.15),(DY0+DY1)/2,-.05),(.62,DY1-DY0+.1,.10)); box('rock',(s*(HX+.15),(DY0+DY1)/2,DH+.12),(.30,DY1-DY0+.3,.12))
    log('log',(s*(HX+.15),DY0-.4,DH+.04),(s*(HX+.15),DY1+.4,DH+.04),.17,12,2)
for s in(-1,1): log('log',(s*1.0,Y0,0),(s*1.0,Y0,2.5),.14,12,3)
log('log',(-1.4,Y0,2.56),(1.4,Y0,2.56),.17,12,3)
for g,s in(('hide_cellar',-1),('hide_workshop',1)):
    grp(g); X0_,X1_=sorted((s*(HX+.28),s*SX)); tiles(X0_,X1_,RY0,RY1)
    stones((s*SX,RY0,0),(0,1,0),Z_,RY1-RY0,RH+.15); stones((s*(HX+.3),RY0,0),(0,1,0),Z_,RY1-RY0,RH+.15,lambda a,c:DY0<a+RY0<DY1 and c<DH)
    for y in(RY0,RY1): stones((X0_,y,0),(1,0,0),Z_,X1_-X0_,RH+.15)
    face('plank',[(X0_,RY0,RH),(X1_,RY0,RH),(X1_,RY1,RH),(X0_,RY1,RH)],[(0,0),(6.3,0),(6.3,7.8),(0,7.8)],((X0_+X1_)/2,1,1))
    for i in range(4): y=RY0+.9+i*2.0; log('log',(X0_,y,RH-.09),(X1_,y,RH-.09),.14,12,5)
    for x in(X0_+.16,X1_-.16):
        for y in(RY0+.16,RY1-.16): log('logdk',(x,y,0),(x,y,RH),.14,12,3)
REAL[0]=False
# ---- things
grp('secret_door'); [box('deck',(-.60+i*.24,0,1.08),(.232,.07,2.14)) for i in range(6)]; [box('logdk',(0,.05,z),(1.42,.05,.16)) for z in(.35,1.1,1.85)]; [box('iron',(-.15,.082,z),(1.1,.012,.05)) for z in(.35,1.85)]; torus('iron',(.48,.11,1.05),.075,.011,rx(math.pi/2)); ball('iron',(.48,.08,1.13),(.03,.03,.03)); [log('log',(s*.80,0,0),(s*.80,0,2.2),.10,12,3) for s in(-1,1)]; log('log',(-.98,0,2.26),(.98,0,2.26),.12,12,2)
grp('sconce'); box('iron',(0,-.01,0),(.11,.02,.30)); tube('iron',[(0,-.02,-.10),(0,-.10,-.13),(0,-.17,-.06),(0,-.17,.0)],.011); box('iron',(0,-.17,.01),(.28,.10,.014)); candles3((0,-.17,.017))
grp('chandelier'); torus('iron',(0,0,-1.15),.78,.022,n=36); torus('iron',(0,0,-1.07),.30,.016)
for i in range(4): a=i*1.5708; c,s=math.cos(a),math.sin(a); tube('iron',[(.78*c,.78*s,-1.15),(.30*c,.30*s,-1.07)],.014); tube('iron',[(.78*c,.78*s,-1.15),(.05*c,.05*s,-.38)],.008)
for i in range(7): torus('iron',(0,0,-.35+i*.055),.024,.006,rx(1.5708)@ry(i*1.5708),10,5)
for i in range(8): a=i*.7854+.39; x,y=.78*math.cos(a),.78*math.sin(a); lathe('iron',(x,y,-1.14),[(0,0),(.04,.0),(.055,.02),(0,.02)],10); log('wax',(x,y,-1.12),(x,y,-1.12+R(.11,.17)),.024,8,1,.05,cap='wax'); ball('glow',(x,y,-.93),(.010,.010,.030),7,6)
def blade(L,w=.034,tip=.12): moved(lambda:lathe('silver',(0,0,0),[(0,0),(w,0),(w*.82,L-tip),(w*.5,L-tip*.35),(0,L)],4),Matrix(((1,0,0),(0,.22,0),(0,0,1))))
def sword(L=.95,w=.034,g='iron',gw=.12,hl=.17): blade(L,w); box(g,(0,0,-.012),(gw*2,.034,.030)); [ball(g,(s*gw,0,-.012),(.022,.022,.022),8,6) for s in(-1,1)]; log('leather',(0,0,-.02),(0,0,-hl),.017,8,4,.05,cap='leather'); ball(g,(0,0,-hl-.02),(.031,.024,.031),10,7)
def axe(): log('logdk',(0,0,-.30),(0,0,.48),.016,8,2,.01); [face_ for face_ in()]; moved(lambda:lathe('silver',(0,0,0),[(0,-.02),(.10,-.02),(.10,.02),(0,.02)],3),Matrix(((1.1,0,0),(0,.0,.35),(0,1.3,0))),(.10,0,.38)); ball('iron',(0,0,.39),(.032,.026,.05),8,6)
def shield(m='woolblue',r=.34):
    lathe('deck',(0,0,0),[(0,-.02),(r,-.02),(r,.0),(0,.045)],28); lathe(m,(0,0,.006),[(r*.93,.0),(r*.5,.024),(0,.047)],28); torus('iron',(0,0,.0),r,.018,n=32); lathe('silver',(0,0,.03),[(.085,.0),(.078,.045),(.045,.075),(0,.085)],18); [ball('silver',(r*.96*math.cos(k*.7854),r*.96*math.sin(k*.7854),.02),(.014,.014,.012),7,5) for k in range(8)]
SH=rx(math.pi/2)   # lay a flat thing up against a wall, facing -y
grp('weapon_board'); [box('deck',(0,.03,-.62+i*.25),(2.4,.045,.24)) for i in range(6)]; [box('logdk',(s*1.18,.0,0),(.10,.07,1.56)) for s in(-1,1)]; [box('logdk',(0,.0,z),(2.5,.07,.09)) for z in(-.75,.75)]
for i,(z,L,w) in enumerate(((.50,1.15,.040),(.20,1.0,.034),(-.10,.85,.030))):
    moved(lambda:sword(L,w,('silver','iron','copper')[i]),ry(1.5708),(-.52-.02*i,-.075,z)); [box('iron',(x,-.05,z-.045),(.025,.10,.022)) for x in(-.3,.25)]
moved(lambda:shield('woolblue',.30),SH,(-.78,-.05,-.43)); moved(lambda:shield('woolrust',.30),SH,(.78,-.05,-.43)); moved(axe,ry(.55),(-.06,-.055,-.52)); moved(axe,ry(-.55)@rz(3.14159),(.06,-.075,-.52))
grp('crest'); lathe('logdk',(0,0,0),[(.50,0),(.50,.03),(.44,.045),(0,.045)],28); P_=PIECES['crest','logdk'][-1]; P_[0][:]=[tuple(SH@V(v)) for v in P_[0]]; [moved(lambda:sword(1.20,.062,'silver',.16,.24),ry(t*2.45),(-t*.50,-.065-.03*(t>0),.60)) for t in(-1,1)]; moved(lambda:shield('woolblue',.34),SH,(0,-.13,0))
grp('runner'); sheet('woolblue',lambda u,v:(-.62+1.24*u,-4.6+9.2*v,.006+.004*noise.noise(V((u*6,v*40,1)))),8,60,.008); [box('linen',(s*.53,0,.012),(.05,9.2,.006)) for s in(-1,1)]; [tube('linen',[(-.60+i*.05,s*4.6,.006),(-.60+i*.05+R(-.01,.01),s*4.70,.004)],.006,4) for i in range(25) for s in(-1,1)]
grp('armor_stand'); lathe('rock',(0,0,0),[(.48,0),(.48,.11),(.45,.15),(0,.15)],22); lathe('deck',(0,0,.15),[(.40,0),(.40,.018),(0,.02)],22); log('logdk',(0,0,.16),(0,0,1.0),.035,10,3)
cush('linen',(0,0,1.22),(.17,.105,.27),I,.8,.75,n=24,k=12,wr=.004); cush('linen',(0,0,1.40),(.225,.095,.085),I,.8,.8,n=22,k=8,wr=.003); log('deck',(0,0,1.46),(0,0,1.57),.045,10,1); ball('deck',(0,-.01,1.67),(.078,.09,.115),14,10); [log('deck',(s*.20,0,1.41),(s*.27,-.02,1.05),.030,8,2,.02) for s in(-1,1)]; [torus('leather',(0,0,z),1,.006,Matrix(((r_,0,0),(0,r_*.62,0),(0,0,1))),20,5) for z,r_ in((1.03,.140),(1.10,.158))]
def drop(u,v): x=-.42+.84*u; return (x,.44-.018*math.sin(u*31)*(.3+v),2.28-1.75*v)
sheet('woolblue',drop,40,8,.008); log('logdk',(-.50,.44,2.30),(.50,.44,2.30),.022,8,2); [ball('silver',(s*.52,.44,2.30),(.032,.032,.032),9,6) for s in(-1,1)]
grp('display_case')
for x in(-.62,.62):
    for y in(-.28,.28): log('logdk',(x,y,0),(x,y,.80),.045,10,2); lathe('deck',(x,y,.0),[(.06,0),(.065,.05),(.046,.09)],10)
box('logdk',(0,0,.20),(1.2,.56,.05)); box('deck',(0,0,.80),(1.42,.74,.06)); cush('woolrust',(0,0,.845),(.64,.30,.022),I,.15,.5,n=36,k=8,wr=.004)
for s in(-1,1): box('logdk',(0,s*.35,.93),(1.42,.035,.03)) if 0 else None; [box('logdk',(s*.69,t*.35,.95),(.035,.035,.24)) for t in(-1,1)]; box('logdk',(0,s*.35,1.06),(1.42,.035,.03)); box('logdk',(s*.69,0,1.06),(.035,.70,.03)); box('glass',(0,s*.35,.94),(1.34,.006,.21)); box('glass',(s*.69,0,.94),(.006,.66,.21))
box('glass',(0,0,1.062),(1.34,.66,.006)); moved(lambda:sword(.34,.022,'silver',.06,.11),rz(.25)@ry(1.5708)@rz(1.5708),(-.10,-.12,.885))
torus('silver',(-.38,.08,.895),.088,.008,rx(.12)); ball('gem',(-.38,-.012,.905),(.018,.014,.022),8,6)   # circlet
tube('copper',[(.34+.11*math.cos(t),.07+.10*math.sin(t),.872) for t in[.3+5.7*i/24 for i in range(25)]],.005,5); lathe('gem',(.34,-.06,.866),[(0,0),(.022,.004),(.016,.016),(0,.018)],8); [torus('silver',(x,y,.874),.014,.004,I,12,5) for x,y in((.10,.10),(.15,.14),(.52,-.16))]; ball('gem',(.0,.14,.885),(.026,.026,.022),6,4)
grp('chest'); box('plank',(0,0,.19),(.90,.54,.36)); k=8
vs=[(x,-.27*math.cos(math.pi*i/k),.375+.20*math.sin(math.pi*i/k)) for x in(-.45,.45) for i in range(k+1)]
for i in range(k): face('plank',[vs[i],vs[i+1],vs[k+2+i],vs[k+1+i]],[(0,i*.09),(0,i*.09+.09),(.9,i*.09+.09),(.9,i*.09)],(0,0,9) if 0 else tuple(V(vs[i])+V((.4,vs[i][1]*9+vs[i+1][1]*9,9*(vs[i][2]+vs[i+1][2]-.75)+.5))))
for x in(-.45,.45): f=tuple(range(k+1)); P=[V((x,-.27*math.cos(math.pi*i/k),.375+.20*math.sin(math.pi*i/k))) for i in f]; nn=(P[2]-P[0]).cross(P[4]-P[0]); f=f if nn.x*x>0 else f[::-1]; put('plank',[tuple(p) for p in P],[f],[[(P[i].y,P[i].z) for i in f]])
for x in(-.40,0,.40): box('iron',(x,0,.19),(.055,.555,.375)); [box('iron',(x,-.275*math.cos(math.pi*(i+.5)/k),.375+.205*math.sin(math.pi*(i+.5)/k)),(.055,.112,.012),rx(math.pi/2-math.pi*(i+.5)/k)) for i in range(k)]
box('iron',(0,-.285,.37),(.13,.025,.14)); torus('copper',(0,-.305,.35),.030,.008,SH,14,6); [torus('iron',(s*.465,0,.26),.06,.009,ry(1.5708),14,5) for s in(-1,1)]
def cask(y=0):   # lying down, tap towards -y
    def f():
        barrel((0,0,-.47),.43,.94,'log',False)
        for z,t in((.44,1),(-.44,-1)): n=20; v=[(.352*math.cos(6.2831853*j/n),.352*math.sin(6.2831853*j/n),z) for j in range(n)]; q=tuple(range(n)) if t>0 else tuple(range(n))[::-1]; put('plank',v,[q],[[(v[j][0],v[j][1]) for j in q]])
    return f
grp('casks')
for x,z in((-.95,.47),(0,.47),(.95,.47),(-.48,1.24),(.48,1.24)): moved(cask(),rx(math.pi/2)@rz(R(0,6)),(x,0,z)); log('deck',(x,-.42,z-.22),(x,-.56,z-.22),.020,8,1,0); log('iron',(x,-.53,z-.25),(x,-.53,z-.17),.012,8,1,0); box('deck',(x,-.53,z-.15),(.07,.018,.03))
for y in(-.30,.30): log('logdk',(-1.48,y,.06),(1.48,y,.06),.065,10,3); [box('logdk',(x,y,.13),(.16,.10,.12)) for x in(-1.40,-.48,.48,1.40)]
mug((.10,-.68,0)); lathe('clay',(.95,-.66,0),[(0,0),(.10,0),(.14,.10),(.13,.13),(.12,.10),(0,.02)],16)
grp('wine_rack'); box('deck',(0,-.015,.97),(1.66,.02,1.90)); [box('logdk',(s*.82,-.20,.96),(.06,.42,1.92)) for s in(-1,1)]; [box('logdk',(0,-.20,z),(1.74,.44,.06)) for z in(.06,1.92)]
g_=.2667; c_=[]
for s in(-1,1):   # slanted boards
    for k in range(-7,14):
        x0,z0=-.79,.09+k*g_*1.0; P=[]; 
        for x in np.linspace(-.79,.79,60):
            z=z0+(x+.79)*1.0 if s>0 else 1.89-(z0-.09)-(x+.79)
            if .09<=z<=1.89: P.append((x,z))
        if len(P)>6: (xa,za),(xb,zb)=P[0],P[-1]; box('plank',((xa+xb)/2,-.21,(za+zb)/2),(math.hypot(xb-xa,zb-za),.36,.014),ry(-math.atan2(zb-za,xb-xa)))
def wbot(m): return lambda:(lathe(m,(0,0,0),[(0,0),(.040,0),(.043,.02),(.043,.17),(.016,.24),(.015,.31),(0,.312)],12),log('wax' if m=='clay' else 'woolrust',(0,0,.285),(0,0,.322),.0185,8,1,0,cap='wax' if m=='clay' else 'woolrust'))
zc=[]
for i in range(14):
    for j in range(16):
        x=-.79+g_/2*i; z=.09+g_/2*j; 
        if (i+j)%2==1 and -.70<x<.70 and .2<z<1.80 and random.random()<.72: moved(wbot(('glaze','clay','glaze')[(i*j)%3]),rx(math.pi/2)@rz(R(0,6)),(x,-.07,z-.045))
grp('crates')
def crate(c,s,a=0):
    M=rz(a); c=V(c); sx,sy,sz=s
    for k in range(4): z=sz*(k+.5)/4; [box('plank',c+M@V((0,t*sy/2,z)),(sx,.025,sz/4-.012),M) for t in(-1,1)]; [box('plank',c+M@V((t*sx/2,0,z)),(.025,sy,sz/4-.012),M) for t in(-1,1)]
    [box('logdk',c+M@V((p*(sx/2+.01),q*(sy/2+.01),sz/2)),(.06,.06,sz),M) for p in(-1,1) for q in(-1,1)]; [box('plank',c+M@V((0,-sy/2+sy*(k+.5)/5,sz)),(sx,sy/5-.01,.025),M) for k in range(5)]; box('soot',c+M@V((0,0,sz/2)),(sx-.03,sy-.03,sz-.02),M)
crate((-.34,0,0),(.78,.72,.70),.04); crate((-.31,.02,.715),(.52,.5,.48),-.25)
for x,y,z,s in((.42,-.05,.23,1),(.55,.30,.20,.85),(.30,-.42,.19,.8)): cush('linen',(x,y,z),(.23*s,.20*s,.24*s),rz(x*5),.8,.75,n=24,k=12,wr=.022); cush('linen',(x,y,z+.25*s),(.07*s,.06*s,.06*s),I,.9,.9,n=14,k=6,wr=.01); torus('strawb',(x,y,z+.222*s),.062*s,.009,I,14,5)
grp('cheese_shelf'); [box('logdk',(s*.97,-.21,.95),(.06,.42,1.90)) for s in(-1,1)]; [box('deck',(0,-.21,z),(1.90,.40,.04)) for z in(.10,.55,1.0,1.45,1.88)]; box('deck',(0,-.012,.95),(1.9,.02,1.86))
def wheel(x,z,r,h,m='cheese'): lathe(m,(x,-.21,z),[(0,0),(r*.96,0),(r,.02),(r,h-.02),(r*.96,h),(0,h)],22)
for x,z,r,h in((-.68,.12,.17,.12),(-.66,.24,.16,.10),(-.26,.12,.17,.13),(.70,1.02,.17,.12),(.32,1.02,.16,.11),(.33,1.13,.14,.09)): wheel(x,z,r,h)
wheel(.20,.12,.16,.12,'wax'); wheel(.62,.12,.17,.13,'wax'); [moved(lambda:jar(0,0,1.15,m),I,(x,-.06,.548)) for x,m in((-.75,'clay'),(-.52,'glaze'),(-.28,'clay'),(-.02,'clay'))]
for i in range(8): ball('apple',(.28+(i%4)*.095+R(-.01,.01),-.28+(i//4)*.12,.612),(.046,.046,.042),12,8,.05,.95)
box('plank',(.42,-.22,.585),(.50,.34,.03)); [moved(lambda:jar(0,0,.95,m),I,(x,-.06,.998)) for x,m in((-.74,'glaze'),(-.50,'clay'),(-.30,'glaze'))]; loaf((-.55,-.21,1.53),.2); loaf((-.12,-.20,1.53),-.3,.9); [moved(lambda:bott(0,0,1,m),I,(x,-.07,1.448)) for x,m in((.25,'glaze'),(.38,'clay'),(.51,'glaze'),(.66,'clay'))]
grp('cask_table'); barrel((0,0,0),.37,.78,'log'); lathe('deck',(0,0,.78),[(0,0),(.52,0),(.53,.02),(.52,.045),(0,.045)],26); mug((.24,.10,.825)); mug((-.20,-.22,.825)); moved(lambda:wbot('glaze')(),I,(-.12,.20,.825)); lathe('iron',(.05,-.05,.825),[(0,0),(.06,0),(.05,.012),(0,.012)],12); log('wax',(.05,-.05,.835),(.05,-.05,.95),.026,10,1,.05,cap='wax'); ball('glow',(.05,-.05,.985),(.010,.010,.028),7,6); box('cheese',(.0,-.33,.845),(.14,.07,.045),rz(.3))
for x,y in((.85,.10),(-.75,.50)): lathe('deck',(x,y,.44),[(0,0),(.19,0),(.20,.02),(.19,.045),(0,.045)],18); [log('logdk',(x+.15*math.cos(a),y+.15*math.sin(a),0),(x+.09*math.cos(a),y+.09*math.sin(a),.45),.024,8,2) for a in(.3,2.4,4.5)]
grp('forge',True); stones((-1.0,-.55,0),(1,0,0),Z_,2.0,.80,None,.12); [stones((s*.98,-.55 if s>0 else .7,0),(0,s,0),Z_,1.25,.80,None,.10) for s in(-1,1)]; box('rock',(0,.05,.38),(1.9,1.2,.76)); [box('rock',(x,y,.83),s_) for x,y,s_ in((0,-.50,(2.04,.26,.10)),(-.88,.1,(.28,1.0,.10)),(.88,.1,(.28,1.0,.10)))]; box('soot',(0,.05,.775),(1.5,.95,.03))
for i in range(130): a=R(0,6.28); q=math.sqrt(R(0,1)); ball('glow' if i%4==0 else 'soot',(.66*q*math.cos(a),-.02+.34*q*math.sin(a),.80+.07*(1-q)),(R(.03,.055),R(.03,.055),.03),6,4,.3)
stones((-1.0,.45,.80),(1,0,0),Z_,2.0,.95,lambda a,c:0,.10); box('rock',(0,.60,1.85),(1.9,.24,2.1))
k=[(-1.0,-.55,1.62),(1.0,-.55,1.62),(1.0,.62,1.62),(-1.0,.62,1.62)]; t=[(-.42,.10,2.55),(.42,.10,2.55),(.42,.62,2.55),(-.42,.62,2.55)]
for i in range(4): j=(i+1)%4; c=V((0,.2,2.0)); m=(V(k[i])+V(k[j]))/2; [face('iron',[k[i],k[j],t[j],t[i]],[(0,0),(1,0),(.8,1),(.2,1)],o) for o in(tuple(m+(m-c)*9),(0,.2,1.2))]
box('iron',(0,-.55,1.62),(2.04,.05,.09)); [box('iron',(s*1.0,.03,1.62),(.05,1.18,.09)) for s in(-1,1)]; box('rock',(0,.36,2.75),(.84,.52,.44)); [log('iron',(s*.95,-.5,.85),(s*.95,-.5,1.6),.02,8,2,0) for s in(-1,1)]
log('iron',(-.55,-.72,.96),(-.1,.05,.86),.010,6,2,0); log('logdk',(-.68,-.94,.985),(-.55,-.72,.96),.02,8,1)
moved(lambda:(cush('leather',(0,0,0),(.20,.30,.10),I,.8,.7,n=22,k=10,wr=.01),box('deck',(0,0,.10),(.36,.62,.025)),box('deck',(0,0,-.10),(.36,.62,.025)),log('iron',(0,.28,0),(0,.62,-.02),.025,8,2,0),log('deck',(0,-.30,.10),(0,-.48,.11),.018,8,1)),rz(-1.35),(-1.32,-.05,.90)); [log('logdk',(-1.32+x,-.05+y,0),(-1.32+x,-.05+y,.80),.035,8,2) for x in(-.18,.18) for y in(-.1,.1)]
grp('anvil'); log('log',(0,0,0),(0,0,.52),.25,16,2,.04); [torus('iron',(0,0,z),.262,.012) for z in(.10,.42)]; box('iron',(0,0,.56),(.34,.20,.08)); box('iron',(0,0,.64),(.20,.12,.10)); box('iron',(.02,0,.75),(.42,.15,.13)); log('iron',(-.18,0,.76),(-.46,0,.79),.066,12,4,0,.008); moved(lambda:(log('deck',(0,0,0),(.32,0,0),.014,8,1),box('iron',(.33,0,0),(.055,.13,.055))),rz(.5),(.0,-.03,.845))
grp('grindstone'); moved(lambda:lathe('rock',(0,0,0),[(0,-.06),(.34,-.06),(.36,-.045),(.36,.045),(.34,.06),(0,.06)],30),rx(math.pi/2),(0,0,.72)); log('iron',(0,-.30,.72),(0,.30,.72),.018,8,1,0); [box('iron',(0,s*.066,.72),(.12,.012,.12)) for s in(-1,1)]; tube('iron',[(0,.30,.72),(0,.32,.72),(.0,.32,.86),(0,.42,.86)],.012); log('deck',(0,.36,.86),(0,.46,.86),.018,8,1)
for s in(-1,1): log('logdk',(-.42,s*.20,0),(-.05,s*.20,.74),.040,10,2); log('logdk',(.42,s*.20,0),(.05,s*.20,.74),.040,10,2); log('logdk',(-.95,s*.20,.34),(.36,s*.20,.34),.035,10,3)
box('deck',(-.84,0,.47),(.34,.50,.045)); [log('logdk',(-.95,s*.18,0),(-.90,s*.18,.45),.035,8,2) for s in(-1,1)]; box('deck',(.05,0,.26),(.72,.18,.12)); box('water' if 0 else 'glaze',(.05,0,.318),(.66,.13,.008)); moved(lambda:sword(.80,.032,'iron'),ry(1.35)@rz(1.57),(-.30,-.02,1.065))
grp('workbench'); [box('deck',(0,-.10-i*.145,.86),(2.2,.140,.07)) for i in range(5)]; [log('log',(s*.95,y,0),(s*.95,y,.82),.07,12,3) for s in(-1,1) for y in(-.12,-.62)]; box('plank',(0,-.37,.24),(1.9,.6,.04)); box('deck',(0,-.02,1.45),(2.1,.035,.75)); box('logdk',(0,-.03,1.84),(2.2,.06,.06))
for i,x in enumerate((-.85,-.62,-.40,-.15)): log('deck',(x,-.06,1.28),(x,-.06,1.56),.013,8,1); box('iron',(x,-.06,(1.60,1.60,1.20,1.22)[i]),((.11,.16,.03,.05)[i],.035,(.05,.035,.20,.16)[i]))
for x,a in((.15,.1),(.28,-.1)): tube('iron',[(x-.03,-.06,1.25),(x,-.06,1.48),(x+.035,-.06,1.62)],.008); tube('iron',[(x+.03,-.06,1.25),(x,-.06,1.48),(x-.035,-.06,1.62)],.008)
[torus('strawb',(.60,-.06-.006*i,1.50),.10+.012*i,.010,SH) for i in range(4)]; cush('leather',(-.6,-.38,.915),(.24,.18,.018),rz(.3),.3,.6,n=24,k=6,wr=.01); [log('iron',(.1+i*.06,-.25,.91),(.12+i*.06,-.48,.91),.014,6,1,0) for i in range(4)]; [moved(lambda:jar(0,0,.8,'clay'),I,(.82+.12*i,-.10-.15*i,.873)) for i in range(2)]; [box('silver',(-.15+R(-.02,.02),-.62+R(0,.02),.918+.0*i) if i==0 else (-.13+.11*i,-.60,.918),(.09,.19,.045),rz(R(-.1,.1))) for i in range(3)]; [log('logdk',(-.8+i*.0,-.25-.12*i,.31),(.1,-.25-.12*i,.31),.05,10,2) for i in range(3)]; cush('linen',(.55,-.36,.42),(.22,.19,.17),I,.8,.8,n=20,k=10,wr=.02)
grp('tanning_rack'); [log('log',(s*.72,0,0),(s*.66,0,1.75),.055,12,3) for s in(-1,1)]; [log('logdk',(-.80,0,z),(.80,0,z),.045,10,3) for z in(.28,1.66)]; [log('logdk',(s*.72,-.30,.03),(s*.72,.30,.03),.045,8,2) for s in(-1,1)]
def hide(u,v): a,b_=u*2-1,v*2-1; w=.46*(1-.16*math.cos(b_*6.3)*abs(b_)+.05*noise.noise(V((b_*4,a,3)))); return (a*w,.02*noise.noise(V((a*2,b_*2,5))),.97-b_*.56*(1+.10*math.cos(a*6.28)*-1))
sheet('leather',hide,18,20,.010); E_=[hide(u,v) for u,v in((0,.05),(.5,.0),(1,.05),(0,.35),(1,.35),(0,.68),(1,.68),(0,.97),(.5,1),(1,.97),(.25,0),(.75,0),(.25,1),(.75,1))]
for x,y,z in E_:
    q=(x*1.1,0,1.66) if z>1.35 else (x*1.1,0,.28) if z<.55 else (math.copysign(.69,x),0,z+.04); tube('strawb',[(x*.97,y,z+(.02 if z<1 else -.02)),q],.006,5)
grp('alchemy_table'); box('deck',(0,-.31,.88),(1.8,.62,.06)); [log('logdk',(s*.80,y,0),(s*.80,y,.85),.05,12,3) for s in(-1,1) for y in(-.08,-.54)]; box('deck',(0,-.31,.30),(1.66,.5,.04)); [box('logdk',(s*.84,-.12,1.35),(.05,.22,.90)) for s in(-1,1)]; [box('deck',(0,-.12,z),(1.68,.22,.035)) for z in(1.28,1.62)]; box('deck',(0,-.012,1.35),(1.7,.02,.9))
for i in range(11): m=('glaze','clay','gem','apple')[(i*5)%4]; z=(1.275,1.615)[i%2]; x=-.72+i*.144; (moved(lambda:bott(0,0,R(.75,1.0),m),I,(x,.03,z)) if i%3 else moved(lambda:jar(0,0,.9,m),I,(x,.03,z)))
lathe('clay',(-.55,-.38,.91),[(0,0),(.06,0),(.105,.09),(.095,.09),(.06,.02),(0,.018)],18); log('deck',(-.57,-.38,.94),(-.47,-.36,1.10),.016,8,1,.02,.024)   # mortar
for s in(0,2.09,4.19): tube('iron',[(.10*math.cos(s),-.36+.10*math.sin(s),.91),(.085*math.cos(s),-.36+.085*math.sin(s),1.03)],.008)
torus('iron',(0,-.36,1.03),.085,.008); lathe('copper',(0,-.36,1.0),[(0,0),(.06,.01),(.095,.07),(.085,.13),(.03,.18),(.026,.24),(.035,.25)],18); tube('copper',[(0,-.36,1.24),(.03,-.36,1.29),(.12,-.37,1.27),(.26,-.38,1.12),(.30,-.38,1.03)],.012,8); lathe('glaze',(.30,-.38,.91),[(0,0),(.05,0),(.065,.05),(.02,.11),(.022,.13)],14); ball('glow',(0,-.36,.945),(.025,.025,.03),8,6)
box('linen',(.60,-.38,.922),(.30,.22,.024),rz(.2)); box('leather',(.60,-.38,.914),(.33,.25,.012),rz(.2)); cards('herb_t',(-.25,-.50,.99),7,.16,.10,1.3,91,False); cards('lav_t',(-.28,-.14,1.23),8,.24,.13,.35,92); [moved(lambda:jar(0,0,1.3,m),I,(x,-.15,.30)) for x,m in((-.6,'clay'),(-.3,'clay'),(.1,'glaze'),(.45,'clay'))]
grp('enchant_table'); lathe('logdk',(0,0,0),[(.36,0),(.38,.06),(.20,.14),(.14,.40),(.18,.66),(.34,.80)],20); lathe('deck',(0,0,.80),[(0,0),(.60,0),(.62,.025),(.60,.055),(0,.055)],32); torus('silver',(0,0,.856),.54,.006,n=40); torus('silver',(0,0,.856),.36,.006,n=36)
for k in range(8): a=k*.7854; c,s=math.cos(a),math.sin(a); M=rz(a); box('silver',(.45*c,.45*s,.857),(.09,.008,.005),M@rz(.5)); box('silver',(.45*c,.45*s,.857),(.06,.008,.005),M@rz(-.8 if k%2 else 1.9))
for k in range(4): a=k*1.5708; b2=a+1.5708; P,Q=V((.36*math.cos(a),.36*math.sin(a),.857)),V((.36*math.cos(b2),.36*math.sin(b2),.857)); tube('silver',[tuple(P),tuple(Q)],.005,5)
for s in(0,2.09,4.19): tube('silver',[(.09*math.cos(s),.09*math.sin(s),.857),(.05*math.cos(s),.05*math.sin(s),.91),(.075*math.cos(s),.075*math.sin(s),.97)],.009)
ball('gem',(0,0,1.01),(.085,.085,.085),20,14)
for k,(r_,h_) in enumerate(((.03,.14),(.026,.11),(.028,.16))): a=.6+k*2.1; lathe('gem',(.46*math.cos(a)*1.0,.46*math.sin(a),.855),[(0,0),(r_*.6,0),(r_,h_*.35),(r_*.8,h_*.75),(0,h_)],6)
for a in(1.5,3.6,5.6): x,y=.50*math.cos(a),.50*math.sin(a); log('wax',(x,y,.855),(x,y,.855+R(.07,.13)),.024,10,1,.05,cap='wax'); ball('glow',(x,y,1.01),(.009,.009,.026),7,6)
box('leather',(-.20,-.44,.868),(.26,.18,.022),rz(-.4)); box('linen',(-.20,-.44,.879),(.24,.16,.012),rz(-.4))
if __name__=='__main__': exec(_main.replace('furn.pkl','under.pkl').replace("if __name__=='__main__':","if 1:",1))
