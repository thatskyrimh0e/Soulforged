# The custom furniture, as game meshes. Each piece sits at its own origin on the floor, in cabin metres.
import re,sys,pickle
_src=open('build.py').read(); _shade=_src[_src.index('# ------------------------------------------------ shading'):_src.index("if __name__=='__main__'")]; exec(_src[:_src.index('# ------------------------------------------------ take just')]); exec(_shade[_shade.index('def ao('):])
SCALE.update({'linen':(.45,.45),'woolblue':(.4,.4),'woolrust':(.4,.4),'knit':(.55,.55),'bark':(.9,.9),'furcream':(.8,.8),'furbrown':(.7,.7),'furgrey':(.7,.7)}); I=Matrix.Identity(3)
def cush(m,c,s,rot=I,e=.45,ez=.6,n=32,k=14,wr=.012,puff=0,pipe=None):   # soft cushion; e,ez: lower is boxier
    c=V(c); sg=lambda v,p_:math.copysign(abs(v)**p_,v); vs=[];L=[]; o=R(0,50)
    for i in range(k+1):
        t=-math.pi/2+math.pi*i/k
        for j in range(n):
            a=6.2831853*j/n; cz=abs(math.cos(t))**ez; p=V((s[0]*cz*sg(math.cos(a),e),s[1]*cz*sg(math.sin(a),e),s[2]*sg(math.sin(t),ez))); edge=max(abs(p.x)/s[0],abs(p.y)/s[1]); p.z*=1+puff*(1-edge**2); d=p.normalized(); p+=d*wr*(noise.noise(p*5+V((o,0,0)))+.5*noise.noise(p*12+V((0,o,0)))); L.append(p); vs.append(tuple(rot@p+c))
    fs=[];uv=[]
    for i in range(k):
        for j in range(n):
            f=(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j); q=[L[x] for x in f]; nn=(q[2]-q[0]).cross(q[3]-q[1]); K=max(range(3),key=lambda x:abs(nn[x])); ax=[x for x in(0,1,2) if x!=K]; fs.append(f); uv.append([(p[ax[0]]+o,p[ax[1]]) for p in q])
    put(m,vs,fs,uv,True)
    if pipe: P=[c+rot@V((s[0]*1.005*sg(math.cos(a),e),s[1]*1.005*sg(math.sin(a),e),0)) for a in[6.2831853*i/36 for i in range(37)]]; tube(pipe,P,.011)
def tube(m,P,r,n=6):
    vs=[];fs=[];uv=[];l=0;P=[V(p) for p in P]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); s_=d.cross(V((0,0,1))); s_=s_.normalized() if s_.length>.01 else V((1,0,0)); u=s_.cross(d)
        for j in range(n): a=6.2831853*j/n; vs.append(tuple(p+(s_*math.cos(a)+u*math.sin(a))*r))
    for i in range(len(P)-1):
        l2=l+(P[i+1]-P[i]).length
        for j in range(n): k=(j+1)%n; fs.append((i*n+n+j,i*n+n+k,i*n+k,i*n+j)); uv.append([(l2,j*.012),(l2,j*.012+.012),(l,j*.012+.012),(l,j*.012)])
        l=l2
    put(m,vs,fs,uv,True)
def sheet(m,f,nu,nv,thick=.012):   # cloth from a surface f(u,v), both sides
    P=[f(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; W=lambda i,j:j*(nu+1)+i; q=[(W(i,j),W(i+1,j),W(i+1,j+1),W(i,j+1)) for j in range(nv) for i in range(nu)]
    LU=[[0]*(nu+1) for _ in range(nv+1)]; LV=[[0]*(nu+1) for _ in range(nv+1)]
    for j in range(nv+1):
        for i in range(nu+1):
            if i: LU[j][i]=LU[j][i-1]+(V(P[W(i,j)])-V(P[W(i-1,j)])).length
            if j: LV[j][i]=LV[j-1][i]+(V(P[W(i,j)])-V(P[W(i,j-1)])).length
    U_=lambda k:(LU[k//(nu+1)][k%(nu+1)],LV[k//(nu+1)][k%(nu+1)]); put(m,P,q,[[U_(k) for k in f_] for f_ in q],True)
    N_=[V((0,0,0)) for _ in P]
    for f_ in q:
        n=(V(P[f_[2]])-V(P[f_[0]])).cross(V(P[f_[3]])-V(P[f_[1]]))
        for k in f_: N_[k]+=n
    P2=[tuple(V(p)-n.normalized()*thick) for p,n in zip(P,N_)]; q2=[f_[::-1] for f_ in q]; put(m,P2,q2,[[U_(k) for k in f_] for f_ in q2],True)
    E=[W(i,0) for i in range(nu+1)]+[W(nu,j) for j in range(1,nv+1)]+[W(i,nv) for i in range(nu-1,-1,-1)]+[W(0,j) for j in range(nv-1,-1,-1)]; vs=[P[k] for k in E]+[P2[k] for k in E]; n=len(E); fs=[(i,n+i,n+i+1,i+1) for i in range(n-1)]; put(m,vs,fs,[[(f_[0]*.03,0),(f_[0]*.03,.012),(f_[0]*.03+.03,.012),(f_[0]*.03+.03,0)] for f_ in fs],True)
NORM={}
def fur(m,f,A,B_,l,e=1.0,rough=.05,seg=44,rings=7,seed=0,dens=880):   # felt base plus curved locks of hair; f(a,b) gives a point and which way is up
    g=random.Random(seed+3); edge=lambda ca,sb:1+rough*(noise.noise(V((ca*2.2,sb*2.2,seed)))*1.6+noise.noise(V((ca*7,sb*7,seed+4)))*.7); sp=lambda c:math.copysign(abs(c)**e,c)
    def at(r,t): ca,sb=math.cos(t),math.sin(t); o=edge(ca,sb); return A*r*o*sp(ca),B_*r*o*sp(sb)
    vs=[];uv=[]
    for i in range(rings+1):
        for j in range(seg): a,b=at(max(i/rings,.001),6.2831853*j/seg); p,n=f(a,b); vs.append(tuple(V(p)+V(n)*(.03 if i<rings else .004))); uv.append((a/.8,b/.8))
    fs=[(i*seg+j,i*seg+(j+1)%seg,i*seg+seg+(j+1)%seg,i*seg+seg+j) for i in range(rings) for j in range(seg)]; q=fs[seg*3]; n=(V(vs[q[2]])-V(vs[q[0]])).cross(V(vs[q[3]])-V(vs[q[1]]))
    if n.dot(V(f(uv[q[0]][0]*.8,uv[q[0]][1]*.8)[1]))<0: fs=[x[::-1] for x in fs]
    PIECES.setdefault((GRP[0],m),[]).append((np.array(vs,float),fs,[[uv[k] for k in x] for x in fs],True,1.0))
    N_=int(dens*math.pi*A*B_/(l/.15)**1.5); vs=[];fs=[];uv=[];nr=[];sh=[]
    for i in range(N_):
        r=1.0*math.sqrt((i+.5)/N_); t=i*2.3999632+g.uniform(-.25,.25); r=min(1,max(0,r+g.uniform(-.02,.02))); a,b=at(r,t); p,n=f(a,b); p,n=V(p),V(n).normalized(); p2=V(f(a*1.02+1e-3*sp(math.cos(t)),b*1.02+1e-3*sp(math.sin(t)))[0]); out=p2-p; out=out-n*out.dot(n); out=out.normalized() if out.length>1e-7 else V((1,0,0)); tn=n.cross(out)
        w=V((noise.noise(V((a*1.7,b*1.7,seed+1))),noise.noise(V((a*1.7,b*1.7,seed+5))),0))*2.4; k=max(0,(r-.7)/.3); hd=V((w.x,w.y,0))+V((g.gauss(0,.45),g.gauss(0,.45),0))+out*(.25+1.3*k); hd=hd-n*hd.dot(n); hd=hd.normalized() if hd.length>1e-6 else out; side=n.cross(hd); le=l*g.uniform(.75,1.25); wd=l*g.uniform(.40,.62)*.5; lean=g.uniform(.35,1.05)+.35*k; c=p+n*.004; o=len(vs); ui=g.randrange(4)/4; fl=g.random()<.5; roll=g.uniform(-.5,.5); side=(side*math.cos(roll)+n*math.sin(roll)).normalized(); ln=g.uniform(.86,1.12)
        for q in range(3):
            u_=q/2; 
            for s_ in(-1,1):
                vs.append(tuple(c+side*s_*wd*(.75+.35*u_))); uv.append((ui+(.02 if (s_<0)!=fl else .23),1-u_*.995-.002)); nr.append(tuple((n*1.0+hd*.45*u_+side*s_*.2+V((g.uniform(-.06,.06),)*3)).normalized())); sh.append(ln*(.60+.46*u_**.8))
            ang=lean+u_*.85; c=c+(n*math.cos(ang)+hd*math.sin(ang))*le/2
        fs+=[(o+2*q+1,o+2*q,o+2*q+2,o+2*q+3) for q in range(2)]
    PIECES.setdefault((GRP[0],m+'_t#1'),[]).append((np.array(vs,float),fs,[[uv[k] for k in x] for x in fs],True,1)); NORM.setdefault((GRP[0],m+'_t#1'),[]).append((nr,sh))
flat=lambda z=0:(lambda a,b:((a,b,z),(0,0,1)))
def drape(c,M,half,rad,top):   # lies over something and hangs down both sides along local y
    def f(a,b):
        s=1 if b>=0 else -1; q=abs(b); z=top+.012*noise.noise(V((a*5,b*5,2)))
        if q<half: p,n=(a,b,z),(0,0,1)
        elif q<half+rad*1.5708: t=(q-half)/rad; p,n=(a,s*(half+rad*math.sin(t)),z-rad*(1-math.cos(t))),(0,s*math.sin(t),math.cos(t))
        else: p,n=(a,s*(half+rad+.01*math.sin(a*14)),z-rad-(q-half-rad*1.5708)),(0,s,0)
        return M@V(p)+V(c),M@V(n)
    return f
random.seed(5)
# ---- stump table
grp('stumptable'); n=72; lv=9; vs=[]; rr=[]
for i in range(lv+1):
    t=i/lv; z=.44*t
    for j in range(n):
        a=6.2831853*j/n; lob=.055*math.sin(a*3+.6)+.05*math.sin(a*7+2)+.03*math.sin(a*12)+.05*noise.noise(V((math.cos(a)*2.5,math.sin(a)*2.5,8))); fl=.80+.20*abs(2*t-1)**1.3+(.06*(1-t)**4)*(1+math.sin(a*7+2)); r=(.74+lob)*fl*(1+.09*noise.noise(V((math.cos(a)*3,math.sin(a)*3,t*2)))); vs.append((r*1.1*math.cos(a),r*math.sin(a),z)); rr.append(r)
ul=[0]
for j in range(n): ul.append(ul[-1]+(V(vs[lv*n+(j+1)%n])-V(vs[lv*n+j])).length)
k_=round(ul[-1]/.9)*.9/ul[-1]; fs=[(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for i in range(lv) for j in range(n)]; put('bark',vs,fs,[[(f[0]//n*.05,ul[f[0]%n]*k_),(f[0]//n*.05,ul[f[0]%n+1]*k_),(f[3]//n*.05,ul[f[0]%n+1]*k_),(f[3]//n*.05,ul[f[0]%n]*k_)] for f in fs],True)
T0=vs[-n:]; vs=[(0,0,.462)];uv=[(.5,.5)]; 
for q,z in((.35,.462),(.7,.461),(.965,.459),(1.0,.44)):
    for p in T0: vs.append((p[0]*q,p[1]*q,z)); uv.append((.5+p[0]*q*.53,.5+p[1]*q*.53))
fs=[(0,1+j,1+(j+1)%n) for j in range(n)]+[(1+i*n+j,1+i*n+n+j,1+i*n+n+(j+1)%n,1+i*n+(j+1)%n) for i in range(3) for j in range(n)]; put('stumptop',vs,fs,[[uv[k] for k in f] for f in fs],True,True)
# ---- rugs
grp('rug_round'); fur('furcream',flat(),1.72,1.08,.15,seg=56,rings=10)
grp('rug_hearth'); fur('furbrown',flat(),1.05,.72,.10,.85,.16,seed=7)
# ---- couch: log frame, plump cushions
grp('couch')
for x in(-1.52,1.52):
    for y in(-.44,.44): log('log',(x,y,0),(x,y,(.66 if y<0 else .98)),.075); ball('logend',(x,y,(.66 if y<0 else .98)),(.072,.072,.03),12,6)
    log('log',(x,-.56,.60),(x,.5,.60),.07); log('log',(x,-.44,.16),(x,.44,.16),.06)
for y in(-.44,.44): log('log',(-1.6,y,.16),(1.6,y,.16),.07)
log('log',(-1.62,.47,.90),(1.62,.47,.90),.065); box('plank',(0,0,.2),(2.95,.82,.05)); box('linen',(0,.43,.5),(2.9,.05,.66))
for s in(-1,0,1): cush('linen',(s*.965,-.04,.318),(.48,.45,.105),I,.30,.62,wr=.010,puff=.22,pipe='linen'); cush('linen',(s*.965,.285,.66),(.47,.125,.27),rx(-.2),.42,.55,wr=.014)
for x in(-1.40,1.40): cush('linen',(x,-.02,.52),(.085,.43,.13),I,.5,.6,wr=.008)
for x,y,m,a,sz in((-1.13,.02,'knit',.22,.25),(-.70,.05,'woolblue',-.12,.22),(.62,.06,'woolrust',.15,.21),(1.12,.02,'knit',-.25,.24)): cush(m,(x,y,.42+sz*.97),(sz,.095,sz),rz(a)@rx(-.30),.95,.50,wr=.012,n=28,k=14)
def throw(u,v):   # knitted throw over the right arm
    y=-.43+u*.60; d=v*1.28-.50; f=.016*math.sin(u*25+v*2)+.008*math.sin(u*47); 
    if d<0: x,z=1.40+d*1.0-.0,.445+.004+max(0,.25*(1-min(1,-d/.16)))*.9
    else:
        t=min(1,d/.22); x=1.40+.235*math.sin(t*1.5708); z=.70-.10*(1-math.cos(t*1.5708))-max(0,d-.22); x+=f if d>.15 else f*d/.15
    return(x,y,z+f*.3)
sheet('knit',throw,22,40)
# ---- bunk bed
grp('bunkbed')
for sx in(-1,1):
    for sy in(-1,1): log('log',(sx*1.08,sy*.54,0),(sx*1.08,sy*.54,2.12),.075); ball('log',(sx*1.08,sy*.54,2.13),(.095,.095,.06),12,7)
for kk,z_ in enumerate((.26,1.36)):
    for sy in(-1,1): log('log',(-1.12,sy*.54,z_),(1.12,sy*.54,z_),.062)
    for sx in(-1,1): [log('log',(sx*1.08,-.54,z_+h),(sx*1.08,.54,z_+h),.05) for h in((0,.2,.4) if sx<0 or 1 else (0,))]
    for i in range(9): box('plank',(-.92+i*.23,0,z_+.03),(.19,1.02,.03))
    if kk: log('log',(-1.08,-.54,z_+.36),(.38,-.54,z_+.36),.045); log('log',(-1.08,.54,z_+.36),(1.08,.54,z_+.36),.045); [log('log',(x,-.54,z_),(x,-.54,z_+.36),.035) for x in(-.4,.38)]
    cush('linen',(0,0,z_+.115),(1.02,.47,.085),I,.22,.5,wr=.006,pipe='linen'); cush('woolrust' if kk else 'woolblue',(.24,0,z_+.135),(.80,.488,.092),I,.25,.45,n=40,k=14,wr=.022)
    cush('linen',(-.60,0,z_+.222),(.10,.485,.022),I,.3,.7,wr=.01); cush('linen',(-.80,0,z_+.255),(.17,.33,.075),ry(.12),.5,.8,wr=.014)
    fur('furgrey' if kk else 'furbrown',drape((.42,0,0),I,.47,.13,z_+.245),.40,.80 if not kk else .74,.075,.80,.10,seed=kk*5+2)
for i in range(5): log('log',(.55,-.70,.30+i*.29),(.97,-.70,.30+i*.29),.032)
for x in(.55,.97): log('log',(x,-.74,0),(x,-.64,1.82),.04)
# ---- the big loft bed (head towards +y)
grp('loftbed')
for x in(-1.12,1.12):
    log('log',(x,1.2,0),(x,1.2,1.38),.11); ball('log',(x,1.2,1.39),(.135,.135,.09),14,8); log('log',(x,-1.22,0),(x,-1.22,.74),.11); ball('log',(x,-1.22,.75),(.135,.135,.08),14,8); log('log',(x*.955,-1.2,.25),(x*.955,1.2,.25),.085)
for z in(.25,.56): log('log',(-1.2,-1.22,z),(1.2,-1.22,z),.075)
for i in range(6): log('log',(-1.14,1.2+.012*(i%2),.25+i*.175),(1.14,1.2+.012*(i%2),.25+i*.175),.088)
log('log',(-1.28,1.2,1.24),(1.28,1.2,1.24),.10)
for i in range(11): box('plank',(0,-1.05+i*.21,.28),(2.0,.17,.03))
cush('linen',(0,0,.385),(1.0,1.12,.105),I,.18,.5,n=44,wr=.006,pipe='linen')
def duvet(u,v):   # quilted blanket, hangs over both sides
    q=(u-.5)*2*1.36; y=-1.10+v*1.62; s=1 if q>=0 else -1; a=abs(q); puff=.030*(abs(math.sin(q*6.2))*abs(math.sin((y+1.1)*6.2)))**.5+.012*noise.noise(V((q*4,y*4,3))); ez=min(1,(y+1.12)/.10,(.54-y)/.06); ez=max(0,ez)**.5
    if a<1.0: x,z,nx,nz=q,.50,0,1
    elif a<1.0+.1*1.5708: t=(a-1.0)/.1; x,z,nx,nz=s*(1+.1*math.sin(t)),.50-.1*(1-math.cos(t)),s*math.sin(t),math.cos(t)
    else: x,z,nx,nz=s*(1.10+.012*math.sin(y*15)),.40-(a-1.157),s,0
    return(x+nx*puff,y,z+nz*(puff+.035*(ez-1)*3))
sheet('linen',duvet,72,48,.02)
cush('woolblue',(0,.44,.535),(1.03,.15,.030),I,.25,.6,n=40,wr=.012)   # folded-back edge
for x in(-.50,.50): cush('linen',(x,.93,.66),(.44,.13,.25),rx(-.45),.6,.5,wr=.016); cush('knit',(x*1.02,.74,.64),(.31,.10,.22),rz(-x*.25)@rx(-.5),.9,.5,wr=.012)
def furpillow(c,R_,s,m,seed):
    M=R_; f=lambda a,b:(M@V((a,-s*.34*math.sqrt(max(0,1-min(1,(a/s)**2*.98))*max(0,1-min(1,(b/s)**2*.98))),b))+V(c),M@V((a/s*.75,-1,b/s*.75)).normalized()); cush('linen',c,(s*.97,s*.36,s*.97),R_,.9,.5); fur(m,f,s*.99,s*.99,.05,.62,.02,seed=seed)
furpillow((-.03,.60,.64),rx(-.50),.20,'furcream',31)
T90=rz(math.pi/2); fur('furcream',drape((0,-.66,0),T90,1.0,.13,.545),.42,1.42,.11,.72,.06,seg=60,rings=12,seed=11)
fur('furbrown',drape((.18,-.22,0),rz(math.pi/2+.22),2,.1,.65),.36,.70,.085,.78,.11,seed=17)
# ---- front door, hinged at its own origin, opening along +x
grp('frontdoor')
for i in range(6): box('logdk',(.10+i*.193,0,1.155),(.187,.075,2.30),None,1)
for z in(.28,1.15,2.03):
    for s_ in(-1,1): box('deck',(.585,s_*.052,z),(1.12,.03,.17)) if s_>0 else [box('iron',(.49,-.045,z),(.98,.016,.075)),box('iron',(1.01,-.045,z),(.11,.016,.11),ry(.785))]+[ball('iron',(.10+k*.193,-.055,z),(.017,.012,.017),8,5) for k in range(6)]
    log('iron',(0,-.02,z-.09),(0,-.02,z+.09),.028,8)
ln=math.hypot(1.0,.72); [box('deck',(.585,.052,(a+b)/2),(ln,.03,.13),ry(-math.atan2(.72,1.0))) for a,b in((.36,1.07),(1.23,1.95))]
for s_ in(-1,1): box('iron',(1.06,s_*.052,1.10),(.10,.014,.24)); tube('iron',[(1.06+.07*math.sin(t),s_*(.072+.01*math.cos(t)),1.08-.07+.07*math.cos(t)) for t in[6.2831853*i/18 for i in range(19)]],.011); ball('iron',(1.06,s_*.064,1.085),(.022,.022,.022),8,6)
# ---- wrought iron gate with horse heads, stone pillars and a dry stone wall
from mathutils.geometry import tessellate_polygon
HP=[(-.44,0),(-.10,.05),(.22,0),(.19,.16),(.13,.32),(.12,.45),(.20,.49),(.30,.45),(.41,.36),(.48,.29),(.555,.285),(.61,.33),(.625,.40),(.59,.475),(.51,.575),(.42,.70),(.345,.81),(.30,.875),(.285,.95),(.25,1.05),(.19,.965),(.14,.91),(.02,.885),(-.12,.79),(-.25,.63),(-.345,.43),(-.41,.2)]
def smooth(P,n=3):
    o=[]; N_=len(P)
    for i in range(N_):
        a,b,c,d=[V((*P[(i+k)%N_],0)) for k in(-1,0,1,2)]
        for j in range(n): t=j/n; q=.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3); o.append((q.x,q.y))
    return o
def horse(c,s,fx,th=.03):   # iron silhouette with raised cheek, eye, bridle and curled mane; fx=1 looks towards +x
    K_=min(1,s/.6); O=[(x-.08,y-.5) for x,y in smooth(HP)]; T=lambda x,y,d=0:(c[0]+fx*(x-.08)*s,c[1]+d,c[2]+(y-.5)*s); tr=tessellate_polygon([[V((x,y,0)) for x,y in O]]); n=len(O)
    for sd in(-1,1):
        vs=[(c[0]+fx*x*s,c[1]+sd*th/2,c[2]+y*s) for x,y in O]; fs=[]
        for t in tr:
            a,b,d=[V(vs[k]) for k in t]; fs.append(t if (b-a).cross(d-a).y*sd>0 else tuple(t)[::-1])
        put('silver',vs,fs,[[(O[k][0],O[k][1]) for k in f] for f in fs])
        ball('silver',T(.16,.64,sd*th*.5),(.13*s,.022*K_,.155*s),14,9); ball('silver',T(.40,.50,sd*th*.5),(.12*s,.016*K_,.085*s),12,8,0,1,ry(fx*.9)); ball('silver',T(-.08,.45,sd*th*.5),(.20*s,.02*K_,.30*s),14,9,0,1,ry(-fx*.35))
        ball('soot',T(.265,.755,sd*(th*.5+.014*K_)),(.022*s,.014*K_,.018*s),8,6); ball('soot',T(.565,.415,sd*(th*.5+.002*K_)),(.022*s,.008*K_,.016*s),8,6)
        e=sd*(th*.5+.020*K_); [tube('leather',[T(*p,e*k) for p,k in L_],.011*K_) for L_ in([((.455,.655),.8),((.40,.52),1.25),((.345,.415),.8)],[((.30,.86),.8),((.17,.70),1.5),((.13,.47),.8)],[((.14,.50),1),((.24,.56),1.5),((.40,.52),1.25)])]
    vs=[(c[0]+fx*x*s,c[1]+d*th/2,c[2]+y*s) for d in(-1,1) for x,y in O]; fs=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; 
    if fx<0: fs=[f[::-1] for f in fs]
    put('silver',vs,fs,[[(.02*(i%9),.0),(.02*(i%9)+.02,0),(.02*(i%9)+.02,.03),(.02*(i%9),.03)] for i in range(n)])
    for (x,y),k in(((.10,.92),.9),((-.02,.885),1),((-.13,.79),1.05),((-.22,.68),1.05),((-.29,.55),1),((-.35,.41),.95),((-.39,.26),.85)):
        for d in(-.008,.010): tube('silver',[T(x+.03-k*(.13*t)+.05*k*max(0,t-.6),y+k*(.05*math.sin(t*3.3)-.12*t*t),(d+.01*math.sin(t*5))*K_) for t in[i/7 for i in range(8)]],.014*s)
def curl(c,r,a0,turns,sd=1,w=.012): tube('iron',[(c[0]+sd*r*(1-t*.78)*math.cos(a0+t*turns*6.2832),c[1],c[2]+r*(1-t*.78)*math.sin(a0+t*turns*6.2832)) for t in[i/22 for i in range(23)]],w)
for nm,sx in(('gate_left',1),('gate_right',-1)):
    grp(nm); GW=1.56; tp=lambda x:1.95+.55*math.sin(min(1,x/GW)*1.5708)**1.6; X=lambda x:sx*x; rc,rr_=(.79,1.18),.56
    log('iron',(0,0,.06),(0,0,tp(0)+.12),.034,8,2,0); log('iron',(X(GW),0,.06),(X(GW),0,tp(GW)+.10),.028,8,2,0); ball('iron',(0,0,tp(0)+.16),(.05,.05,.06),8,6)
    for z in(.14,.48): tube('iron',[(0,0,z),(X(GW),0,z)],.022,8)
    tube('iron',[(X(GW*i/14),0,tp(GW*i/14)) for i in range(15)],.024,8); tube('iron',[(X(GW*i/14),0,tp(GW*i/14)-.17) for i in range(15)],.016,8)
    for q in(rr_,rr_-.055): tube('iron',[(X(rc[0]+q*math.cos(t)),0,rc[1]+q*math.sin(t)) for t in[6.2831853*i/40 for i in range(41)]],.019)
    for i in range(1,11):
        x=GW*i/11; h=rr_**2-(x-rc[0])**2; segs=[(.14,tp(x)+.14)] if h<=0 else [(.14,rc[1]-h**.5),(rc[1]+h**.5,tp(x)+.14)]
        for a_,b_ in segs: b_>a_ and log('iron',(X(x),0,a_),(X(x),0,b_),.013,6,1,0)
        z=tp(x)+.14; log('iron',(X(x),0,z),(X(x),0,z+.13),.026,6,1,0,.003); ball('iron',(X(x),0,z),(.028,.028,.016),8,5)
        i<10 and ball('iron',(X(x+GW/22),0,.31),(.02,.016,.05),8,6)
    for sd in(-1,1):   # dark plate behind the horse
        vs=[(X(rc[0]),sd*.007,rc[1])]+[(X(rc[0])+(rr_-.05)*math.cos(6.2831853*i/40),sd*.007,rc[1]+(rr_-.05)*math.sin(6.2831853*i/40)) for i in range(40)]; fs=[(0,1+i,1+(i+1)%40) for i in range(40)]; put('soot',vs,[f[::-1] for f in fs] if sd>0 else fs,[[(vs[k][0],vs[k][2]) for k in (f[::-1] if sd>0 else f)] for f in fs])
    horse((X(rc[0]+.015),0,rc[1]-.01),.80,sx); [curl((X(x),0,z),.115,a,1.15,sx) for x,z,a in((.16,.62,1.57),(1.42,.62,1.57),(.15,1.68,-1.57),(1.43,1.76,-1.57))]
    box('iron',(X(GW-.06),0,1.18),(.10,.07,.22))
grp('gate_pillar',True)
for a_,u in(((-.36,-.36,0),(1,0,0)),((.36,-.36,0),(0,1,0)),((.36,.36,0),(-1,0,0)),((-.36,.36,0),(0,-1,0))): stones(a_,u,(0,0,1),.72,2.15,None,.14,(.28,.5))
box('rock',(0,0,1.07),(.70,.70,2.14)); box('rock',(0,0,2.2),(1.0,1.0,.13)); box('rock',(0,0,2.31),(.72,.72,.12)); box('snow',(0,0,2.385),(.70,.70,.05)); box('snow',(0,0,2.275),(.96,.96,.03))
grp('gate_lantern'); [box('iron',(x*.11,y*.11,.2),(.02,.02,.34)) for x in(-1,1) for y in(-1,1)]; box('iron',(0,0,.02),(.28,.28,.04)); box('glow',(0,0,.2),(.17,.17,.28)); box('iron',(0,0,.41),(.32,.32,.09),None,.35); ball('iron',(0,0,.47),(.03,.03,.04),8,5)
grp('yard_wall'); [stones((-1.75*s,-.24*s,-.3),(s,0,0),(0,0,1),3.5,1.45) for s in(1,-1)]
for i in range(9): ball('rock',(-1.56+i*.39,R(-.03,.03),1.17),(.23,R(.27,.33),R(.08,.12)),9,6,.35,.6)
for i in range(9): ball('snow',(-1.56+i*.39+R(-.05,.05),R(-.03,.03),1.27),(.20,.22,.03),10,4,.5)
# ---- the silver horse again: door knocker, stall plaques, banner
def disc(m,c,r,y0,y1,n=32,rz_=1):   # round plate facing -y
    vs=[(c[0],c[1]+y0,c[2])]+[(c[0]+r*math.cos(6.2831853*i/n),c[1]+y0,c[2]+r*rz_*math.sin(6.2831853*i/n)) for i in range(n)]; fs=[(0,1+i,1+(i+1)%n) for i in range(n)]; put(m,vs,fs,[[(vs[k][0],vs[k][2]) for k in f] for f in fs])
    R_=vs[1:]+[(x,c[1]+y1,z) for x,_,z in vs[1:]]; fs=[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]; put(m,R_,fs,[[(f[0]*.03,0),(f[0]*.03,.02),(f[0]*.03+.03,.02),(f[0]*.03+.03,0)] for f in fs])
loop=lambda m,c,r,w,n=28,rz_=1: tube(m,[(c[0]+r*math.cos(6.2831853*i/n),c[1],c[2]+r*rz_*math.sin(6.2831853*i/n)) for i in range(n+1)],w)
grp('frontdoor'); kc=(.585,-.0375,1.60); disc('soot',kc,.135,-.016,0); loop('silver',(kc[0],kc[1]-.014,kc[2]),.135,.010); horse((kc[0],kc[1]-.024,kc[2]+.005),.20,1,.014)
ball('silver',(kc[0],kc[1]-.03,kc[2]-.125),(.022,.022,.018),10,6); loop('silver',(kc[0],kc[1]-.042,kc[2]-.205),.078,.011); ball('silver',(kc[0],kc[1]-.040,kc[2]-.283),(.022,.018,.018),10,6); ball('iron',(kc[0],kc[1]-.008,kc[2]-.283),(.032,.014,.032),10,6)
grp('stall_plaque'); disc('logdk',(0,0,0),.27,-.03,0,36,1.12); loop('iron',(0,-.028,0),.27,.013,36,1.12); horse((0,-.042,.055),.36,1,.016)
box('silver',(0,-.036,-.185),(.27,.012,.062)); [ball('iron',(x,-.044,-.185),(.008,.005,.008),6,4) for x in(-.122,.122)]; [ball('iron',(0,-.034,z),(.014,.009,.014),8,5) for z in(.268,-.262)]
grp('horse_banner'); BW,BH=.62,1.95
def wav(x,z): e=min(1,abs(x)/BW); return -.075+.030*e*e*math.sin(z*5+x*3)+.014*e*math.sin(x*11+z*2)
def bcl(u,v):
    x=(u-.5)*2*BW; L_=BH-.38*(1-abs(x)/BW) if abs(x)<BW else BH; L_=BH-.34*abs(math.cos((x/BW)*math.pi/2)); z=-.04-v*L_; return(x,wav(x,z),z)
sheet('woolblue',lambda u,v:bcl(1-u,v),28,40,.008)
for k,w in((1.0,.014),(.90,.007)):
    E=[(.5-.5*k,i/20*k) for i in range(21)]+[(.5-.5*k+k*i/28,k) for i in range(1,29)]+[(.5+.5*k,k-i/20*k) for i in range(1,21)]; tube('silvercloth',[(p[0],p[1]-.006,p[2]-(.06*(1-k)*6 if 0 else 0)) for p in(bcl(*q) for q in E)],w)
hc=(0,-.94); loop('silvercloth',(0,-.094,hc[1]),.44,.012,40); loop('silvercloth',(0,-.092,hc[1]),.40,.006,40)
_h=horse; n0={k:len(v) for k,v in PIECES.items()}; horse((.01,-.088,hc[1]),.64,1,.012)
for (g_,m),P in list(PIECES.items()):   # the banner's horse is stitched cloth, not metal
    if g_=='horse_banner' and m in('silver','leather'): PIECES.setdefault((g_,'silvercloth' if m=='silver' else 'woolrust'),[]).extend(P); del PIECES[g_,m]
log('logdk',(-.76,-.05,0),(.76,-.05,0),.024,10,4,.02); [ball('silver',(s_*.78,-.05,0),(.04,.04,.04),12,8) for s_ in(-1,1)]; [loop('iron',(x,-.05,-.02),.035,.006,12) for x in(-.5,-.25,0,.25,.5)]; [log('iron',(x,.06,0),(x,-.06,0),.012,6) for x in(-.66,.66)]
# ---- bath: water, steam, and little comforts
EXTRA={}
def extra(g,m,rows,tris): EXTRA.setdefault(g,[]).append((m,np.array(rows,float),np.array(tris)))   # rows: x y z u v nx ny nz shade alpha
rows=[];tris=[];n=40
for i in range(9):
    r=i/8
    for j in range(n): a=6.2831853*j/n; x,y=1.46*r*math.cos(a),1.50*r*math.sin(a); rows.append((x,y,.0,x/1.5,y/1.5,0,0,1,1,.80-.34*r**3))
for i in range(8):
    for j in range(n): k=(j+1)%n; a,b,c,d=i*n+j,i*n+n+j,i*n+n+k,i*n+k; tris+=[(a,b,c)]+([(a,c,d)] if i else [])
extra('bath_water','water',rows,tris)
for q,(R_,H_,tw,off) in enumerate(((1.15,1.25,0,0),(.72,1.65,.4,.37),(.35,1.95,.9,.71))):   # steam: soft open columns, clear at top, bottom and seam
    rows=[];tris=[];n=28;m_=8
    for i in range(m_+1):
        v=i/m_
        for j in range(n+1): a=6.2831853*j/n+tw*v; rr_=R_*(1+.22*v+.10*math.sin(a*3+v*4+q)); rows.append((rr_*math.cos(a),rr_*math.sin(a),.03+H_*v,j/n*(3,2,1)[q]+off,-v*H_*.55,math.cos(a),math.sin(a),0,1,(math.sin(math.pi*min(1,v*1.02))**1.3)*(.30,.30,.26)[q]))
    for i in range(m_):
        for j in range(n): a=i*(n+1)+j; tris+=[(a,a+1,a+n+2),(a,a+n+2,a+n+1)]
    extra('bath_steam','steam',rows,tris)
grp('bath_candles')
for i in range(9):
    a=1.75+i*.30+R(-.05,.05); h=(.20,.11,.16,.08,.22,.12,.17,.09,.14)[i]; q=1.57+R(-.03,.05); p=(q*math.cos(a),q*1.03*math.sin(a),.17); log('wax',p,(p[0],p[1],p[2]+h),.045,10,2,.06,cap='wax'); ball('wax',(p[0],p[1],p[2]+.01),(.07,.065,.018),10,4,.25); log('soot',(p[0],p[1],p[2]+h),(p[0]+.003,p[1],p[2]+h+.018),.004,5,1,0,cap='soot'); ball('glow',(p[0],p[1],p[2]+h+.042),(.010,.010,.030),7,6)
grp('bath_bench'); box('plank',(0,0,.42),(.40,1.0,.05)); [box('logdk',(0,y,.2),(.34,.07,.40)) for y in(-.38,.38)]; box('logdk',(0,0,.17),(.05,.80,.07))
for k,(y,z) in enumerate(((-.27,.515),(-.11,.515),(-.19,.645))):   # rolled towels
    m=('linen','silvercloth','linen')[k]; c=(0,y,z); P=[((.072-.0092*t)*math.cos(t*2.2),(.072-.0092*t)*math.sin(t*2.2)) for t in[i*.33 for i in range(22)]]; sheet(m,lambda u,v:(-.17+.34*u,c[1]+P[round(v*21)][0],c[2]+P[round(v*21)][1]),4,21,.006)
for i in range(3): cush(('linen','woolblue','linen')[i],(0,.24,.465+i*.042),(.165,.14,.024),rz((0,.06,-.04)[i]),.25,.7,n=28,k=8,wr=.004)
exec(re.search(r'def barrel\(.*?\n(?=\S)',SRC,re.S)[0]); grp('bath_bucket'); barrel((0,0,0),.17,.30,'plank',False); ball('water',(0,0,.235),(.13,.13,.004),14,4); tube('iron',[(.155*math.cos(t),0,.27+.17*math.sin(t)) for t in[math.pi*i/14 for i in range(15)]],.008); log('plank',(.05,.05,.20),(.17,.10,.50),.013,7,2,.02)
if __name__=='__main__':
    out={}
    for g,L in EXTRA.items():
        for m,A,T in L: tu,tv=tang(A,T); out.setdefault(g,[]).append((m,A,T,tu,tv))
    for g in dict.fromkeys(k[0] for k in PIECES):
        AV=[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)];AF=[(0,1,2,3)]
        for (g_,m),P in PIECES.items():
            if g_!=g or '#' in m: continue
            for vs,fs,uv,sm,rn in P: o=len(AV); AV+=[tuple(v) for v in vs]; AF+=[tuple(i+o for i in f) for f in fs]
        bvh=BVHTree.FromPolygons(AV,AF); rs=np.random.RandomState(1); D=[V(x).normalized() for x in rs.normal(size=(40,3))]
        for (g_,m),P in PIECES.items():
            if g_==g:
                if '#' in m:   # hair keeps its own soft lighting
                    nr=[n for x in NORM[g_,m] for n in x[0]]; sh=[q for x in NORM[g_,m] for q in x[1]]; VA=np.zeros((len(nr),9)); TR=[]; o=0
                    for vs,fs,uv,sm,rn in P:
                        VA[o:o+len(vs),:3]=vs
                        for f_,u_ in zip(fs,uv):
                            for k,q in zip(f_,u_): VA[o+k,3:5]=q
                            TR+=[(o+f_[0],o+f_[1],o+f_[2]),(o+f_[0],o+f_[2],o+f_[3])]
                        o+=len(vs)
                    VA[:,5:8]=nr; VA[:,8]=sh; TR=np.array(TR); tu,tv=tang(VA,TR); out.setdefault(g,[]).append((m,VA,TR,tu,tv)); continue
                for VV,TT in mesh(P): VA,TR=np.array(VV),np.array(TT); tu,tv=tang(VA,TR); out.setdefault(g,[]).append((m,VA,TR,tu,tv))
        print(g,sum(len(x[2]) for x in out[g]),'tris',len(out[g]),'shapes, size',np.round(np.ptp(np.concatenate([x[1][:,:3] for x in out[g]]),axis=0),2))
    pickle.dump(out,open('furn.pkl','wb'))
