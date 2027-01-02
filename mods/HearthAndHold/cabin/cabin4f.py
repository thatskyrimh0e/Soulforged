import bpy,math,random,sys,numpy as np
from mathutils import Vector as V, Matrix, noise
random.seed(7); np.random.seed(7); R=random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
B={}
def put(m,vs,fs,uv,smooth=False):
    b=B.setdefault((m,smooth),[[],[],[],[]]); o=len(b[0]); r=random.random(); b[0]+=vs; b[1]+=[tuple(i+o for i in f) for f in fs]
    for f in uv: b[2]+=f; b[3]+=[r]*len(f)
def box(m,c,s,rot=None,taper=1,jit=0):
    hx,hy,hz=[a/2 for a in s]; L=max(range(3),key=lambda i:s[i]); ou,ov=R(0,50),R(0,50)
    P=[V((x*hx*(taper if z>0 else 1)+R(-jit,jit),y*hy*(taper if z>0 else 1)+R(-jit,jit),z*hz+R(-jit,jit))) for z in(-1,1) for y in(-1,1) for x in(-1,1)]
    F=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]; U=[]
    for f in F:
        n=(P[f[1]]-P[f[0]]).cross(P[f[2]]-P[f[0]]); k=max(range(3),key=lambda i:abs(n[i])); ax=[i for i in range(3) if i!=k]
        if ax[1]==L: ax.reverse()
        U.append([(P[i][ax[0]]+ou,P[i][ax[1]]+ov) for i in f])
    M=rot or Matrix(); put(m,[tuple(M@p+V(c)) for p in P],F,U)
def log(m,a,b,r,n=12,seg=None,wob=.04,r2=None,cap='logend'):
    a,b=V(a),V(b); d=b-a; L=d.length; q=d.to_track_quat('Z','Y').to_matrix(); seg=seg or max(1,int(L/.6)); o=R(0,90); vs=[]; r2=r2 or r
    for i in range(seg+1):
        t=i/seg
        for j in range(n):
            an=2*math.pi*j/n; rr=(r+(r2-r)*t)*(1+wob*noise.noise(V((math.cos(an)*1.3+o,math.sin(an)*1.3,t*L*1.1)))*2); vs.append(tuple(a+q@V((rr*math.cos(an),rr*math.sin(an),t*L))))
    fs=[];uv=[]
    for i in range(seg):
        for j in range(n): k=(j+1)%n; fs.append((i*n+j,i*n+k,i*n+n+k,i*n+n+j)); u0,u1=i*L/seg+o,(i+1)*L/seg+o; v0,v1=j*2*math.pi*r/n,(j+1)*2*math.pi*r/n; uv.append([(u0,v0),(u0,v1),(u1,v1),(u1,v0)])
    put(m,vs,fs,uv,True)
    for e in(0,seg):
        ring=vs[e*n:e*n+n]; f=tuple(range(n)); put(cap or m,ring,[f if e else f[::-1]],[[(r*math.cos(2*math.pi*j/n),r*math.sin(2*math.pi*j/n)) for j in(f if e else f[::-1])]])
def ball(m,c,s,n=10,k=7,jit=0,sq=1,rot=None):
    vs=[];o=R(0,99); pw=lambda x:math.copysign(abs(x)**sq,x)
    for i in range(k+1):
        t=math.pi*i/k
        for j in range(n):
            a=2*math.pi*j/n; d=V((pw(math.sin(t))*pw(math.cos(a)),pw(math.sin(t))*pw(math.sin(a)),pw(math.cos(t)))); w=1+jit*noise.noise(d*1.7+V((o,0,0))); p=V((d.x*s[0]*w,d.y*s[1]*w,d.z*s[2]*w)); vs.append(tuple((rot@p if rot else p)+V(c)))
    fs=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(k) for j in range(n)]
    put(m,vs,fs,[[(vs[q][0]+vs[q][1]*.3+o,vs[q][2]+vs[q][1]) for q in f] for f in fs],True)
def stones(org,u,v,w,h,skip=None,t=.16,sz=(.22,.5)):   # a wall of separate rounded stones
    org,u,v=V(org),V(u),V(v); n=u.cross(v); q=Matrix((u,v,n)).transposed(); y=0
    while y<h-.04:
        rh=min(R(.15,.3),h-y); x=-R(0,.1)
        while x<w:
            l=R(*sz); a,b=max(x,0),min(x+l,w)
            if b-a>.06 and not(skip and skip((a+b)/2,y+rh/2)):
                ball('stone',org+u*((a+b)/2)+v*(y+rh/2)+n*R(-.02,.03),((b-a)/2*1.07,rh/2*1.1,t),8,6,.3,.45,q)
            x+=l
        y+=rh
def rx(a): return Matrix.Rotation(a,3,'X')
def ry(a): return Matrix.Rotation(a,3,'Y')
def rz(a): return Matrix.Rotation(a,3,'Z')
S=1.25; H=10.5; roof=lambda x:H-S*abs(x); W=5.2; F,K=-7.,7.; A=math.atan(S); LZ=3.1; LY=1.2; G=-.45
# ---------- shell
for i in range(70):   # floorboards
    x=-W+.075+i*.15
    if x<W: box('floor',(x,0,-.06),(.145,14,.12))
for i in range(12):
    for j in range(8): box('tile',(-4.1+i*.72 if 0 else -4.85+i*.66,3.0+j*.52,.006),(.64,.5,.03))
for s in(-1,1):   # roof: inside boards, rafters, outside metal
    L=7.05*math.hypot(1,S)
    for i in range(int(L/.19)):
        d=(i+.5)*.19; c=V((s*d*math.cos(A),-.5,H-d*math.sin(A)+.06)); box('plank',c,(.186,16.2,.05),ry(s*A))
    mid=V((s*L/2*math.cos(A),-.5,H-L/2*math.sin(A)))+V((s*math.sin(A),0,math.cos(A)))*.22; box('metal',mid,(L+.25,16.6,.1),ry(s*A))
    for i in range(38): box('metal',mid+V((0,-8.2+i*.443,0))+V((s*math.sin(A),0,math.cos(A)))*.07,(L+.25,.035,.06),ry(s*A))
    for k in range(60):
        d=R(.5,L-1); ball('snow',V((s*d*math.cos(A),R(-7.6,6.6),H-d*math.sin(A)))+V((s*math.sin(A),0,math.cos(A)))*.29,(R(.2,.8),R(.25,1.1),.035),10,5,.6,1,ry(s*A))
    box('beamdk',V((s*L/2*math.cos(A),-8.82,H-L/2*math.sin(A)))+V((s*math.sin(A),0,math.cos(A)))*.08,(L+.2,.14,.42),ry(s*A))
    for y in(-6.6,-3.6,-.9,LY+.1,4.2,6.7): d=W/math.cos(A); log('log',(s*d*math.cos(A),y,H-d*math.sin(A)-.1),(0,y,H-.1),.17)
    log('log',(s*3.05,-8.5,roof(3.05)-.24),(s*3.05,7,roof(3.05)-.24),.2)
log('log',(0,-8.6,H-.35),(0,7.2,H-.35),.24)
box('snow',(0,-.5,H+.42),(.5,16.6,.12))
for s in(-1,1):   # side walls: logs outside, stone or logs inside
    for i in range(13): log('logdk',(s*(W+.22),F-.3,.15+i*.29),(s*(W+.22),K+.3,.15+i*.29),.165)
    box('plank',(s*(W+.02),0,2),(.05,14,4))
stones((-W+.02,-.2,0),(0,-1,0),(0,0,1),6.7,3.95,lambda a,b:.95<a<2.75 and b<1.55)
stones((W-.02,-6.9,0),(0,1,0),(0,0,1),13.8,3.95); stones((-W+.02,7,0),(0,-1,0),(0,0,1),4.0,2.7)
def gable(y,holes,top,m):
    z=.15
    while z<top:
        w=min(W+.3,(H-z)/S-.05); cuts=[-w]; 
        for x0,x1,z0,z1 in sorted(holes):
            if z0<z+.1 and z-.1<z1: cuts+=[x0,x1]
        cuts.append(w)
        for a,b in zip(cuts[::2],cuts[1::2]):
            if b-a>.05: log(m,(a,y,z),(b,y,z),.165)
        z+=.29
Hf=[(-4.0,-1.7,.75,2.55),(-.62,.62,-1,2.35),(1.7,4.0,.75,2.55)]; gable(F,Hf,3.2,'logdk')
Hb=[(-5.05,-4.0,-1,2.2),(-1.1,1.1,1.15,2.45),(-1.2,1.2,4.2,6.4)]; gable(K,Hb,10,'logdk'); 
stones((W-.1,K-.15,LZ+.1),(-1,0,0),(0,0,1),10.2,7,lambda a,b:abs(W-.1-a)>(H-b-LZ)/S-.35 or abs(W-.1-a)<1.25 and 1<b<3.4)
def window(x0,x1,z0,z1,y,nx,nz,d=.09,m='beamdk'):
    box('glass',((x0+x1)/2,y,(z0+z1)/2),(x1-x0,.015,z1-z0))
    for x in(x0,x1): box(m,(x,y,(z0+z1)/2),(.13,.42,z1-z0+.13))
    for z in(z0,z1): box(m,((x0+x1)/2,y,z),(x1-x0+.13,.42,.13))
    for i in range(1,nx): box(m,(x0+(x1-x0)*i/nx,y,(z0+z1)/2),(d*.6,.1,z1-z0))
    for i in range(1,nz): box(m,((x0+x1)/2,y,z0+(z1-z0)*i/nz),(x1-x0,.1,d*.6))
window(-4,-1.7,.75,2.55,F,3,1); window(1.7,4,.75,2.55,F,3,1); window(-1.1,1.1,1.15,2.45,K,4,3); window(-1.2,1.2,4.2,6.4,K,2,2)
# glass front
log('log',(-5.6,F,3.5),(5.6,F,3.5),.24); log('logdk',(-3.3,F,6.35),(3.3,F,6.35),.16)
g=lambda x:roof(x)-.3
for a,b in((-5.3,-3.5),(-3.5,-1.75),(-1.75,0),(0,1.75),(1.75,3.5),(3.5,5.3)):
    P=[(a,F,3.6),(b,F,3.6),(b,F,max(3.62,g(b))),(a,F,max(3.62,g(a)))]; put('glass',P,[(0,1,2,3)],[[(0,0)]*4])
for x in(-3.5,-1.75,0,1.75,3.5): box('beamdk',(x,F,(3.5+g(x))/2),(.17,.3,g(x)-3.5))
# door
box('beamdk',(-.66,F,1.2),(.14,.44,2.4)); box('beamdk',(.66,F,1.2),(.14,.44,2.4)); box('beamdk',(0,F,2.4),(1.46,.44,.14)); box('door',(0,F,1.16),(1.18,.09,2.32)); 
box('glass',(0,F-.06,1.45),(.72,.02,1.5)); box('door',(0,F-.075,1.45),(.05,.03,1.5)); ball('iron',(.48,F-.1,1.1),(.04,.05,.04))
# ---------- loft
for i in range(34):
    x=-W+.15+i*.306
    for a,b in(((LY,7.) if x<3.6 else (2.4,7.)),): box('floor',(x,(a+b)/2,LZ-.05),(.3,b-a,.1))
for y in(LY+.05,3.1,5.1): log('log',(-W,y,LZ-.3),((3.65 if y<2.4 else W),y,LZ-.3),.19 if y>2 else .25)
log('log',(-W-.1,LY,5.75+.2),(W*.72,LY,5.95),.25)
for x in(-3.9,3.62): log('log',(x,LY,0),(x,LY,roof(x)-.2),.24,14)
for x in(-1.5,1.15): log('log',(x,LY,0),(x,LY,LZ-.2),.17,14)
def rail(a,b,n,z0=.12,z1=1.0):
    a,b=V(a),V(b); up=V((0,0,1)); log('log',a+up*z1,b+up*z1,.085); log('log',a+up*z0,b+up*z0,.07)
    for i in range(n): p=a.lerp(b,(i+.5)/n); log('log',p+up*z0,p+up*z1,.045,8)
rail((-W+.2,LY,LZ),(-3.9,LY,LZ),4); rail((-3.9,LY,LZ),(0,LY,LZ),14); rail((0,LY,LZ),(3.6,LY,LZ),13); rail((3.62,LY,LZ),(3.62,2.4,LZ),4)
N=16; y0=-2.3; run=.295
for i in range(N):
    y=y0+i*run; z=(i+1)*LZ/N; box('floor',(4.38,y+run/2,z-.05),(1.45,run+.05,.1)); box('beamdk',(4.38,y+.03,z-.14),(1.4,.04,.16))
for x in(3.64,5.06): box('beam',(x,y0+N*run/2,LZ/2-.15),(.11,math.hypot(N*run,LZ),.34),rx(math.atan2(LZ,N*run)))
rail((3.64,y0,.15),(3.64,y0+N*run-1.2,LZ-.8),14,.1,.98); log('log',(3.64,y0-.05,0),(3.64,y0-.05,1.35),.15)
# ---------- fireplace + chimney
fy=-2.05
stones((-W+.5,fy+1.35,0),(0,-1,0),(0,0,1),2.7,6.2,lambda a,b:.55<a<2.15 and .55<b<1.75 or abs(a-1.35)>1.35-max(0,b-4.2)*.45)
for s in(-1,1): stones((-W+(.5 if s>0 else 0),fy+s*1.35,0),(-s,0,0),(0,0,1),.5,4.2)
box('stonebk',(-W+.18,fy,2.9),(.5,2.5,2.5)); box('stonebk',(-W+.18,fy,.25),(.5,2.5,.6)); box('soot',(-W-.02,fy,1.15),(.06,1.7,1.25)); box('soot',(-W+.2,fy,.56),(.7,1.6,.05))
box('beam',(-W+.62,fy,2.05),(.5,3.1,.2)); box('beam',(-W+.75,fy,.42),(.8,3.0,.1))
for s in(-1,0,1): box('beam',(-W+.95,fy+s*1.43,.2),(.3,.12,.4))
for i in range(44): y=fy-1.33+(i%15)*.19+(i//15%2)*.09; log('logdk',(-W+.55,y,.09+(i//15)*.115),(-W+1.0+R(-.03,.03),y,.09+(i//15)*.115),R(.055,.075),9,1)
for i in range(4): log('logdk',(-W+.25,fy-.45+R(-.1,.1),.66+i*.05),(-W+.4,fy+.45+R(-.1,.1),.68+i*.08),.07)
for i in range(26): x=R(-.5,.5); h=R(.2,.62)*(1-abs(x)*.9); ball('fire',(-W+R(.2,.42),fy+x,.68+h*.55),(.035+h*.06,.05+h*.09,h*.55),8,8,.7)
for s in(-1,1):   # chimney outside
    stones((-7.05 if s<0 else -5.75,fy+(-.75 if s<0 else .75),G),(1,0,0) if s<0 else(-1,0,0),(0,0,1),1.3,11.2); 
stones((-7.05,fy+.75,G),(0,-1,0),(0,0,1),1.5,11.2); stones((-5.75,fy-.75,3),(0,1,0),(0,0,1),1.5,7.75); box('stonebk',(-6.4,fy,5.1),(1.2,1.4,11)); box('stonecap',(-6.4,fy,10.82),(1.75,1.95,.16)); box('snow',(-6.4,fy,10.94),(1.6,1.8,.1))
# ---------- dormer
box('logdk',(-6.0,3.5,3.0),(.9,3.6,1.5)); box('metal',(-6.0,3.5,3.95),(1.5,4.1,.1),ry(-.2)); box('snow',(-6.1,3.5,4.03),(1.3,3.9,.07),ry(-.2))
for i in range(3): y=2.3+i*1.2; box('beamdk',(-6.46,y,3.15),(.06,1.08,1.08)); box('glow',(-6.49,y,3.15),(.03,.92,.92)); box('beamdk',(-6.51,y,3.15),(.03,.05,.92))
# ---------- deck, steps
for i in range(24): box('deck',(0,-7.25-i*.165,-.06),(12.6,.155,.07))
for i in range(3): box('deckside',(0,-11.2,-.17-i*.13),(12.6,.06,.12))
for s in(-1,1):
    for i in range(3): box('deckside',(s*6.3,-9.2,-.17-i*.13),(.06,4,.12))
for s in(-1,1): log('log',(s*5.35,-8.5,-.1),(s*5.35,-8.5,roof(5.35)-.1),.17)
box('deck',(0,-11.5,-.28),(2.6,.45,.08)); box('deckside',(0,-11.5,-.38),(2.6,.4,.14))
for k in range(26): x=R(-6,6); ball('snow',(x,R(-11,-8.6),-.02),(R(.2,.9),R(.15,.4),.025),10,4,.7)
def adir(c,a,snow=True,m='chair'):
    M=rz(a); T=lambda p:M@V(p)+V(c)
    for i in range(7): x=-.27+i*.09; box(m,T((x,.33,.66)),(.08,.03,.85-abs(i-3)*.05),M@rx(-.38))
    for i in range(6): box(m,T((0,-.28+i*.1,.37-i*.022)),(.6,.09,.03),M@rx(-.22))
    for s in(-1,1): box(m,T((s*.36,-.02,.58)),(.14,.78,.035),M); box(m,T((s*.33,-.32,.28)),(.05,.1,.58),M); box(m,T((s*.3,.15,.22)),(.04,1.0,.12),M@rx(-.38)); box(m,T((s*.33,.3,.33)),(.04,.09,.5),M)
    if snow: ball('snow',T((0,-.05,.38)),(.27,.24,.05),12,5,.3,.7,M); [ball('snow',T((s*.36,-.05,.61)),(.07,.34,.025),10,4,.3,1,M) for s in(-1,1)]; ball('snow',T((0,.5,1.06)),(.28,.05,.03),10,4,.3,1,M)
def bench(c,a):
    M=rz(a); T=lambda p:M@V(p)+V(c)
    for i in range(4): box('chair',T((0,-.2+i*.13,.45)),(1.6,.12,.035),M)
    for i in range(15): box('chair',T((-.72+i*.103,.3,.72)),(.045,.03,.46),M@rx(-.12))
    box('chair',T((0,.33,.97)),(1.6,.05,.09),M@rx(-.12)); box('chair',T((0,.28,.5)),(1.6,.05,.07),M)
    for s in(-1,1): box('chair',T((s*.76,-.22,.33)),(.07,.07,.66),M); box('chair',T((s*.76,.3,.5)),(.07,.07,1.0),M); box('chair',T((s*.76,.02,.68)),(.09,.6,.04),M)
bench((-2.9,-7.75,-.02),0); bench((4.7,-7.9,-.02),0); adir((2.6,-8.3,-.02),.35,False)
px,py=-1.6,-14.6
adir((px-2.3,py-.3,G),math.pi/2+.25); adir((px-1.5,py+1.75,G),.75); adir((px+.55,py+2.2,G),-.2)
for r in range(6):   # fire pit of stacked flat stones
    n=17
    for i in range(n):
        a=2*math.pi*(i+r*.5)/n+R(-.04,.04); ball('stone',(px+1.15*math.cos(a),py+1.15*math.sin(a),G+.05+r*.09),(.2,.24,.062),9,5,.35,.55,rz(a))
for i in range(30): a=2*math.pi*i/30; ball('snow',(px+1.15*math.cos(a),py+1.15*math.sin(a),G+.6),(.22,.2,.06),9,5,.3,1,rz(a))
ball('soot',(px,py,G+.1),(.95,.95,.06)); 
for i in range(5): a=i*1.25; log('logdk',(px+.6*math.cos(a),py+.6*math.sin(a),G+.18),(px-.1*math.cos(a),py-.1*math.sin(a),G+.62),.07)
# ---------- wreaths, garlands, lanterns
def wreath(c,r):
    for i in range(240): a=R(0,6.283); q=R(0,6.28); rr=.07; ball('berry' if random.random()<.8 else 'pine',(c[0]+(r+rr*math.cos(q))*math.cos(a),c[1]+rr*math.sin(q)-.05,c[2]+(r+rr*math.cos(q))*math.sin(a)),(.032,)*3,6,4)
wreath((-2.85,F-.32,1.95),.27); wreath((2.85,F-.32,1.95),.27)
def needles(c,n,sp,m='pine',l=.14):
    vs=[];fs=[]
    for i in range(n):
        p=V(c)+V((R(-1,1)*sp[0],R(-1,1)*sp[1],R(-1,1)*sp[2])); d=V((R(-1,1),R(-1,1),R(-1,.5))).normalized()*l; e=d.cross(V((R(-1,1),R(-1,1),R(-1,1)))).normalized()*.008; o=len(vs); vs+=[tuple(p-e),tuple(p+e),tuple(p+d)]; fs.append((o,o+1,o+2))
    put(m,vs,fs,[[(0,0)]*3]*len(fs))
for s in(-1,1):
    for i in range(14): z=2.45-i*.13; needles((s*.98,F-.3,z),90,(.06,.05,.07)); ball('berry',(s*.98+R(-.07,.07),F-.38,z),(.025,)*3,6,4)
LT=[]
def lantern(p,n):
    p,n=V(p),V(n); box('iron',p+n*.03,(.1,.1,.26)); box('glow',p+n*.17,(.11,.11,.22)); 
    for a in(-1,1):
        for b in(-1,1): box('iron',p+n*.17+V((a*.065,b*.065,0)),(.015,.015,.26))
    box('iron',p+n*.17+V((0,0,.14)),(.19,.19,.03),None,.5); box('iron',p+n*.17-V((0,0,.13)),(.16,.16,.02)); LT.append((p+n*.34,26))
for x in(-1.25,1.25): lantern((x,F-.2,2.15),(0,-1,0))
for y in(-5.7,.2): lantern((-W+.22,y,2.1),(1,0,0))
for y in(-4.6,-.6,2.6): lantern((W-.22,y,(2.2 if y<-2 else 3.2 if y<1 else 4.0)),(-1,0,0))
# ---------- kitchen
def cab(x0,x1,z0,z1,y,dp,n):
    box('cab',((x0+x1)/2,y-dp/2,(z0+z1)/2),(x1-x0,dp,z1-z0)); w=(x1-x0)/n
    for i in range(n): cx=x0+w*(i+.5); f=y-dp; box('cabf',(cx,f-.012,(z0+z1)/2),(w-.03,.025,z1-z0-.04)); box('cab',(cx,f-.02,(z0+z1)/2),(w-.17,.02,z1-z0-.19)); ball('iron',(cx+w*.36,f-.05,(z0+z1)/2+(.2 if z0<1 else -.2)),(.018,.02,.05))
KB=6.78
cab(-3.9,-.5,.08,.9,KB,.62,6); cab(.5,2.0,.08,.9,KB,.62,3); cab(-.5,.5,.08,.66,KB,.62,2); box('iron',(0,KB-.34,.79),(.98,.68,.26)); box('soot',(0,KB-.34,.925),(.84,.5,.01)); cab(3.0,4.9,.08,.9,KB,.62,3)
for a,b in((-3.95,-.5),(.5,2.0),(3.0,4.95)): box('counter',((a+b)/2,KB-.32,.93),(b-a,.68,.06))
stones((4.9,KB+.02,.95),(-1,0,0),(0,0,1),8.9,1.75,lambda a,b:abs(4.9-a)<1.2 and b>.1,.05,(.15,.35))
cab(3.1,4.9,1.5,2.6,KB,.36,3); cab(1.25,1.95,1.5,2.6,KB,.36,1)
for z in(1.55,2.05): box('beam',(-2.6,KB-.17,z),(2.6,.3,.05)); [ (ball('jar',(-3.8+i*.2,KB-.17,z+.1),(.06,.06,.09),10,6,0,.6) if i%3 else needles((-3.8+i*.2,KB-.17,z+.17),130,(.07,.06,.06),'leaf',.09)) for i in range(13)]
def plant(c,s=1):
    ball('pot',(c[0],c[1],c[2]+.13*s),(.13*s,.13*s,.14*s),14,8,0,.85)
    for i in range(16): a=R(0,6.28); h=R(.25,.5)*s; e=(c[0]+math.cos(a)*h*.6,c[1]+math.sin(a)*h*.6,c[2]+.22*s+h*.8); log('leaf',(c[0],c[1],c[2]+.2*s),e,.005,5,1,0,cap=None); needles(e,40,(.06*s,)*3,'leaf',.08*s); m=V((c[0],c[1],c[2]+.2*s)).lerp(V(e),.6); needles(m,30,(.06*s,)*3,'leaf',.07*s)
plant((-.9,KB-.4,.96),.7); plant((4.3,KB-.4,.96),.8); plant((-1.5,KB-.35,.96),.5)
box('beam',(-1.1,3.55,.77),(2.3,1.05,.09)); [box('beam',(-1.1+a*1.0,3.55+b*.4,.37),(.12,.12,.74)) for a in(-1,1) for b in(-1,1)]; plant((-1.1,3.55,.81),.9); 
def chair(c,a):
    M=rz(a); T=lambda p:M@V(p)+V(c); box('chairdk',T((0,0,.46)),(.44,.42,.04),M)
    for s in(-1,1): box('chairdk',T((s*.19,-.18,.22)),(.045,.045,.45),M); box('chairdk',T((s*.19,.19,.5)),(.045,.045,1.0),M)
    for i in range(4): box('chairdk',T((-.12+i*.08,.19,.74)),(.035,.02,.44),M)
    box('chairdk',T((0,.19,.97)),(.42,.03,.08),M); box('chairdk',T((0,.19,.53)),(.4,.03,.05),M)
for x in(-1.75,-1.1,-.45): chair((x,2.85,0),math.pi); chair((x,4.25,0),0)
# ---------- living room
def fur(c,rx_,ry_,n,l,z):   # fluffy round rug
    vs=[];fs=[]
    for i in range(n):
        a=R(0,6.283); r=math.sqrt(random.random())*(1+.06*noise.noise(V((math.cos(a)*2,math.sin(a)*2,1)))); x,y=c[0]+rx_*r*math.cos(a),c[1]+ry_*r*math.sin(a); k=noise.noise(V((x*3,y*3,5))); d=V((math.cos(a)*.35*r+k*.7+R(-.35,.35),math.sin(a)*.35*r+noise.noise(V((x*3,y*3,9)))*.7+R(-.35,.35),1)).normalized()*l*R(.7,1.2); e=V((R(-1,1),R(-1,1),0)).normalized()*.0045; p=V((x,y,z)); q=p+d*.55; t=p+d+V((d.x,d.y,-.3*l))*.5; o=len(vs); vs+=[tuple(p-e),tuple(p+e),tuple(q+e*.8),tuple(q-e*.8),tuple(t)]; fs+=[(o,o+1,o+2,o+3),(o+3,o+2,o+4)]
    put('fur',vs,fs,[[(0,0)]*len(f) for f in fs],True); ball('fur',(c[0],c[1],z),(rx_*.98,ry_*.98,.03),40,5,0)
def cushion(m,c,s,a=0,tilt=0,sq=.55): ball(m,c,s,20,12,.12,sq,rz(a)@rx(tilt))
def sofa(c,a):
    M=rz(a); T=lambda p:M@V(p)+V(c); q=lambda m,p,s,z=.28,r=None: ball(m,T(p),s,28,14,.05,z,M@(r or Matrix.Identity(3)))
    q('sofa',(0,0,.24),(1.45,.5,.17)); [q('sofa',(s*1.4,0,.38),(.17,.52,.3)) for s in(-1,1)]; q('sofa',(0,.44,.5),(1.4,.16,.36))
    for s in(-1,0,1): q('sofa',(s*.83,-.08,.47),(.415,.44,.11),.35); q('sofa',(s*.83,.26,.76),(.4,.15,.25),.45,rx(-.2))
    for i,(x,m) in enumerate(((-1.1,'knit'),(-.72,'cream'),(.25,'dark'),(.78,'brown'),(1.15,'cream'))): cushion(m,T((x,.02,.74)),(.25,.1,.23),a+R(-.25,.25),-.35)
    vs=[];nu,nv=26,40   # throw draped over the arm
    for i in range(nv+1):
        t=i/nv*1.75-.55
        for j in range(nu+1):
            u=(j/nu-.5)*.75; f=.02*math.sin(u*34+t*3)+.012*math.sin(u*61)
            p=(1.1+min(0,0)+(t if t<.5 else .5+ (.0)),u-.1,.0); x=1.0+ (t if t<.55 else .55+.03+f); z=(.71+f if t<.5 else .71-(t-.5)+f*.3); x=1.0+min(t,.6)+(f+.02 if t>.5 else 0); vs.append(tuple(T((x,u-.1,z))))
    fs=[(i*(nu+1)+j,i*(nu+1)+j+1,(i+1)*(nu+1)+j+1,(i+1)*(nu+1)+j) for i in range(nv) for j in range(nu)]; put('knit',vs,fs,[[(vs[k][1]*1.,vs[k][2]+vs[k][0]) for k in f] for f in fs],True)
sofa((2.35,-3.1,0),-math.pi/2)
def flat(m,c,w,d,z=.02): put(m,[(c[0]-w/2,c[1]-d/2,z),(c[0]+w/2,c[1]-d/2,z),(c[0]+w/2,c[1]+d/2,z),(c[0]-w/2,c[1]+d/2,z)],[(0,1,2,3)],[[(0,0),(w,0),(w,d),(0,d)]])
flat('rug',(-.7,-3.0),5.0,4.4,.03); box('rugedge',(-.7,-3.0,.012),(5.06,4.46,.03))
# stump coffee table
n=96; lv=14; vs=[]; cx,cy=-.75,-3.1
for i in range(lv+1):
    t=i/lv; z=.02+.46*t
    for j in range(n):
        a=2*math.pi*j/n; lob=.055*math.sin(a*3+.6)+.05*math.sin(a*7+2)+.035*math.sin(a*12)+.05*noise.noise(V((math.cos(a)*2.5,math.sin(a)*2.5,8))); r=(.78+lob)*(.78+.22*abs(2*t-1)**1.3 if t<.9 else 1-.25*(t-.9))*(1+.12*noise.noise(V((math.cos(a)*3,math.sin(a)*3,t*2)))); vs.append((cx+r*1.1*math.cos(a),cy+r*math.sin(a),z))
fs=[(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for i in range(lv) for j in range(n)]; put('bark',vs,fs,[[(vs[k][2]*1.5,(k%n)*.05) for k in f] for f in fs],True)
top=vs[-n:]; c=(cx,cy,.485); put('stumptop',top+[c],[(j,(j+1)%n,n) for j in range(n)],[[(p[0]-cx,p[1]-cy) for p in(top[j],top[(j+1)%n],c)] for j in range(n)])
ball('iron',(cx,cy,.5),(.3,.3,.025),24,5,0,.6); plant((cx-.1,cy+.08,.52),.7)
def candle(p,h=.16,r=.045,e=3): log('wax',p,(p[0],p[1],p[2]+h),r,14,2,.03,cap='wax'); ball('flame',(p[0],p[1],p[2]+h+.035),(.011,.011,.035)); LT.append((V((p[0],p[1],p[2]+h+.1)),e)) if e else 0
candle((cx+.14,cy-.05,.52),.14); [candle((-W+.72,fy+y,2.15),R(.1,.25),.045,0) for y in(-1.3,-1.1,1.0,1.2)]
fur((-3.0,-2.05),.75,1.0,50000,.09,.02); adir((-3.35,-5.3,0),2.5,False); ball('knit',V((-3.3,-5.25,.47)),(.27,.24,.07),16,8,.1,.6); plant((-4.6,-6.3,0),1.3); plant((4.6,-6.1,0),1.6)
box('beam',(-4.75,-.35+.9,.45),(.55,1.5,.85)); [box('cab',(-4.46,.18+i*.72,.45),(.03,.66,.72)) for i in range(2)]; plant((-4.75,.95,.88),.7); candle((-4.7,.3,.88),.2)
# ---------- loft bedroom
bx,by=0,4.9; z=LZ
for s in(-1,1): log('log',(bx+s*1.15,by+1.25,z),(bx+s*1.15,by+1.25,z+1.35),.1); log('log',(bx+s*1.15,by-1.15,z),(bx+s*1.15,by-1.15,z+.75),.1); log('log',(bx+s*1.15,by-1.15,z+.38),(bx+s*1.15,by+1.25,z+.38),.09)
for i in range(6): log('log',(bx-1.15,by+1.25,z+.45+i*.15),(bx+1.15,by+1.25,z+.45+i*.15),.075)
log('log',(bx-1.15,by-1.15,z+.38),(bx+1.15,by-1.15,z+.38),.09); ball('linen',(bx,by,z+.52),(1.1,1.2,.2),28,12,.03,.25)
nu,nv=70,60; vs=[]
for i in range(nv+1):
    for j in range(nu+1):
        u=(j/nu-.5)*3.5; w=(i/nv)*2.35-1.75; ov=max(0,abs(u)-1.14); of=max(0,-1.2-w); nz=.035*noise.noise(V((u*2.2,w*2.2,0)))+.02*noise.noise(V((u*6,w*6,3))); fold=.05*math.sin(w*9+1)*min(1,ov*3)+.05*math.sin(u*8)*min(1,of*3)
        vs.append((bx+math.copysign(min(abs(u),1.16)+(fold+.03 if ov else 0),u),by+max(w,-1.25)-(fold+.03 if of else 0),z+.76+nz-max(ov*.95,of*.95)))
fs=[(i*(nu+1)+j,i*(nu+1)+j+1,(i+1)*(nu+1)+j+1,(i+1)*(nu+1)+j) for i in range(nv) for j in range(nu)]; put('blanket',vs,fs,[[(vs[k][0],vs[k][1]+vs[k][2]) for k in f] for f in fs],True)
for s in(-1,1): cushion('linen',(bx+s*.55,by+.95,z+.92),(.44,.15,.26),R(-.1,.1),-.45); cushion('cream',(bx+s*.45,by+.68,z+.9),(.32,.13,.23),R(-.15,.15),-.5)
cushion('dark',(bx,by+.5,z+.88),(.26,.11,.18),0,-.5)
for s in(-1,1): log('bark',(bx+s*1.65,by+1.0,z),(bx+s*1.65,by+1.0,z+.55),.27,16,4,.1,cap='stumptop'); candle((bx+s*1.65,by+.95,z+.55),.18,.05,8)
fur((0,2.55),1.75,1.05,110000,.1,LZ+.02); box('rugdk',(0,2.9,LZ+.008),(5.4,2.9,.016))
for p,m in(((-.9,2.35),'brown'),((-.35,2.7),'cream'),((.95,2.3),'knit')): ball(m,(p[0],p[1],LZ+.2),(.34,.34,.12),24,10,.06,.7)
[candle((x,y,LZ),R(.12,.3),.05,5 if i%2 else 0) for i,(x,y) in enumerate(((-2.4,2.0),(-2.55,2.15),(-2.3,2.2),(2.5,2.0),(2.35,2.2),(2.6,2.25)))]
plant((-2.9,1.9,LZ),1.1)
def strings(a,b,n,sag): 
    a,b=V(a),V(b); p=[a.lerp(b,i/n)-V((0,0,sag*math.sin(math.pi*((i/n*4)%1)))) for i in range(n+1)]
    for i in range(n): log('iron',p[i],p[i+1],.004,4,1,0,cap=None); i%2==0 and ball('bulb',p[i]-V((0,0,.03)),(.018,.018,.026),8,6)
strings((-4.6,LY-.28,4.3),(4.0,LY-.28,4.3),110,.14); [strings((s*4.4,F+.3,4.75),(s*4.4,LY,4.75),100,.12) for s in(-1,1)]; [strings((s*4.9,F+.3,4.1),(0,F+.3,roof(0)-.7),96,.06) for s in(-1,1)]

# ================= NORDIC CLUTTER (stand-ins for the real pieces)
def tuft(m,P,l,w=.006):
    vs=[];fs=[]
    for p,n in P:
        k=noise.noise(p*4); d=(n+V((R(-.5,.5),R(-.5,.5),R(-.5,.5)))+V((k,noise.noise(p*4+V((9,0,0))),-.35))*.8).normalized()*l*R(.6,1.2); e=d.cross(V((R(-1,1),R(-1,1),R(-1,1)))).normalized()*w; q=p+d*.6; t=p+d+n*(-.3*l); o=len(vs); vs+=[tuple(p-e),tuple(p+e),tuple(q+e*.7),tuple(q-e*.7),tuple(t)]; fs+=[(o,o+1,o+2,o+3),(o+3,o+2,o+4)]
    put(m,vs,fs,[[(0,0)]*len(f) for f in fs],True)
def pelt(m,c,u,v,L,wd,n=16000,l=.055,drop=None):   # animal hide shape, flat or draped
    c,u,v=V(c),V(u).normalized(),V(v).normalized(); nn=u.cross(v); P=[]; 
    def ins(a,b):
        if (a/.78)**2+(b/(.62+.1*math.sin(a*5)))**2<1: return True
        for sa in(-1,1):
            for sb in(-1,1):
                t=((a-sa*.45)*sa*.45+(b-sb*.4)*sb*.75)/.765; 
                if 0<t<.5:
                    px_=a-sa*.45-sa*.45*t/.87; py_=b-sb*.4-sb*.75*t/.87
                    if px_*px_+py_*py_<(.17-.14*t)**2*1.6: return True
        return abs(b)<.09 and -1.15<a<-.6 or (a-.85)**2+b*b<.035
    gs=.045; vs=[];fs=[]
    def pos(a,b):
        p=c+u*a*L/2+v*b*wd/2
        if drop:
            e=b*wd/2
            if e>drop: p=c+u*a*L/2+v*drop-V((0,0,e-drop))
        return p
    while len(P)<n:
        a,b=R(-1.15,1.05),R(-1.1,1.1)
        if ins(a,b): P.append((pos(a,b),nn if not(drop and b*wd/2>drop) else v))
    for i in range(50):
        for j in range(50):
            a,b=-1.15+i*gs,-1.1+j*gs
            if ins(a+gs/2,b+gs/2): o=len(vs); vs+=[tuple(pos(*q)) for q in((a,b),(a+gs,b),(a+gs,b+gs),(a,b+gs))]; fs.append((o,o+1,o+2,o+3))
    put(m,vs,fs,[[(0,0)]*4]*len(fs)); tuft(m,P,l)
def curve(m,P,r0,r1):
    for i in range(len(P)-1): t=i/(len(P)-1); t2=(i+1)/(len(P)-1); log(m,P[i],P[i+1],r0+(r1-r0)*t,8,1,.02,r0+(r1-r0)*t2,cap=m)
def head(c,n,sc=1,big=True):   # mounted elk head on a shield plaque
    c,n=V(c),V(n).normalized(); sd=V((0,0,1)).cross(n); Mx=Matrix((sd,V((0,0,1)),n)).transposed(); T=lambda x,y,z:c+Mx@(V((x,y,z))*sc)
    for i in range(4): box('beamdk',T(-.18+i*.12,0,.02),(.115*sc,(.62 if 0<i<3 else .5)*sc,.05*sc),Mx)
    ball('hide',T(0,0,.2),(.15*sc,.2*sc,.24*sc),14,10,.1,1,Mx); ball('hide',T(0,.16,.42),(.115*sc,.13*sc,.18*sc),14,10,.1,1,Mx); ball('hide',T(0,.06,.62),(.07*sc,.075*sc,.19*sc),12,8,.1,1,Mx); ball('soot',T(0,.04,.79),(.05*sc,.045*sc,.04*sc),10,6,0,1,Mx)
    for s_ in(-1,1):
        ball('hide',T(s_*.16,.25,.33),(.1*sc,.045*sc,.03*sc),8,6,0,1,Mx); ball('soot',T(s_*.1,.19,.5),(.02*sc,)*3,8,6)
        A=[T(s_*(.06+.42*math.sin(t*1.5)),.27+.75*t**.9,.38-.22*t) for t in[i/7 for i in range(8)]]; curve('antler',A,.03*sc,.008*sc)
        for i in(1,2,4,5): curve('antler',[A[i],A[i]+Mx@V((s_*.04,.1,.1))*sc,A[i]+Mx@V((s_*.02,.24,.15))*sc],.018*sc,.005*sc)
def icandle(p,h=.11,e=0): log('wax',p,(p[0],p[1],p[2]+h),.021,10,1,.03,cap='wax'); ball('flame',(p[0],p[1],p[2]+h+.03),(.01,.01,.032)); e and LT.append((V((p[0],p[1],p[2]+h+.12)),e))
def arm(a,b,dip=.12,r=.012):
    a,b=V(a),V(b); curve('iron',[a.lerp(b,t)+V((0,0,-dip*math.sin(math.pi*t)*(1.4-t))) for t in[i/8 for i in range(9)]],r,r)
def cup(p): log('iron',p,(p[0],p[1],p[2]+.02),.05,14,1,0,cap='iron')
def chandelier(c,top,rad=.75,n=8,tier=True,e=60):   # imperial style iron
    c=V(c); N_=36
    def ring(z,rr,k,off):
        for i in range(N_): a,b=6.2832*i/N_,6.2832*(i+1)/N_; log('iron',c+V((rr*math.cos(a),rr*math.sin(a),z)),c+V((rr*math.cos(b),rr*math.sin(b),z)),.02,8,1,0,cap='iron')
        for i in range(k): a=6.2832*(i+off)/k; p=c+V((rr*math.cos(a),rr*math.sin(a),z+.02)); cup(p); icandle(p+V((0,0,.02))); arm(c+V((0,0,z+.0)),c+V((rr*math.cos(a),rr*math.sin(a),z)),.14)
    ring(0,rad,n,0); tier and ring(.42,rad*.55,n//2+1,.5); log('iron',c+V((0,0,-.2)),c+V((0,0,.75)),.032,10,1,0,cap='iron'); ball('iron',c+V((0,0,-.22)),(.06,.06,.08)); ball('iron',c+V((0,0,.2)),(.07,.07,.05))
    for i in range(4): a=6.2832*(i+.5)/4; log('iron',c+V((rad*math.cos(a),rad*math.sin(a),0)),c+V((0,0,.85)),.008,6,1,0,cap='iron')
    z=c.z+.85; i=0
    while z<top: box('iron',(c.x,c.y,z),(.04 if i%2 else .012,.012 if i%2 else .04,.075)); z+=.06; i+=1
    LT.append((c+V((0,0,-.35)),e)); LT.append((c+V((0,0,.95)),e*.6))
def candelabra(c,h=1.55,e=22):
    c=V(c); log('iron',c+V((0,0,.12)),c+V((0,0,h)),.02,10,1,0,cap='iron')
    for z in(.35,h*.5,h*.8): ball('iron',c+V((0,0,z)),(.035,.035,.03))
    for i in range(3): a=2.094*i; curve('iron',[c+V((0,0,.28)),c+V((.12*math.cos(a),.12*math.sin(a),.2)),c+V((.2*math.cos(a),.2*math.sin(a),.05)),c+V((.27*math.cos(a),.27*math.sin(a),.015))],.018,.014)
    cup(c+V((0,0,h))); icandle(c+V((0,0,h+.02)),.15)
    for i in range(5): a=1.2566*i; p=c+V((.27*math.cos(a),.27*math.sin(a),h-.08)); arm(c+V((0,0,h-.18)),p,.1,.01); cup(p); icandle(p+V((0,0,.02)),R(.08,.13))
    LT.append((c+V((0,0,h+.35)),e))
def barrel(c,rr=.3,h=.85,m='log',lid=True):
    k=10;n=20;vs=[]
    for i in range(k+1):
        t=i/k; q=rr*(.82+.18*math.sin(math.pi*t))
        for j in range(n): a=6.2832*j/n; vs.append((c[0]+q*math.cos(a),c[1]+q*math.sin(a),c[2]+h*t))
    put(m,vs,[(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for i in range(k) for j in range(n)],[[(h*i/k,j*.09),(h*i/k,j*.09+.09),(h*(i+1)/k,j*.09+.09),(h*(i+1)/k,j*.09)] for i in range(k) for j in range(n)],True)
    lid and put('plank',[(c[0]+rr*.8*math.cos(6.2832*j/n),c[1]+rr*.8*math.sin(6.2832*j/n),c[2]+h-.03) for j in range(n)],[tuple(range(n))],[[(math.cos(6.2832*j/n)*.3,math.sin(6.2832*j/n)*.3) for j in range(n)]])
    for t in(.12,.34,.66,.88): q=rr*(.835+.18*math.sin(math.pi*t)); log('iron',(c[0],c[1],c[2]+h*t-.02),(c[0],c[1],c[2]+h*t+.02),q,n,1,0,cap=None)
def chest(c,a=0,w_=.95):
    M=rz(a); T=lambda x,y,z:V(c)+M@V((x,y,z)); box('beam',T(0,0,.2),(w_,.5,.38),M); log('beam',T(-w_/2,0,.39),T(w_/2,0,.39),.25,16,2,0,cap='beam')
    for x in(-.42,-.14,.14,.42): X=x*w_; log('iron',T(X-.025,0,.39),T(X+.025,0,.39),.258,16,1,0,cap='iron'); box('iron',T(X,0,.2),(.05,.515,.39),M)
    box('iron',T(0,-.27,.38),(.14,.03,.16),M)
def tankard(c): log('beam',c,(c[0],c[1],c[2]+.14),.05,12,1,0,cap='soot'); [log('iron',(c[0],c[1],c[2]+z),(c[0],c[1],c[2]+z+.015),.053,12,1,0,cap=None) for z in(.02,.11)]; curve('iron',[V(c)+V((.05,0,.11)),V(c)+V((.095,0,.1)),V(c)+V((.095,0,.045)),V(c)+V((.05,0,.03))],.008,.008)
def books(c,w_,a=0,lean=False):
    M=rz(a); x=0
    while x<w_: t=R(.025,.06); h=R(.18,.27); box(random.choice(('bookr','bookg','bookb','beamdk')),V(c)+M@V((x+t/2,R(-.01,.02),h/2)),(t*.93,.15,h),M@ry(R(-.03,.03))); x+=t
def shield(c,n,rr=.4,cl='bookb'):
    c,n=V(c),V(n).normalized(); log('beam',c,c+n*.035,rr,28,1,0,cap=cl); log('iron',c,c+n*.045,rr+.012,28,1,0,cap=None); ball('iron',c+n*.05,(.09,.09,.09),14,8); sd=V((0,0,1)).cross(n); Mx=Matrix((sd,V((0,0,1)),n)).transposed()
    for a in(0,1.5708): box('iron',c+n*.042,(rr*1.9,.045,.012),Mx@rz(a))
def sword(c,n,a,L=1.0,axe=False):
    c,n=V(c),V(n).normalized(); sd=V((0,0,1)).cross(n); Mx=Matrix((sd,V((0,0,1)),n)).transposed()@rz(a); T=lambda x,y:c+Mx@V((x,y,0))
    if axe: box('beam',T(0,0),(.035,L,.03),Mx); [box('steel',T(s_*.13,L*.38),(.2,.26,.015),Mx) for s_ in(-1,1)]
    else: box('steel',T(0,.12),(.055,L*.75,.012),Mx); box('iron',T(0,-L*.28),(.24,.04,.03),Mx); log('hide',T(0,-L*.29),T(0,-L*.47),.016,8,1); ball('iron',T(0,-L*.49),(.03,.03,.03))
def banner(c,n,w_,h,col):
    c,n=V(c),V(n).normalized(); sd=V((0,0,1)).cross(n); vs=[];k=20;q=10
    for i in range(k+1):
        for j in range(q+1): u=(j/q-.5); z=-h*i/k-(0 if i<k else .18*(.5-abs(u))*2); vs.append(tuple(c+sd*u*w_+V((0,0,z))+n*(.04+.025*math.sin(j*1.9)*i/k)))
    def strip(m,f0,f1): put(m,vs,[(i*(q+1)+j,i*(q+1)+j+1,(i+1)*(q+1)+j+1,(i+1)*(q+1)+j) for i in range(k) for j in range(q) if f0<=j<f1],[[(vs[z_][0]+vs[z_][1],vs[z_][2]) for z_ in(i*(q+1)+j,i*(q+1)+j+1,(i+1)*(q+1)+j+1,(i+1)*(q+1)+j)] for i in range(k) for j in range(q) if f0<=j<f1],True)
    strip('gold',0,1); strip(col,1,9); strip('gold',9,10); log('beam',c+n*.04-sd*(w_/2+.1),c+n*.04+sd*(w_/2+.1),.025,8,1)
    Mx=Matrix((sd,V((0,0,1)),n)).transposed(); z0=c+n*.075+V((0,0,-h*.45))   # knotwork diamond
    for s_ in(1,.55):
        for a,b in(((0,.3),(.2,0)),((.2,0),(0,-.3)),((0,-.3),(-.2,0)),((-.2,0),(0,.3))): log('gold',z0+Mx@V((a[0]*s_*w_,a[1]*s_*w_*1.4,0)),z0+Mx@V((b[0]*s_*w_,b[1]*s_*w_*1.4,0)),.014,6,1,0,cap='gold')
def herbs(p,m='leaf',n=150): log('chair',p,(p[0],p[1],p[2]-.12),.004,5,1,0,cap=None); needles((p[0],p[1],p[2]-.27),n,(.05,.05,.13),m,.1)
def garlic(p):
    log('chair',p,(p[0],p[1],p[2]-.5),.01,5,1,0,cap=None)
    for i in range(14): a=i*2.4; ball('wax',(p[0]+.045*math.cos(a),p[1]+.045*math.sin(a),p[2]-.08-i*.032),(.032,.032,.034),9,6)
def dragon(c,d,sc=1):   # carved dragon head beam end
    c,d=V(c),V(d).normalized(); up=V((0,0,1)); curve('beam',[c,c+d*.35*sc+up*.25*sc,c+d*.5*sc+up*.6*sc,c+d*.72*sc+up*.85*sc],.15*sc,.11*sc); ball('beam',c+d*.9*sc+up*.88*sc,(.12*sc,.24*sc if abs(d.y)>.5 else .12*sc,.1*sc),10,8,.2); curve('beam',[c+d*.95*sc+up*.82*sc,c+d*1.25*sc+up*.8*sc,c+d*1.38*sc+up*.9*sc],.08*sc,.03*sc)
    for s_ in(-1,1): sd=up.cross(d)*s_; curve('beam',[c+d*.8*sc+up*.96*sc+sd*.07*sc,c+d*.6*sc+up*1.12*sc+sd*.16*sc,c+d*.42*sc+up*1.3*sc+sd*.14*sc],.035*sc,.008*sc)
# --- great room
dragon((0,-8.7,H-.15),(0,-1,0),1.15)
chandelier((0,-2.7,4.7),H-.5,.95,10,True,95); chandelier((-1.1,3.55,1.98),2.72,.42,6,False,42)
candelabra((-3.75,-.3,0)); candelabra((-4.1,-4.3,0)); candelabra((3.1,.75,0)); candelabra((2.9,-5.6,0))
head((-W+.58,fy,3.35),(1,0,0),1.15); head((W-.3,-3.1,3.0),(-1,0,0),.95)
shield((W-.28,-5.2,2.25),(-1,0,0),.42,'bookr'); sword((W-.24,-5.2,2.25),(-1,0,0),.8,1.3); sword((W-.25,-5.2,2.25),(-1,0,0),-.8,1.3,True)
banner((-W+.24,-4.85,3.55),(1,0,0),.85,1.9,'bookb')
pelt('furbr',(2.22,-3.5,.69),(0,-1,0),(1,0,0),1.5,1.15,15000,.07); pelt('furgr',(2.68,-2.6,1.12),(0,-1,0),(-1,0,0),1.35,1.2,15000,.07,.16)
pelt('furbr',(-2.0,-5.6,.035),(1,.25,0),(-.25,1,0),2.3,1.7,24000,.06)
barrel((-4.55,-6.4,0)); barrel((3.0,1.7,0)); barrel((2.55,2.05,0),.27,.75); chest((1.3,-6.25,0),math.pi)
for q_ in((cx+.35,cy+.2,.5),(cx-.42,cy-.25,.5)): tankard(q_)
books((-W+.68,fy-.85,2.15),.45,math.pi/2); tankard((-4.75,.1,.88))
# --- kitchen: stone cooking hearth, cauldron, hanging food
for a_,b_ in(((1.95,KB-.75,0),.25),((2.8,KB-.75,0),.25)): stones(a_,(1,0,0),(0,0,1),b_,1.55,None,.1,(.15,.3))
box('stonebk',(2.07,KB-.35,.77),(.22,.75,1.55)); box('stonebk',(2.93,KB-.35,.77),(.22,.75,1.55)); box('stonebk',(2.5,KB-.3,.14),(1.1,.85,.28)); box('soot',(2.5,KB-.04,.9),(.8,.03,1.3)); box('beam',(2.5,KB-.72,1.6),(1.35,.22,.18)); stones((1.95,KB-.7,1.7),(1,0,0),(0,0,1),1.1,1.05,None,.1,(.18,.35)); box('stonebk',(2.5,KB-.34,2.2),(1.05,.65,1.1))
for i in range(4): log('logdk',(2.25,KB-.35+R(-.12,.12),.34+i*.04),(2.75,KB-.35+R(-.12,.12),.36+i*.04),.045)
for i in range(20): x=R(-.25,.25); h=R(.12,.36)*(1-abs(x)*1.5); ball('fire',(2.5+x,KB-.35+R(-.1,.1),.42+h*.5),(.04,.03,h*.5),8,8,.7)
ball('iron',(2.5,KB-.38,1.02),(.24,.24,.19),18,10,0,.8); log('iron',(2.5,KB-.38,1.15),(2.5,KB-.38,1.5),.01,6,1,0,cap=None); LT.append((V((2.5,KB-.95,.75)),45))
log('beam',(-3.6,5.9,2.42),(1.6,5.9,2.42),.035,8)
for i,x in enumerate((-3.3,-2.8,-2.3,-1.9,.25,.7,1.2)): (herbs if i%2 else garlic)((x,5.9,2.4)) if i not in(2,5) else ball('hide',(x,5.9,2.1),(.09,.09,.2),10,8,.2)
barrel((4.55,5.55,0),.3,.8); barrel((4.6,4.9,0),.26,.7,'log',False); [ball('berry',(4.6+R(-.14,.14),4.9+R(-.14,.14),.66+R(0,.08)),(.045,)*3,9,6) for _ in range(22)]
for x,y in((-1.8,3.3),(-1.1,3.9),(-.4,3.25)): tankard((x,y,.815)); log('steel',(x+.2,y,.815),(x+.2,y,.825),.11,18,1,0,cap='steel')
ball('bread',(-1.65,3.75,.87),(.16,.1,.07),12,8,.2); log('cheese',(-.55,3.7,.815),(-.55,3.7,.9),.12,20,1,0,cap='cheese')
# --- loft
head((0,K-.22,LZ+3.9) if 0 else (2.25,K-.3,LZ+2.0),(0,-1,0),.8); pelt('furbr',(bx-.15,by-.35,z+.86),(1,.15,0),(-.15,1,0),2.1,1.5,24000,.07); candelabra((-2.3,5.7,LZ)); candelabra((2.3,5.9,LZ)); chest((-3.5,4.3,LZ),math.pi/2,1.0); books((-1.85,by+1.05,LZ+.56),.18); chandelier((0,3.3,7.0),H-.5,.6,7,False,60)
# ================= WING: follower room and bath
X0,X1,Xb=-9.9,-2.1,-14.2; Y0,Y1=7.35,12.9; YM=(Y0+Y1)/2; WH=2.75; RS=.85; rr_=lambda y:WH+RS*((Y1-Y0)/2-abs(y-YM))
for i in range(38): y=Y0+.07+i*.148; y<Y1 and box('floor',((X0+X1)/2,y,-.05),(X1-X0,.143,.1))
for i in range(18):
    for j in range(13): box('tile',(Xb+.13+i*.25,Y0+.2+j*.43,-.03),(.24,.415,.06)) if not(-13.5<Xb+.13+i*.25<-10.9 and 9.1<Y0+.2+j*.43<11.9) else None
def wall(a,b,hole,m='log'):   # log wall, inner face
    a,b=V(a),V(b); d=(b-a).normalized(); L=(b-a).length; z=.14
    while z<WH+.05:
        cs=[0]+[q for h_ in sorted(hole) if h_[2]<z<h_[3] for q in h_[:2]]+[L]
        for p_,q_ in zip(cs[::2],cs[1::2]): q_-p_>.05 and log(m,a+d*p_+V((0,0,z)),a+d*q_+V((0,0,z)),.15)
        z+=.272
wall((Xb,Y1,0),(X1,Y1,0),[(1.0,3.2,.9,2.3),(7.55,8.85,1.0,2.15)]); wall((Xb,Y0,0),(X1,Y0,0),[(9.15,10.2,-1,2.2)]); wall((X1,Y0,0),(X1,Y1,0),[]); wall((Xb,Y0,0),(Xb,Y1,0),[]); wall((X0,Y0,0),(X0,Y1,0),[(.35,1.3,-1,2.2)])
window(Xb+1.0,Xb+3.2,.9,2.3,Y1,4,2); window(Xb+7.55,Xb+8.85,1.0,2.15,Y1,3,2)
for x in(X0,X1,Xb):
    for i in range(20): y=Y0+(i+.5)*(Y1-Y0)/20; h=rr_(y)-WH; box('plank',(x,y,WH+h/2),(.1,(Y1-Y0)/20-.005,h+.1))
AR=math.atan(RS)
for s_ in(-1,1):
    L=(Y1-Y0+.9)/2/math.cos(AR)
    for i in range(18): d_=(i+.5)*L/18; box('plank',((Xb+X1)/2,YM+s_*d_*math.cos(AR),WH+RS*(Y1-Y0)/2-d_*math.sin(AR)+.06),(X1-Xb+.5,L/18-.005,.05),rx(-s_*AR))
    m_=V(((Xb+X1)/2,YM+s_*L/2*math.cos(AR),WH+RS*(Y1-Y0)/2-L/2*math.sin(AR)+.16)); box('metal',m_,(X1-Xb+.9,L,.08),rx(-s_*AR)); box('snow',m_+V((0,0,.09)),(X1-Xb+.8,L-.15,.07),rx(-s_*AR))
    for x in(-13,-11.4,-8.4,-6,-3.6): log('log',(x,YM+s_*2.85,rr_(YM+2.85)-.08),(x,YM,rr_(YM)-.08),.11)
for x in(-13,-11.4,-8.4,-6,-3.6): log('log',(x,Y0,WH+.05),(x,Y1,WH+.05),.13)
log('log',(Xb,YM,rr_(YM)-.1),(X1,YM,rr_(YM)-.1),.15)
def bunk(x,y,a):
    M=rz(a); T=lambda p:M@V(p)+V((x,y,0))
    for sx in(-1,1):
        for sy in(-1,1): log('log',T((sx*1.05,sy*.5,0)),T((sx*1.05,sy*.5,2.15)),.065); ball('log',T((sx*1.05,sy*.5,2.18)),(.08,.08,.08))
    for k,z_ in enumerate((.38,1.4)):
        for sy in(-1,1): log('log',T((-1.05,sy*.5,z_)),T((1.05,sy*.5,z_)),.055)
        for sx in(-1,1): [log('log',T((sx*1.05,-.5,z_+h)),T((sx*1.05,.5,z_+h)),.045) for h in(0,.18,.36)]
        ball('linen',T((0,0,z_+.1)),(1.0,.47,.12),24,10,.04,.3,M); ball('blanket' if k else 'brown',T((.22,0,z_+.14)),(.8,.52,.115),30,12,.14,.35,M); ball('linen',T((-.76,0,z_+.25)),(.2,.34,.09),16,8,.08,.6,M)
        u_=M@V((0,1,0)); v_=M@V((-1,0,0)); pelt('furgr' if k else 'furbr',T((.45,0,z_+.27)),u_,v_,1.0,.95,9000,.055)
    for i in range(6): log('log',T((.55,-.62,.25+i*.3)),T((.95,-.62,.25+i*.3)),.028,8)
    for q_ in(.55,.95): log('log',T((q_,-.66,0)),T((q_,-.56,1.95)),.035,8)
bunk(-8.75,12.1,0); bunk(-3.5,12.1,0)
for x in(-9.1,-8.2,-4.0,-3.1): chest((x,11.0,0),0,.78)
# fireplace on the far wall, over to the side
fx=X0+.15
for s_ in(-1,1): stones((X0+.75,YM+s_*.55+(0 if s_>0 else -.45)+.0,0),(0,1,0),(0,0,1),.45,1.5,None,.12,(.2,.4)); box('stonebk',(X0+.4,YM+s_*.78,.75),(.6,.42,1.5))
box('beam',(X0+.5,YM,1.58),(.75,2.2,.17)); stones((X0+.6,YM-.85,1.68),(0,1,0),(0,0,1),1.7,2.9,lambda a,b:abs(a-.85)>.85-max(0,b-1.0)*.3,.12); box('stonebk',(X0+.3,YM,2.6),(.5,1.5,1.9)); box('soot',(X0+.14,YM,.75),(.06,1.2,1.5)); box('stonebk',(X0+.45,YM,.08),(.9,2.1,.16))
for i in range(4): log('logdk',(X0+.42+R(-.08,.08),YM-.35,.24+i*.05),(X0+.42+R(-.08,.08),YM+.35,.26+i*.05),.055)
for i in range(22): y=R(-.35,.35); h=R(.15,.5)*(1-abs(y)*1.2); ball('fire',(X0+.42+R(-.08,.08),YM+y,.3+h*.5),(.035,.045,h*.5),8,8,.7)
LT.append((V((X0+1.05,YM,.75)),85)); head((X0+.72,YM,2.55),(1,0,0),.95); [candle((X0+.6,YM+y,1.67),R(.1,.2),.04,0) for y in(-.9,-.75,.8)]; books((X0+.55,YM+.05,1.67),.4,math.pi/2)
box('beam',(-6.05,9.9,.76),(1.9,.95,.08)); [box('beam',(-6.05+a*.8,9.9+b*.36,.37),(.11,.11,.74)) for a in(-1,1) for b in(-1,1)]
for x in(-6.6,-5.5):
    for y in(9.1,10.7): log('bark',(x,y,0),(x,y,.45),.19,14,3,.08,cap='stumptop')
pelt('furbr',(-6.05,9.9,.02),(1,0,0),(0,1,0),3.4,2.9,42000,.07)
for x,y in((-6.7,9.7),(-5.5,10.1),(-5.4,9.65)): tankard((x,y,.8))
ball('bread',(-6.1,10.05,.86),(.16,.1,.07),12,8,.2); icandle((-6.05,9.75,.8),.16,8); icandle((-5.95,9.82,.8),.1); tankard((-6.35,10.15,.8)); chandelier((-6.05,9.9,2.35),rr_(YM)-.25,.62,8,False,75)
banner((-6.0,Y1-.17,3.4) if 0 else (X1-.17,9.2,2.6),(-1,0,0),.8,1.7,'bookr'); shield((-7.15,Y1-.19,1.75),(0,-1,0),.33,'bookg'); shield((-4.95,Y1-.19,1.75),(0,-1,0),.33,'bookr')
for z_ in(.3,.8,1.3,1.8): box('beam',(-7.6,Y0+.33,z_),(1.5,.3,.05)); books((-8.28,Y0+.33,z_+.03),1.1 if z_<1.5 else .6)
for x in(-8.37,-6.83): box('beam',(x,Y0+.33,1.05),(.07,.33,2.1))
for i in range(4): x=-3.55+i*.26; sword((x,Y0+.28,.78),(0,-1,0) if 0 else (0,1,0),0 if i%2 else math.pi,1.25,i==2)
box('beam',(-3.15,Y0+.24,.95),(1.25,.08,.1)); box('beam',(-3.15,Y0+.3,.12),(1.25,.3,.12)); candelabra((-2.6,11.0,0)); candelabra((-9.3,8.95,0)); barrel((-2.55,8.1,0),.27,.75)
# bath: sunken hot spring
bcx,bcy=-12.2,10.5
for k in range(3):
    n=26-k*2
    for i in range(n): a=6.2832*i/n; ball('stone',(bcx+(1.5-k*.03)*math.cos(a),bcy+(1.55-k*.03)*math.sin(a),.1-k*.25),(.21,.24,.17),9,6,.4,.55,rz(a))
put('pool',[(bcx+1.5*math.cos(6.2832*i/40),bcy+1.55*math.sin(6.2832*i/40),.06) for i in range(40)],[tuple(range(40))],[[(math.cos(6.2832*i/40),math.sin(6.2832*i/40)) for i in range(40)]])
ball('poolbed',(bcx,bcy,-.95),(1.6,1.65,.85),30,10,.05); 
for i in range(40): a=6.2832*i/40; box('tile',(bcx+1.9*math.cos(a),bcy+1.95*math.sin(a),-.035),(.85,.34,.06),rz(a))
box('stonebk',((Xb+X0)/2,Y0+.85,-.1),(X0-Xb,1.7,.1)); box('stonebk',((Xb+X0)/2,Y1-.35,-.1),(X0-Xb,.7,.1))
for x in(-5.05,-4.0): box('beamdk',(x,Y0-.05,1.1),(.14,.75,2.25))
box('beamdk',(-4.52,Y0-.05,2.25),(1.2,.75,.15))
for y in(Y0+.35,Y0+1.3): box('beamdk',(X0,y,1.1),(.42,.14,2.25))
box('beamdk',(X0,Y0+.82,2.25),(.42,1.1,.15))
for i in range(7): candle((bcx+1.72*math.cos(2.0+i*.33),bcy+1.75*math.sin(2.0+i*.33),.18),R(.08,.22),.045,5 if i%3==0 else 0)
stones((Xb+.16,Y1-.2,0),(0,-1,0),(0,0,1),5.2,2.7,None,.1); [icandle((Xb+.3+.0,y,1.75),.14) for y in(9.6,11.4)]; [box('iron',(Xb+.28,y,1.72),(.2,.12,.03)) for y in(9.6,11.4)]
barrel((-10.45,12.2,0),.3,.8); box('beam',(-11.9,Y0+.5,.42),(1.8,.45,.07)); [box('beam',(-11.9+a*.75,Y0+.5,.2),(.1,.4,.4)) for a in(-1,1)]
for i in range(3): box(('linen','cream','brown')[i],(-12.3,Y0+.5,.49+i*.07),(.45,.32,.065),rz(R(-.1,.1)))
plant((-13.75,12.35,0),1.3); plant((-10.5,8.3,0),1.1); candelabra((-13.7,8.3,0)); pelt('furgr',(-11.9,8.45,0.03),(1,0,0),(0,1,0),1.7,1.1,14000,.06); herbs((-11.4,9.0,2.6)); herbs((-13,9.0,2.6),'leaf'); chandelier((bcx,bcy,2.25),rr_(YM)-.25,.5,6,False,70)
shield((X0-.2,11.4,1.8),(-1,0,0),.38,'bookb')

# ================= STABLE
sx0,sx1,sy0,sy1=10.,19.6,-3.2,2.4; sw=(sx1-sx0)/3; SM=(sy0+sy1)/2; SH=3.45+G; SS=.95; srf=lambda y:SH+SS*((sy1-sy0)/2-abs(y-SM))
box('dirt',((sx0+sx1)/2,SM-.5,G-.04),(sx1-sx0+.5,sy1-sy0+1.6,.14))
for a_,b_ in(((sx0,sy1,0),(sx1,sy1,0)),((sx0,sy0+.1,0),(sx0,sy1,0)),((sx1,sy0+.1,0),(sx1,sy1,0))):
    a_,b_=V(a_),V(b_); d_=(b_-a_).normalized(); n_=V((d_.y,-d_.x,0)); q0=a_+V((0,0,G)); 
    for f_ in(1,-1):
        o_=a_ if f_>0 else b_; stones((o_.x+n_.x*f_*.1,o_.y+n_.y*f_*.1,G),d_*f_,(0,0,1),(b_-a_).length,.75,None,.14,(.25,.55))
    for i in range(9): z=G+.88+i*.29; log('logdk',a_+V((0,0,z))-d_*.25,b_+V((0,0,z))+d_*.25,.155)
for x in(sx0,sx1):   # gable ends
    for i in range(18): y=sy0+(i+.5)*(sy1-sy0)/18; h=srf(y)-SH+.1; box('beamdk',(x,y,SH+h/2-.05),(.1,(sy1-sy0)/18-.01,h))
SA=math.atan(SS)
for s_ in(-1,1):
    L=((sy1-sy0)/2+(.55 if s_<0 else .6))/math.cos(SA); top=SH+SS*(sy1-sy0)/2
    for i in range(17): d_=(i+.5)*L/17; box('plank',((sx0+sx1)/2,SM+s_*d_*math.cos(SA),top-d_*math.sin(SA)+.07),(sx1-sx0+1.2,L/17-.006,.05),rx(-s_*SA))
    m_=V(((sx0+sx1)/2,SM+s_*L/2*math.cos(SA),top-L/2*math.sin(SA)+.17)); box('metal',m_,(sx1-sx0+1.4,L+.1,.09),rx(-s_*SA)); box('snow',m_+V((0,0,.1)),(sx1-sx0+1.3,L-.25,.09),rx(-s_*SA))
    for k in range(4): x=sx0+k*sw; log('log',(x,SM+s_*L*math.cos(SA)*.97,top-L*.97*math.sin(SA)-.07),(x,SM,top-.07),.12)
    for x in(sx0-.62,sx1+.62): box('beamdk',V((x,m_.y,m_.z-.1)),(.1,L+.15,.32),rx(-s_*SA))
log('log',(sx0-.5,SM,top-.15),(sx1+.5,SM,top-.15),.16); dragon((sx0-.5,SM,top+.02),(-1,0,0),.7); dragon((sx1+.5,SM,top+.02),(1,0,0),.7)
log('log',(sx0-.4,sy0,SH+.02),(sx1+.4,sy0,SH+.02),.18)
for k in range(4):
    x=sx0+k*sw; log('log',(x,sy0,G),(x,sy0,SH),.19); k in(1,2) and [log('log',(x,sy0,G+.3+i*.3),(x,sy1,G+.3+i*.3),.1) for i in range(5)]
    for d_ in((-1,1) if 0<k<3 else ((1,) if k==0 else (-1,))): log('log',(x,sy0,SH-.75),(x+d_*.75,sy0,SH-.05),.09)
for k in range(3):   # half doors, straw, feed
    a_=sx0+k*sw+.25; b_=a_+sw-.5; cx_=(a_+b_)/2; op=k==1
    M=rz(-1.25) if op else Matrix.Identity(3); T=lambda x,z,y=0:V((a_,sy0,G))+M@V((x,y-.02,z))
    for i in range(13): w_=(b_-a_)/13; box('chair',T((i+.5)*w_,.72),(w_-.012,.05,1.1),M)
    for z_ in(.3,1.15): box('beamdk',T((b_-a_)/2,z_,-.045),(b_-a_,.05,.13),M)
    ln=math.hypot(b_-a_,.85); box('beamdk',T((b_-a_)/2,.72,-.045),(ln,.045,.12),M@ry(-math.atan2(.85,b_-a_))); box('iron',T(.16,.3,-.08),(.34,.02,.06),M); box('iron',T(.16,1.15,-.08),(.34,.02,.06),M); ball('iron',T(b_-a_-.14,.85,-.08),(.03,.04,.03))
    needles((cx_,SM+.3,G+.09),5200,(1.25,2.2,.05),'straw',.26)
    for i in range(5): needles((cx_+R(-.5,.5),sy1-.75+R(-.2,.2),G+.25+i*.07),900,(.55,.4,.14),'straw',.25)
    box('beam',(cx_,sy1-.45,G+1.05),(2.0,.5,.06)); box('beam',(cx_,sy1-.7,G+1.2),(2.0,.05,.34)); needles((cx_,sy1-.45,G+1.2),900,(.9,.2,.08),'straw',.2)
    for i in range(4): box('chairdk',(cx_-.33+i*.22,sy0-.21,SH-.36),(.21,.05,.32)); 
    horse_=[(cx_+.1*math.cos(q),sy0-.25,SH-.36+.12*math.sin(q)) for q in[-1.0+5.15*i/12-.05 for i in range(13)]]; curve('steel',horse_,.018,.018)
for x in(sx0,sx0+sw,sx0+2*sw,sx1): lantern((x,sy0-.19,G+2.05),(0,-1,0))
def bale(c,a=0):
    M=rz(a); box('strawb',c,(1.0,.5,.44),M,1,.02); P=[]
    for i in range(800):
        k=random.choice((0,1,2)); p=[R(-.5,.5),R(-.25,.25),R(-.22,.22)]; sg=random.choice((-1,1)); p[k]=(.5,.25,.22)[k]*sg; n_=V((0,0,0)); n_[k]=sg; P.append((V(c)+M@V(p),M@n_))
    tuft('straw',P,.07,.004)
    for x in(-.22,.22): box('chair',V(c)+M@V((x,0,0)),(.02,.53,.47),M)
for c_ in((9.0,-2.3,G+.22),(9.05,-1.75,G+.22),(8.0,-2.2,G+.22),(9.0,-2.05,G+.67),(8.6,-.9,G+.22)): bale(c_,R(-.12,.12))
def trough(c,a=0):
    M=rz(a); T=lambda x,y,z:V(c)+M@V((x,y,z)); box('log',T(0,0,.2),(1.9,.55,.06),M)
    for y in(-.28,.28): box('log',T(0,y,.38),(1.9,.06,.42),M)
    for x in(-.95,.95): box('log',T(x,0,.34),(.07,.62,.56),M)
    box('ice',T(0,0,.5),(1.8,.5,.02),M)
trough((17.9,-5.3,G),.1)
# saddle on a rack
def saddle(c,a=0):
    M=rz(a); T=lambda x,y,z:V(c)+M@V((x,y,z)); log('log',T(-.45,0,.95),T(.45,0,.95),.09); [log('log',T(x,y_,0),T(x,0,.95),.045) for x in(-.38,.38) for y_ in(-.3,.3)]
    vs=[];
    for i in range(17):
        for j in range(21): u=i/16*2-1; v=j/20*2-1; an=v*1.9; rr=.17+.02*abs(u); vs.append(tuple(T(u*.3,rr*math.sin(an) if abs(an)<1.57 else math.copysign(rr+.02,v),.95+(rr*math.cos(an) if abs(an)<1.57 else -(abs(an)-1.57)*.75)+.1*abs(u)**2.5*(1-abs(v)))))
    put('brown',vs,[(i*21+j,i*21+j+1,(i+1)*21+j+1,(i+1)*21+j) for i in range(16) for j in range(20)],[[(0,0),(0,.05),(.05,.05),(.05,0)]]*320,True); ball('hide',T(.26,0,1.24),(.045,.1,.07)); ball('hide',T(-.27,0,1.2),(.04,.16,.08)); [log('hide',T(0,y_,.75),T(0,y_*1.15,.42),.012,6) for y_ in(-.2,.2)]; [box('steel',T(0,y_*1.15,.38),(.13,.06,.015),M) for y_ in(-.2,.2)]
saddle((12.6,-4.5,G),.3); barrel((10.0,-3.9,G),.3,.8,'log',False); needles((10.0,-3.9,G+.8),500,(.2,.2,.08),'straw',.16); barrel((19.3,-3.95,G),.3,.85); barrel((18.7,-4.1,G),.27,.7)
# pitchfork, rope, bucket
log('chair',(9.72,-3.35,G),(9.86,-3.05,G+1.5),.018,8); [log('iron',(9.86+o_,-3.05,G+1.5),(9.87+o_,-2.98,G+1.82),.008,6) for o_ in(-.09,-.03,.03,.09)]; log('iron',(9.76,-3.05,G+1.5),(9.96,-3.05,G+1.5),.01,6)
for k in range(5): curve('straw2',[(sx0+2*sw+.02+.14*math.cos(q),sy0-.24-k*.012,G+1.35+.2*math.sin(q)-.02*k) for q in[6.2832*i/16 for i in range(17)]],.013,.013)
# fenced yard
def fence(P):
    for a_,b_ in zip(P,P[1:]):
        a_,b_=V(a_),V(b_); n_=max(1,round((b_-a_).length/2.2))
        for i in range(n_): p_,q_=a_.lerp(b_,i/n_),a_.lerp(b_,(i+1)/n_); log('logdk',p_+V((0,0,G-.1)),p_+V((0,0,G+1.25)),.085); ball('snow',p_+V((0,0,G+1.27)),(.11,.11,.05),8,5,.2); [(log('logdk',p_+V((0,0,G+h+R(-.03,.03))),q_+V((0,0,G+h+R(-.03,.03))),.055),ball('snow',p_.lerp(q_,.5)+V((0,0,G+h+.055)),((q_-p_).length*.4,.05,.025) if abs((q_-p_).x)>abs((q_-p_).y) else (.05,(q_-p_).length*.4,.025),10,4,.3)) for h in(.5,1.0)]
    log('logdk',V(P[-1])+V((0,0,G-.1)),V(P[-1])+V((0,0,G+1.25)),.085)
fence([(19.9,-3.4,0),(20.3,-9.2,0),(14.9,-9.6,0)]); fence([(12.5,-9.6,0),(9.6,-9.3,0),(9.3,-4.3,0)])
for i in range(40): y=-4-R(0,5); needles((R(10.5,19),y,G+.05),30,(.35,.3,.03),'straw',.18)
for x in(11.5,14.8,18): LT.append((V((x,-.6,G+2.7)),75))
LT.append((V((14.8,-5.2,G+2.4)),30))
# ---------- land, trees
n=150; vs=[]; 
hgt=lambda x,y:G+(.05*noise.noise(V((x*.5,y*.5,0)))+ (.9*noise.noise(V((x*.06,y*.06,3)))+.5)*min(1,max(0,(math.hypot(x,y+4)-17)/25)))*(0 if -95<y<-34 and abs(x)<48 and 0 else 1)
def lake(x,y): return (x/46)**2+((y+68)/30)**2<1
def gz(x,y):
    z=hgt(x,y); k_=max(0,min(1,(math.hypot(max(0,abs(x-15)-7),max(0,abs(y+3.5)-7)))/6)); z=G+(z-G)*k_; e=(x/46)**2+((y+68)/30)**2; z=G-.55+(z-G+.55)*min(1,max(0,(e-1)*3)) ; d=math.hypot(x*.8,y+30); return z+max(0,(d-75))*.55*(1+.5*noise.noise(V((x*.03,y*.03,7))))+max(0,(d-95))*.5*max(0,noise.noise(V((x*.05,y*.05,1)))+.3)
xs=[math.copysign(abs(t)**1.8*170,t) for t in np.linspace(-1,1,n+1)]; ys=[-8+math.copysign(abs(t)**1.8*190,t) for t in np.linspace(-1,1,n+1)]
for y in ys:
    for x in xs: vs.append((x,y,gz(x,y)-(.35 if -14.6<x<6.2 and -11<y<13.2 and (x>-6.2 or y>7) or 9.8<x<19.8 and -3.4<y<2.6 else 0)))
fs=[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(n) for j in range(n)]; put('ground',vs,fs,[[(vs[k][0],vs[k][1]) for k in f] for f in fs],True)
put('ice',[(-60,-100,G-.45),(60,-100,G-.45),(60,-36,G-.45),(-60,-36,G-.45)],[(0,1,2,3)],[[(0,0),(1,0),(1,1),(0,1)]])
def tree(p,h,r):
    def br(a,d,l,r,k):
        m=a; segs=3 if k<2 else 2
        for i in range(segs):
            d=(d+V((R(-1,1),R(-1,1),R(-.4,.7)))*.16).normalized(); e=m+d*l/segs; log('treebark',m,e,r*(1-i/segs*.35),7 if k<2 else 4,1,0,r*(1-(i+1)/segs*.35),cap=None); 
            if k<4 and (k>0 or i>0):
                for q in range(2 if k<3 else 2): s=V((R(-1,1),R(-1,1),R(0,.8))).normalized(); br(e,(d*.7+s*.75).normalized(),l*R(.5,.72),r*.5,k+1)
            m=e
    br(V(p),V((R(-.06,.06),R(-.06,.06),1)),h*.6,r,0)
for x,y,h in((-9.5,1,15),(-13,-5,17),(-11,9,18),(9,3,16),(11,-3.5,18),(14,6,19),(-17,3,20),(4,12,19),(-4,13,20),(17,-7,17),(-19,-9,16),(8,14,21),(-9,18,19),(20,3,20),(-15,-21,15),(13,-22,15),(19,-27,17),(-21,-30,16),(0,20,20)): (y>7 and x<-1) or (8<x<22 and -11<y<4.5) or tree((x,y,gz(x,y)-.2),h*.8,R(.17,.28))
def pine(p,h,w,sn=True):
    log('treebark',p,(p[0],p[1],p[2]+h*.95),.02*h,8,3,.05,.005); L=int(7+h*2.2)
    for i in range(L):
        t=i/L; z=p[2]+h*(.1+.88*t); r=w*(1-t)**.9+.04; k=max(5,int(r*14))
        for j in range(k):
            a=6.283*j/k+R(-.2,.2)+i; q=r*R(.8,1.1); M=rz(a)@ry(.35); c=V((p[0],p[1],z))+M@V((q/2,0,0)); ball('pine',c,(q/2,.06+.08*q,.035),6,4,.5,1,M); needles(c,int(25*min(q,1.6))+6,(q*.35,q*.35,.05),'pine',.1+.03*h*.3)
            if sn and random.random()<.75: ball('snow',c+V((0,0,.045)),(q*.4,.05+.06*q,.03),6,4,.5,1,M)
pine((-4.6,-7.95,0),1.7,.6); ball('pot',(-4.6,-7.95,.02),(.3,.3,.25),14,7,0,.5)
for x,y,h in((-24,-33,9),(-28,-28,11),(25,-33,10),(30,-29,12),(-33,-38,10),(34,-40,9),(-13,20,12),(15,19,13),(24,12,12),(-25,10,12)): pine((x,y,gz(x,y)-.1),h,h*.24)
for i in range(70): x,y=R(-48,48),R(-112,-97); h=R(5,11); z=gz(x,y); log('treebark',(x,y,z),(x,y,z+h),.1,4,1); [ball('pinefar',(x,y,z+h*(.2+.15*k)),(h*.2*(1-k*.16),)*2+(h*.16,),6,4,.4) for k in range(6)]
for c in((-7.9,-9.2),(-8.7,-7.6),(7.9,-9.4),(-7.4,-11)):
    for i in range(70): a=R(0,6.28); e=V((c[0]+math.cos(a)*R(.1,.8),c[1]+math.sin(a)*R(.1,.8),G+R(.5,1.25))); log('twig',(c[0],c[1],G),e,.008,4,1,0,.003,cap=None); [ball('frostleaf',e+V((R(-.14,.14),R(-.14,.14),R(-.2,.1))),(.035,.03,.02),5,3) for _ in range(5)]
for i in range(46): ball('stone',(-5.9-R(0,2.6),-12+R(-.35,.35)+(i/46)*1.6,G+R(.02,.3)),(R(.12,.3),R(.12,.22),.08),9,5,.4,.6)
# glacier across the lake
for i in range(16):
    x=-40+i*5.4+R(-1,1); h=R(8,17); y=-103+R(-3,2); vs=[];n=14;k=8
    for a_ in range(k+1):
        for j in range(n): a=6.283*j/n; r=4.4*(1-.45*a_/k)*(1+.45*noise.noise(V((math.cos(a)*1.5+i,math.sin(a)*1.5,a_*.5)))); vs.append((x+r*math.cos(a),y+r*math.sin(a),G-1+h*a_/k))
    fs=[(q*n+j,q*n+(j+1)%n,q*n+n+(j+1)%n,q*n+n+j) for q in range(k) for j in range(n)]+[tuple(range(k*n,k*n+n))]; put('glacier',vs,fs,[[(vs[w][0]+vs[w][1],vs[w][2]) for w in f] for f in fs])
# ================= materials
def mat(n,c1,c2=None,rough=.6,kind=None,sc_=(1,1),bump=.3,metal=0,emit=None,es=1,trans=0,var=.25,sheen=0,sss=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; N=T.nodes; L=T.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; c2=c2 or c1
    b.inputs['Base Color'].default_value=(*c1,1)
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Scale'].default_value=.05
    if trans:
        g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.02; t=N.new('ShaderNodeBsdfTransparent'); f=N.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.35; x=N.new('ShaderNodeMixShader'); L.new(f.outputs[0],x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(g.outputs[0],x.inputs[2]); L.new(x.outputs[0],N['Material Output'].inputs[0]); return m
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es; return m
    if kind:
        uv=N.new('ShaderNodeUVMap'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(*sc_,1); L.new(uv.outputs[0],mp.inputs[0]); at=N.new('ShaderNodeAttribute'); at.attribute_name='rnd'
        if kind=='rings': w=N.new('ShaderNodeTexWave'); w.wave_type='RINGS'; w.rings_direction='Z'; w.inputs['Scale'].default_value=5; w.inputs['Distortion'].default_value=5; w.inputs['Detail'].default_value=3; L.new(mp.outputs[0],w.inputs[0]); fac=w.outputs[1]
        elif kind=='knit': w=N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=1; w.inputs['Distortion'].default_value=1.5; w.inputs['Detail Scale'].default_value=4; L.new(mp.outputs[0],w.inputs[0]); fac=w.outputs[1]
        elif kind=='vor': w=N.new('ShaderNodeTexVoronoi'); L.new(mp.outputs[0],w.inputs[0]); fac=w.outputs[0]
        else: w=N.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=1; w.inputs['Detail'].default_value=7; w.inputs['Roughness'].default_value=.62; w.inputs['Distortion'].default_value=.6; L.new(mp.outputs[0],w.inputs[0]); fac=w.outputs[0]
        r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1); r.color_ramp.elements[0].position=.32 if kind!='knit' else 0; r.color_ramp.elements[1].position=.68 if kind!='knit' else .7; L.new(fac,r.inputs[0])
        h=N.new('ShaderNodeHueSaturation'); mr=N.new('ShaderNodeMapRange'); mr.inputs[3].default_value=1-var; mr.inputs[4].default_value=1+var; L.new(at.outputs['Fac'],mr.inputs[0]); L.new(mr.outputs[0],h.inputs['Value']); L.new(r.outputs[0],h.inputs['Color']); L.new(h.outputs[0],b.inputs['Base Color'])
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02; L.new(fac,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
g=(2.2,26)
mat('log',(.10,.045,.02),(.31,.155,.07),.5,'n',(1.3,16),.5); mat('logdk',(.035,.014,.007),(.14,.06,.027),.6,'n',(1.3,14),.6,var=.35); mat('logend',(.16,.07,.03),(.42,.22,.1),.6,'rings',(1.6,1.6),.3)
mat('plank',(.13,.06,.027),(.33,.175,.085),.55,'n',(.9,13),.35,var=.3); mat('floor',(.075,.033,.016),(.21,.10,.045),.3,'n',(.9,14),.2,var=.35); mat('beam',(.11,.04,.015),(.33,.14,.05),.4,'n',(1.2,16),.4); mat('beamdk',(.03,.014,.008),(.11,.05,.024),.5,'n',(1.2,16),.5)
mat('cab',(.10,.034,.012),(.25,.095,.032),.35,'n',(1.2,13),.2,var=.1); mat('cabf',(.13,.045,.016),(.30,.12,.04),.35,'n',(1.2,13),.2,var=.15); mat('pantry',(.06,.022,.01),(.15,.06,.025),.4,'n',(1.2,13),.2)
mat('deck',(.13,.06,.033),(.30,.16,.09),.55,'n',(.9,13),.3,var=.25); mat('deckside',(.16,.055,.022),(.34,.14,.06),.5,'n',(.9,13),.3); mat('chair',(.17,.06,.024),(.37,.155,.065),.5,'n',(1.5,15),.3); mat('chairdk',(.035,.015,.008),(.10,.045,.02),.4,'n',(1.5,15),.3)
mat('stone',(.10,.085,.07),(.36,.31,.25),.85,'n',(3.5,3.5),1,var=.5); mat('stonebk',(.045,.04,.035),(.09,.08,.07),.95,'n',(4,4),1); mat('stonecap',(.16,.15,.14),(.3,.28,.26),.9,'n',(3,3),.6); mat('tile',(.14,.125,.11),(.30,.27,.235),.45,'n',(2.5,2.5),.35,var=.3); mat('counter',(.05,.045,.042),(.16,.145,.13),.25,'n',(5,5),.1)
mat('metal',(.075,.075,.08),(.15,.15,.16),.42,'n',(.6,3),.1,.6); mat('snow',(.82,.86,.92),(.92,.94,.98),.6,'n',(4,4),.5,var=.03,sss=.3); mat('ground',(.80,.84,.91),(.92,.94,.98),.65,'n',(1.2,1.2),.9,var=0); mat('ice',(.18,.28,.36),(.5,.62,.7),.12,'n',(9,9),.1)
mat('glass',(1,1,1),trans=1); mat('door',(.012,.014,.016),(.03,.032,.035),.4,'n',(2,10),.1); mat('iron',(.018,.017,.016),rough=.4,metal=.8); mat('soot',(.012,.011,.01),rough=.9); mat('copper',(.34,.15,.075),(.5,.25,.13),.3,'n',(3,3),.15,1); mat('jar',(.3,.2,.12),(.55,.42,.28),.3,'n',(5,5),.1,var=.5); mat('pot',(.10,.085,.07),(.25,.21,.17),.6,'n',(6,6),.3)
mat('fire',(1,.3,.05),emit=(1,.12,.008),es=2.6); mat('flame',(1,.6,.2),emit=(1,.55,.18),es=35); mat('bulb',(1,.7,.3),emit=(1,.55,.2),es=22); mat('glow',(1,.6,.25),emit=(1,.5,.17),es=7); mat('glow2',(1,.4,.1),emit=(1,.3,.06),es=2); mat('wax',(.85,.72,.52),rough=.5,sss=.6)
mat('sofa',(.29,.24,.18),(.42,.36,.28),.9,'n',(30,30),.35,sheen=.5,var=.06); mat('knit',(.42,.34,.25),(.80,.70,.56),.95,'knit',(13,13),1,sheen=.4,var=.1); mat('cream',(.58,.50,.40),(.78,.70,.58),.95,'n',(26,26),.5,sheen=.5,var=.12); mat('dark',(.04,.035,.035),(.12,.10,.09),.95,'n',(20,20),.6,sheen=.4); mat('brown',(.13,.055,.025),(.24,.11,.055),.9,'n',(22,22),.4,sheen=.5); mat('pattern',(.045,.035,.03),(.55,.46,.36),.95,'vor',(13,13),.3); mat('linen',(.62,.56,.48),(.78,.73,.65),.9,'n',(12,12),.25,sheen=.3,var=.05); mat('blanket',(.24,.17,.12),(.47,.36,.27),.95,'n',(9,9),.9,sheen=.7); mat('fur',(.80,.70,.57),rough=.85,sheen=.3)
mat('rugdk',(.07,.045,.03),(.18,.12,.085),.95,'knit',(8,8),.8); mat('rugedge',(.18,.07,.045),rough=.95)
mat('bark',(.05,.022,.01),(.24,.105,.042),.6,'n',(3,5),1.2); mat('stumptop',(.25,.11,.042),(.40,.19,.075),.25,'rings',(1.1,1.1),.08,var=.05); mat('treebark',(.05,.042,.037),(.19,.165,.15),.9,'n',(2,9),.8); mat('twig',(.09,.05,.035),rough=.9); mat('pine',(.012,.035,.014),(.03,.075,.028),.7,'n',(4,4),.2,var=.4); mat('pinefar',(.04,.06,.06),rough=.9); mat('leaf',(.045,.10,.035),rough=.5); mat('berry',(.36,.008,.012),rough=.35); mat('frostleaf',(.55,.34,.28),rough=.8)
mat('glacier',(.16,.40,.62),(.68,.85,.95),.12,'n',(.18,.3),1,var=.1)
# rug with a woven border and medallion pattern
m=mat('rug',(.5,.4,.28)); T=m.node_tree; N=T.nodes; L=T.links; u=N.new('ShaderNodeUVMap'); v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=5.5; v.distance='MANHATTAN'; w=N.new('ShaderNodeTexMagic'); w.turbulence_depth=4; w.inputs['Scale'].default_value=3.1; w.inputs['Distortion'].default_value=1.6; L.new(u.outputs[0],w.inputs[0]); L.new(u.outputs[0],v.inputs[0])
r=N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements; e[0].color=(.16,.035,.022,1); e[1].position=.30; e[1].color=(.40,.33,.25,1); [setattr(e.new(p),'color',c) for p,c in((.62,(.13,.085,.055,1)),(.72,(.55,.45,.31,1)))]; L.new(w.outputs[1],r.inputs[0])
sp=N.new('ShaderNodeSeparateXYZ'); L.new(u.outputs[0],sp.inputs[0])
def math_(op,a,b): 
    q=N.new('ShaderNodeMath'); q.operation=op
    for i,x in enumerate((a,b)):
        if isinstance(x,(int,float)): q.inputs[i].default_value=x
        else: L.new(x,q.inputs[i])
    return q.outputs[0]
ex=math_('MINIMUM',sp.outputs[0],math_('SUBTRACT',5.0,sp.outputs[0])); ey=math_('MINIMUM',sp.outputs[1],math_('SUBTRACT',4.4,sp.outputs[1])); ed=math_('MINIMUM',ex,ey); bd=math_('MULTIPLY',math_('LESS_THAN',ed,.62),math_('GREATER_THAN',ed,.12)); rim=math_('LESS_THAN',math_('ABSOLUTE',math_('SUBTRACT',math_('ABSOLUTE',math_('SUBTRACT',ed,.37),0),.25),0),.025)
def mix(f,a,c): 
    q=N.new('ShaderNodeMix'); q.data_type='RGBA'; L.new(f,q.inputs[0]); L.new(a,q.inputs[6]); q.inputs[7].default_value=(*c,1); return q
r2=N.new('ShaderNodeMix'); r2.data_type='RGBA'; r2.blend_type='MULTIPLY'; L.new(math_('MULTIPLY',bd,.75),r2.inputs[0]); L.new(r.outputs[0],r2.inputs[6]); r2.inputs[7].default_value=(.42,.17,.12,1); q=mix(rim,r2.outputs[2],(.07,.03,.022)); L.new(q.outputs[2],N['Principled BSDF'].inputs['Base Color']); N['Principled BSDF'].inputs['Roughness'].default_value=.95
mat('hide',(.10,.05,.025),(.22,.12,.06),.9,'n',(9,9),.5,sheen=.4); mat('antler',(.35,.26,.17),(.62,.52,.38),.5,'n',(8,8),.3); mat('steel',(.32,.33,.35),(.5,.51,.53),.28,'n',(5,5),.1,1); mat('gold',(.30,.18,.05),(.52,.34,.11),.55,'n',(14,14),.3)
mat('bookr',(.13,.018,.012),(.24,.04,.025),.8,'n',(12,12),.3); mat('bookg',(.02,.055,.03),(.05,.11,.06),.8,'n',(12,12),.3); mat('bookb',(.018,.04,.085),(.045,.085,.16),.8,'n',(12,12),.3)
mat('furbr',(.26,.15,.08),rough=.8,sheen=.4); mat('furgr',(.36,.33,.30),rough=.8,sheen=.4); mat('bread',(.38,.18,.06),(.58,.33,.13),.7,'n',(9,9),.3); mat('cheese',(.72,.46,.12),rough=.45,sss=.3); mat('poolbed',(.05,.17,.19),(.12,.30,.32),.8,'n',(3,3),.4)
m=mat('pool',(.45,.8,.82),rough=.03); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.5
mat('straw',(.46,.31,.11),rough=.8); mat('straw2',(.35,.24,.12),rough=.9); mat('strawb',(.26,.16,.05),(.48,.33,.13),.9,'n',(3,30),.8); mat('dirt',(.05,.035,.025),(.14,.10,.07),.95,'n',(3,3),.8)
tri=0
for (mn,sm),(vs,fs,uv,rn) in B.items():
    me=bpy.data.meshes.new(mn); me.from_pydata(vs,[],fs); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(uv,dtype='f').ravel()); me.attributes.new('rnd','FLOAT','CORNER').data.foreach_set('value',np.array(rn,dtype='f')); me.materials.append(bpy.data.materials[mn]); me.polygons.foreach_set('use_smooth',[sm]*len(fs)); me.update(); ob=bpy.data.objects.new(mn,me); sc.collection.objects.link(ob); tri+=sum(len(f)-2 for f in fs)
print('triangles',tri)
def light(p,e,c=(1,.52,.22),s=.06,t='POINT',size=None,rot=None):
    l=bpy.data.lights.new('l',t); l.energy=e; l.color=c
    if t=='POINT': l.shadow_soft_size=s
    else: l.shape='RECTANGLE'; l.size,l.size_y=size
    o=bpy.data.objects.new('l',l); o.location=p; sc.collection.objects.link(o)
    if rot: o.rotation_euler=rot
for p,e in LT: light(p,e*1.9,(1,.62,.34))
light((-W+.75,fy,1.05),330,(1,.5,.17),.25); light((-6,10.3,3.2),60,(1,.72,.46),.5); light((-12.2,9.3,2.9),55,(1,.72,.46),.5); light((0,-3.5,6.2),230,(1,.72,.46),.8); light((1.5,-5.5,4.2),120,(1,.72,.46),.6); light((0,3.4,7.0),170,(1,.72,.46),.6); light((-1,4.9,2.2),60,(1,.72,.46),.4); light((2.2,3,2.3),60,(1,.72,.46),.4)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links; tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); rp=N.new('ShaderNodeValToRGB'); L.new(tc.outputs['Generated'],sp.inputs[0]); L.new(sp.outputs[2],rp.inputs[0]); rp.color_ramp.elements[0].color=(.62,.68,.76,1); rp.color_ramp.elements[1].color=(.36,.45,.60,1); rp.color_ramp.elements[1].position=.7; L.new(rp.outputs[0],N['Background'].inputs[0]); BG=N['Background'].inputs[1]
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co
def shot(name,p,t,lens,wh,bg,ex,smp):
    co.location=p; co.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.sensor_fit='AUTO'; BG.default_value=bg; sc.view_settings.exposure=ex; sc.render.resolution_x,sc.render.resolution_y=wh; sc.cycles.samples=smp; sc.render.filepath=name; bpy.ops.render.render(write_still=True)
sc.render.engine='CYCLES'; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=8; sc.cycles.sample_clamp_indirect=4; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.image_settings.file_format='PNG'
if __name__=='__main__':
    q=sys.argv[1] if len(sys.argv)>1 else 'draft'; k,sm=(.45,24) if q=='draft' else (.62,30); only=sys.argv[2] if len(sys.argv)>2 else 'olb'; z=lambda a,b:(int(a*k),int(b*k)); d='/tmp/claude-0/s/503229826603/scratchpad/cabin/'+q+'_'
    I=(1,.62,.34)
    if 's' in only: shot(d+'stable.png',(13.7,-10.3,1.5),(14.9,-1,1.55),19,z(1500,1200),.95,.6,sm)
    if 'w' in only: shot(d+'wide.png',(1.5,-29,3.6),(4.6,-3,2.9),25,z(1700,1100),.95,.55,sm)
    if 'o' in only: shot(d+'outside.png',(-7.4,-22.2,1.6),(-1.0,-6,3.7),25,z(1400,1300),.95,.55,sm)
    if 'l' in only: shot(d+'living.png',(-2.3,-6.6,1.65),(.75,2.2,2.5),19,z(1200,1500),.6,.25,sm)
    if 'f' in only: shot(d+'fire.png',(3.2,-.2,1.75),(-3.6,-3.6,1.9),19,z(1500,1200),.6,.3,sm)
    if 'k' in only: shot(d+'kitchen.png',(.9,1.6,1.65),(-.35,6.6,1.35),18,z(1500,1200),.6,.45,sm)
    if 'b' in only: shot(d+'bedroom.png',(3.0,4.9,LZ+1.75),(-1.0,.4,LZ+.35),16,z(1400,1200),.7,.35,sm)
    if 'r' in only: shot(d+'follower.png',(-2.9,8.3,1.75),(-7.6,11.1,1.2),17,z(1500,1200),.9,.62,sm)
    if 'h' in only: shot(d+'bath.png',(-10.3,7.9,1.8),(-12.9,11.6,.75),17,z(1500,1200),1.0,.5,sm)
