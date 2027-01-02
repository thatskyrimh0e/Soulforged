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
# ---- kitchen
def lathe(m,c,P,n=18,jag=0):   # a turned shape: P is [(radius,height)...] from the bottom outside, up, and back down inside
    o=R(0,9); vs=[(c[0]+r*math.cos(6.2831853*j/n)*(1+jag*noise.noise(V((j,z*9,o)))),c[1]+r*math.sin(6.2831853*j/n),c[2]+z) for r,z in P for j in range(n)]; L=[0]
    for a,b in zip(P,P[1:]): L.append(L[-1]+math.hypot(a[0]-b[0],a[1]-b[1]))
    mr=max(r for r,_ in P); fs=[(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for i in range(len(P)-1) for j in range(n)]; put(m,vs,fs,[[(j*mr*6.28/n+o,-L[i]),((j+1)*mr*6.28/n+o,-L[i]),((j+1)*mr*6.28/n+o,-L[i+1]),(j*mr*6.28/n+o,-L[i+1])] for i in range(len(P)-1) for j in range(n)],True)
def cards(m,c,N_,l,w,spread,seed,down=True):   # bunch of sprigs tied at c, fanning out downwards
    g=random.Random(seed); vs=[];fs=[];uv=[];nr=[];sh=[]; dn=V((0,0,-1 if down else 1))
    for i in range(N_):
        a=6.2831853*i/N_*2.4+g.uniform(-.3,.3); out=V((math.cos(a),math.sin(a),0)); sp=spread*(.25+.75*(i+.5)/N_); side=V((-math.sin(a),math.cos(a),0)); p=V(c)+out*.008; o=len(vs); k=g.randrange(4)/4; le=l*g.uniform(.8,1.1); f=g.random()<.5
        for q in range(4):
            u=q/3
            for s_ in(-1,1): vs.append(tuple(p+side*s_*w*(.30+.70*min(1,u*1.6))*.5)); uv.append((k+(.012 if (s_<0)!=f else .238),1-u*.99-.004)); nr.append(tuple((out*1.0+side*s_*.4+V((0,0,.35))).normalized())); sh.append(.55+.5*u)
            p=p+(dn*math.cos(sp*(1.15-.5*u))+out*math.sin(sp*(1.15-.5*u)))*le/3
        fs+=[((o+2*q,o+2*q+1,o+2*q+3,o+2*q+2) if not down else (o+2*q+1,o+2*q,o+2*q+2,o+2*q+3)) for q in range(3)]
    K=(GRP[0],m+'#1'); PIECES.setdefault(K,[]).append((np.array(vs,float),fs,[[uv[k] for k in x] for x in fs],True,1)); NORM.setdefault(K,[]).append((nr,sh))
def mug(c,m='deck'): x,y,z=c; lathe(m,c,[(0,0),(.052,0),(.055,.01),(.047,.13),(.040,.13),(.042,.03),(0,.03)],14); [loop_h('iron',(x,y,z+h),.053-.006*(h>.06),.005) for h in(.022,.108)]; a=R(0,6.28); tube('iron',[(x+(.048+.036*math.sin(t))*math.cos(a),y+(.048+.036*math.sin(t))*math.sin(a),z+.065-.036*math.cos(t)) for t in[math.pi*i/8 for i in range(9)]],.006)
def loop_h(m,c,r,w,n=16): tube(m,[(c[0]+r*math.cos(6.2831853*i/n),c[1]+r*math.sin(6.2831853*i/n),c[2]) for i in range(n+1)],w)
plate=lambda c,m='clay',r=.115: lathe(m,c,[(0,0),(r*.6,0),(r,.018),(r*.98,.024),(r*.62,.009),(0,.009)],20)
bowl=lambda c,m='clay',r=.09,h=.06: lathe(m,c,[(0,0),(r*.5,0),(r*.85,h*.5),(r,h),(r*.93,h),(r*.78,h*.5),(r*.4,.012),(0,.012)],18)
def loaf(c,a=0,s=1):
    M=rz(a); cush('bread',c,(.17*s,.085*s,.065*s),M,.8,.8,n=26,k=10,wr=.006,puff=.15)
    for x in(-.08,-.02,.04,.10): tube('linen',[tuple(V(c)+M@V(((x+.022*t)*s,t*.045*s,(.0745-.016*t*t-.02*abs(x)*3*abs(x)*3)*s))) for t in(-1,-.5,0,.5,1)],.007*s)
grp('kitchen_hearth',True); HW=.80
for s_ in(-1,1): stones((s_*.66-.17,-.72,0),(1,0,0),(0,0,1),.34,1.32,None,.14,(.28,.34)); stones((s_*(HW+.03),-.72 if s_>0 else 0,0),(0,s_,0),(0,0,1),.72,2.95,None,.12); stones((s_*.49,-.70 if s_<0 else -.02,0),(0,-s_,0),(0,0,1),.68,1.3,None,.08); box('rock',(s_*.66,-.36,.65),(.26,.68,1.3))
log('log',(-.98,-.70,1.42),(.98,-.70,1.42),.115,12,5); stones((-HW,-.66,1.53),(1,0,0),(0,0,1),HW*2,1.42,None,.13); box('rock',(0,-.33,2.2),(HW*2-.1,.62,1.5)); box('soot',(0,-.03,.7),(1.1,.04,1.4)); box('rock',(0,-.46,.05),(1.75,1.02,.12)); box('soot',(0,-.36,.125),(.95,.60,.04))
for i in range(5): a=R(-.25,.25); log('logdk',(-.27+R(-.04,.04),-.52+i*.085,.20+(i%2)*.07),(.27+R(-.04,.04),-.52+i*.085+a*.2,.20+((i+1)%2)*.05),R(.040,.055),9,2)
for i in range(26): ball('glow' if i%3==0 else 'soot',(R(-.30,.30),R(-.55,-.16),.15),(R(.018,.034),R(.018,.034),.018),6,4,.3)
for s_ in(-1,1): tube('iron',[(s_*.26,-.66,.15),(s_*.26,-.66,.36),(s_*.26,-.64,.40)],.013); log('iron',(s_*.26,-.64,.19),(s_*.26,-.14,.19),.012,6,2,0)
tube('iron',[(-.47,-.14,.20),(-.47,-.14,1.16),(-.44,-.17,1.20),(.06,-.40,1.20),(.08,-.41,1.17)],.016); tube('iron',[(-.47,-.14,.82),(-.20,-.27,1.19)],.011)
for i in range(6): loop('iron',(0,-.385,1.155-i*.040),.018,.0045,10,1.25) if i%2 else tube('iron',[(0,-.385+.018*math.cos(t),1.155-i*.040+.023*math.sin(t)) for t in[6.2831853*k/10 for k in range(11)]],.0045)
tube('iron',[(.20*math.cos(t),-.385,.74+.21*math.sin(t)) for t in[math.pi*i/16 for i in range(17)]],.010)
lathe('soot',(0,-.385,.40),[(0,0),(.10,.008),(.19,.07),(.232,.17),(.222,.27),(.195,.325),(.215,.355),(.205,.362),(.18,.33),(.20,.27),(.20,.255)],26); lathe('stew',(0,-.385,.655),[(.205,0),(.12,.006),(0,.004)],22); [ball('copper' if i%3==0 else 'cheese' if i%3==1 else 'wax',(R(-.13,.13),-.385+R(-.13,.13),.660),(.024,.020,.012),7,4,.3) for i in range(13)]
for a in(0,2.1,4.2): log('soot',(.13*math.cos(a),-.385+.13*math.sin(a),.44),(.17*math.cos(a),-.385+.17*math.sin(a),.345),.016,6,1,0)
log('plank',(.09,-.33,.63),(.25,-.22,1.02),.013,7,3,.02)
for i,(x,r) in enumerate(((-.55,.085),(-.18,.115),(.20,.095),(.55,.13))):   # copper pans on the chimney breast
    z=2.02; y=-.86; tube('iron',[(x,y+.10,z+.03),(x,y,z+.02),(x,y-.01,z+.05)],.007); box('iron',(x,y,z-.11),(.022,.008,.24)); q=z-.22-r; vs=None
    PP_=[(0,0),(r*.86,0),(r,.055),(r*.97,.055),(r*.83,.008),(0,.008)]; n=20; M=rx(math.pi/2); k0=len(PIECES.get((GRP[0],'copper'),[])); lathe('copper',(0,0,0),PP_,n); P_=PIECES[GRP[0],'copper'][k0]; P_[0][:]=[tuple(M@V(v)+V((x,y+.0,q))) for v in P_[0]]
grp('kitchen_table')
for i in range(5): box('deck',(0,-.40+i*.20,.69),(2.15,.193,.065),None,1)
for x in(-.86,.86): box('logdk',(x,0,.635),(.12,.86,.06)); [log('log',(x+s_*.0,s_*.33,0),(x,s_*.30,.61),.07,12,3) for s_ in(-1,1)]; log('log',(x,-.33,.17),(x,.33,.17),.05)
log('log',(-.9,0,.17),(.9,0,.17),.05)
z=.723; loaf((-.52,.08,z+.05),.35); loaf((-.40,-.14,z+.045),-.5,.85); box('logdk',(-.46,-.02,z+.008),(.56,.42,.018),rz(.1))
ch=[6.2831853*i/24 for i in range(21)]; n=21; c_=(.10,.20); vs=[(c_[0],c_[1],z+h) for h in(0,.085)]+[(c_[0]+.14*math.cos(a),c_[1]+.14*math.sin(a),z+h) for h in(0,.085) for a in ch]; fs=[(2+j,2+j+1,2+n+j+1,2+n+j) for j in range(n-1)]+[(1,2+n+j,2+n+j+1) for j in range(n-1)]+[(0,2,2+n,1),(0,1,2+2*n-1,2+n-1)]; put('cheese',vs,fs,[[(vs[k][0]+vs[k][2],vs[k][1]+vs[k][2]) for k in f] for f in fs])
bowl((.50,.02,z),'glaze',.16,.085)
for i in range(7): a=i*1.05; r=.085 if i<6 else 0; p=(.50+r*math.cos(a),.02+r*math.sin(a),z+(.085 if i<6 else .135)); ball('apple',p,(.046,.046,.042),14,9,.05,.95); log('logdk',(p[0],p[1],p[2]+.035),(p[0]+.008,p[1],p[2]+.062),.003,5,1,0)
for x,y in((-.80,-.30),(.05,-.30),(.80,-.28),(-.82,.30),(.82,.30)): plate((x,y,z)); mug((x+.17,y*.72+(.02 if y>0 else -.02),z))
lathe('glaze',(-.12,.02,z),[(0,0),(.055,0),(.085,.05),(.088,.10),(.055,.17),(.042,.20),(.052,.225),(.043,.222),(.034,.19),(0,.19)],18); cards('herb_t',(-.12,.02,z+.19),11,.27,.15,.75,5,False); cards('lav_t',(-.12,.02,z+.19),7,.31,.13,.5,6,False)
for x,y,h in((.30,-.13,.16),(.24,-.05,.10)): lathe('iron',(x,y,z),[(0,0),(.055,0),(.05,.012),(0,.012)],14); log('wax',(x,y,z+.01),(x,y,z+h),.024,10,2,.05,cap='wax'); ball('glow',(x,y,z+h+.03),(.009,.009,.026),7,6)
grp('kitchen_bench')
for s_ in(-1,1): box('deck',(0,s_*.085,.378),(1.75,.165,.05))
for x in(-.68,.68): [log('log',(x,s_*.14,0),(x,s_*.09,.36),.045,10,2) for s_ in(-1,1)]
log('log',(-.68,0,.14),(.68,0,.14),.034)
grp('kitchen_rack')   # pole with herbs and garlic; origin is the middle of the pole
log('logdk',(-1.35,0,0),(1.35,0,0),.034,9,4); [tube('strawb',[(x,0,.43),(x,.006,.2),(x,0,.035),(x,-.04,0),(x,0,-.04),(x,.04,0),(x,0,.035)],.008) for x in(-1.1,1.1)]
for i,x in enumerate((-1.22,-.92,-.33,-.05,.55,.84,1.22)): m=('herb_t','lav_t')[i%2]; tube('strawb',[(x,0,-.03),(x,0,-.10)],.006); loop_h('strawb',(x,0,-.125),.016,.009,10); cards(m,(x,0,-.11),13,.34,.16,.34,20+i)
for x,n in((-.63,8),(.26,9),(1.03,7)):   # garlic braids
    tube('strawb',[(x+.008*math.sin(i*1.9),.008*math.cos(i*1.9),-.03-i*.045) for i in range(n+2)],.011)
    for i in range(n*2): a=i*2.4; zz=-.10-i*.0225; r=.036; p=(x+r*math.cos(a),r*math.sin(a),zz); ball('wax',p,(.030,.030,.027),9,6,.10,.95); log('wax',(p[0],p[1],p[2]+.018),(x+.01*math.cos(a),.01*math.sin(a),p[2]+.05),.010,5,1,0,.004,cap='wax')
grp('kitchen_shelves')   # two shelves of jars; back against the wall
for z in(0,.40):
    box('deck',(0,-.15,z),(2.1,.28,.045)); [(box('iron',(x,-.012,z-.10),(.03,.014,.20)),tube('iron',[(x,-.02,z-.19),(x,-.10,z-.12),(x,-.22,z-.03)],.009)) for x in(-.85,0,.85)]
jar=lambda x,z,s,m: (lathe(m,(x,-.15,z+.023),[(0,0),(.055*s,0),(.072*s,.05*s),(.072*s,.13*s),(.048*s,.165*s),(.052*s,.18*s),(.044*s,.18*s)],16),lathe('deck',(x,-.15,z+.023+.172*s),[(.046*s,0),(.046*s,.03),(0,.034)],12))
bott=lambda x,z,s,m: (lathe(m,(x,-.15,z+.023),[(0,0),(.042*s,0),(.046*s,.02),(.046*s,.14*s),(.017*s,.20*s),(.016*s,.27*s),(.020*s,.275*s),(.0,.278*s)],14),log('deck',(x,-.15,z+.02+.27*s),(x,-.15,z+.05+.27*s),.012,8,1,0))
for i,(x,k,s_,m) in enumerate(((-.94,'j',1,'clay'),(-.76,'j',.8,'glaze'),(-.60,'j',1.1,'clay'),(.36,'b',1,'glaze'),(.48,'b',.85,'clay'),(.60,'b',1.05,'glaze'),(.86,'j',1.15,'clay'))): (jar if k=='j' else bott)(x,0,s_,m)
for i in range(5): bowl((-.30,-.15,.023+i*.022),'clay',.10,.055)
for i in range(6): plate((-.02,-.15,.023+i*.012),'glaze',.12)
for i,(x,k,s_,m) in enumerate(((-.90,'b',1,'glaze'),(-.78,'b',.9,'glaze'),(-.20,'j',1.05,'glaze'),(.0,'j',.85,'clay'),(.18,'j',1,'clay'),(.92,'b',1.1,'clay'))): (jar if k=='j' else bott)(x,.40,s_,m)
for x,m in((-.52,'herb_t'),(.55,'lav_t')): lathe('clay',(x,-.15,.423),[(0,0),(.05,0),(.072,.11),(.078,.11),(.078,.13),(.066,.13),(.062,.11),(0,.105)],16); cards(m,(x,-.15,.52),12,.22,.13,.75,40+int(x*10),False)
for i in range(3): mug((.72-.13*i,-.15,.423)) if i!=1 else None
# ---- cozy batch
grp('fire_pit',True); n=15
for k in range(3):
    for i in range(n): a=6.2831853*(i+.5*(k%2))/n; ball('stone',(.92*math.cos(a),.92*math.sin(a),.09+k*.155),(.215,.16,.105),9,6,.3,.5,rz(a+1.5708))
lathe('soot',(0,0,0),[(.80,.40),(.78,.10),(.3,.07),(0,.08)],20)
for i in range(7): a=6.2831853*i/7+R(-.15,.15); log('logdk',(.50*math.cos(a),.50*math.sin(a),.12),(.07*math.cos(a+.5),.07*math.sin(a+.5),.66),R(.045,.062),9,3)
for i in range(40): a=R(0,6.28); r=.42*math.sqrt(R(0,1)); ball('glow' if i%4==0 else 'soot',(r*math.cos(a),r*math.sin(a),.11),(R(.02,.045),R(.02,.045),.022),6,4,.3)
for i in range(5): a=i*1.25+.3; ball('snow',(.95*math.cos(a),.95*math.sin(a),.50),(.16,.11,.03),9,4,.5,1,rz(a+1.57))
grp('log_seat'); log('log',(-.95,0,.27),(.95,0,.27),.20,14,5,.05); [log('logdk',(x,-.22,.05),(x,.22,.05),.075,9,2) for x in(-.6,.6)]
fur('furbrown',drape((.08,0,0),I,.10,.14,.465),.52,.36,.075,.80,.10,seed=51)
grp('log_seat_grey'); log('log',(-.80,0,.26),(.80,0,.26),.19,14,5,.05); [log('logdk',(x,-.21,.05),(x,.21,.05),.07,9,2) for x in(-.5,.5)]
fur('furgrey',drape((-.05,0,0),I,.10,.14,.445),.48,.34,.075,.80,.10,seed=57)
def books(x0,x1,y,z,hmax,g,m_=('leather','woolblue','woolrust','glaze','deck','soot')):
    x=x0
    while x<x1-.02:
        w=g.uniform(.022,.052); h=g.uniform(.68,1.0)*hmax; d=g.uniform(.15,.19)
        if x+w>x1: break
        if g.random()<.07: x+=g.uniform(.03,.09); continue
        t=g.uniform(-.10,.10) if g.random()<.12 else 0; m=g.choice(m_); M=ry(t); c=V((x+w/2,y-d/2,z+h/2+abs(t)*.01)); box(m,c,(w*.94,d,h),M); box('linen',c+V((0,.004,.002)),(w*.72,d*.985,h*.985+.004),M)
        for q in(-.34,.30): box('cheese',c+M@V((0,-d/2-.001,q*h)),(w*.95,.003,.006),M)
        x+=w
def case(W_,H_,sh,seed,D_=.30):   # bookcase, back at y=0
    g=random.Random(seed)
    for s_ in(-1,1): box('logdk',(s_*(W_/2-.03),-D_/2,H_/2),(.06,D_,H_))
    box('deck',(0,-.012,H_/2),(W_-.08,.02,H_-.04)); box('logdk',(0,-D_/2-.01,H_+.02),(W_+.10,D_+.06,.06)); box('logdk',(0,-D_/2+.02,.05),(W_-.1,D_-.04,.10))
    for i in range(sh):
        z=.11+i*(H_-.14)/sh; box('deck',(0,-D_/2,z),(W_-.1,D_-.01,.035)); z+=.018; h=(H_-.14)/sh-.07; a,b=-W_/2+.07,W_/2-.07; k=g.uniform(.45,.75)*(b-a)+a
        if i%2: books(a,k,-.03,z,h,g); xs=k+.02; lo=True
        else: books(k-.3*(b-a),b,-.03,z,h,g); xs=a; lo=False
        xm=(k+.02+b)/2 if lo else (a+k-.3*(b-a))/2; room=(b-k) if lo else (k-.3*(b-a)-a)
        if room>.16:
            c=g.randrange(3)
            if c==0: [box(('leather','woolblue','glaze')[q],(xm,-.14,z+.018+q*.036),(.20,.15,.034),rz(g.uniform(-.25,.25))) for q in range(3)]
            elif c==1: lathe('glaze',(xm,-.14,z),[(0,0),(.04,0),(.062,.05),(.055,.10),(.03,.14),(.036,.155),(.03,.155)],14); cards('lav_t',(xm,-.14,z+.13),6,min(.20,h-.15),.10,.45,seed+i,False)
            else: log('wax',(xm,-.14,z),(xm,-.14,z+.10),.03,10,1,.05,cap='wax'); ball('glow',(xm,-.14,z+.13),(.009,.009,.026),7,6)
grp('bookcase'); case(1.45,2.05,5,61)
grp('window_seat')   # fits under a front window; its back is at y=0 and it faces +y (into the room)
box('logdk',(0,.34,.16),(2.36,.62,.30)); box('deck',(0,.35,.325),(2.44,.70,.04))
for i in range(4): x=-.87+i*.58; box('plank',(x,.655,.165),(.50,.02,.22)); box('iron',(x,.672,.165),(.09,.012,.016)) 
cush('linen',(0,.35,.395),(1.18,.325,.055),I,.16,.5,n=44,k=10,wr=.008,pipe='linen')
for x,m,sz,a,y in((-.98,'knit',.23,1.35,.33),(-.77,'woolblue',.19,1.15,.45),(.99,'linen',.24,-1.35,.34),(.79,'woolrust',.19,-1.2,.22)): cush(m,(x,y,.445+sz*.95),(sz,.09,sz),rz(a)@rx(-.28),.95,.50,wr=.012,n=26,k=12)
fur('furcream',drape((.10,.36,0),I,.27,.09,.458),.50,.52,.08,.8,.08,seed=63)
bk=V((-.28,.34,.462)); [box('leather',bk+V((s_*.075,0,.004)),(.15,.20,.008),ry(-s_*.10)) for s_ in(-1,1)]; [cush('linen',bk+V((s_*.070,0,.017)),(.068,.094,.009),ry(-s_*.06),.15,.4,n=16,k=6,wr=0) for s_ in(-1,1)]
grp('armchair')
for x in(-.50,.50):
    for y in(-.44,.44): log('log',(x,y,0),(x,y,(.62 if y<0 else 1.06)),.07); ball('logend',(x,y,(.62 if y<0 else 1.06)),(.067,.067,.03),12,6)
    log('log',(x,-.55,.57),(x,.5,.57),.065); log('log',(x,-.44,.16),(x,.44,.16),.055)
for y in(-.44,.44): log('log',(-.55,y,.16),(.55,y,.16),.06)
log('log',(-.57,.47,.98),(.57,.47,.98),.06); box('plank',(0,0,.2),(.94,.82,.05)); box('linen',(0,.43,.56),(.94,.05,.76))
cush('linen',(0,-.05,.318),(.425,.45,.105),I,.30,.62,wr=.010,puff=.22,pipe='linen'); cush('linen',(0,.285,.70),(.42,.12,.31),rx(-.2),.42,.55,wr=.014)
def back(a,b):   # a fur thrown over the chair back and down the seat
    L_=b+.62
    if L_<.44: p,n=(a,-.42+L_,.435+.012*math.sin(a*9)),(0,0,1)
    elif L_<.60: t=(L_-.44)/.16*1.35; p,n=(a,.02+.10*math.sin(t),.435+.10*(1-math.cos(t))),(0,-math.sin(t),math.cos(t))
    else: q=L_-.60; p,n=(a,.118+q*.20,.513+q*.96),(0,-.98,.2)
    return p,n
fur('furgrey',back,.33,.62,.075,.72,.07,seed=71)
grp('pet_bed')
for k in range(5):
    r=.44+.018*k; tube('straw',[(r*math.cos(6.2831853*i/36),r*math.sin(6.2831853*i/36)*.88,.03+k*.042+(.05 if abs(i-27)>5 else -.006*k)*(k>1)) for i in range(37)],.027,7)
cush('linen',(0,0,.06),(.41,.36,.05),I,.95,.6,n=28,k=8,wr=.01); fur('furcream',lambda a,b:((a,b,.105-.25*(a*a+b*b)*-.3),(0,0,1)),.37,.32,.06,.95,.03,seg=36,seed=81)
tube('straw2' if 0 else 'linen',[(.56,.16,.03),(.62,.14,.035),(.68,.15,.03)],.018); [ball('linen',(x,y,.03),(.028,.024,.022),8,6,.1) for x,y in((.545,.175),(.55,.145),(.695,.17),(.69,.13))]   # a bone
grp('music')   # lute on the wall, drum and flute below; back at y=0
z=1.55; cush('deck',(0,-.055,z),(.165,.07,.215),I,.9,.85,n=26,k=14,wr=0); vs=[(.155*math.cos(t)*(1-.10*max(0,math.sin(t))),-.122,z+.205*math.sin(t)) for t in[6.2831853*i/28 for i in range(28)]]
lathe('soot',(0,0,0),[(0,0),(.036,0)],16); P_=PIECES[GRP[0],'soot'][-1]; P_[0][:]=[(x,-.128,z+.04+y) for x,y,_ in P_[0]]; P_[1][:]=[f[::1] for f in P_[1]]
box('logdk',(0,-.085,z+.40),(.040,.030,.44)); box('logdk',(0,-.055,z+.655),(.060,.022,.13),rx(.5)); box('logdk',(0,-.128,z-.11),(.09,.012,.016)); [tube('silver',[(x,-.136,z-.11),(x*.8,-.108,z+.60)],.0018,4) for x in(-.015,-.005,.005,.015)]
[log('logdk',(s_*.03,-.045,z+.62+i*.03),(s_*.075,-.045,z+.62+i*.03),.006,6,1,0) for s_ in(-1,1) for i in range(3)]; tube('iron',[(0,0,z+.50),(0,-.06,z+.49),(.03,-.10,z+.51)],.006)
lathe('woolrust',(-.05,-.34,0),[(.20,.0),(.235,.06),(.235,.36),(.205,.42)],24); lathe('linen',(-.05,-.34,.0),[(.212,.40),(.205,.428),(0,.431)],24); [loop_h('deck',(-.05,-.34,h),.235,.016,26) for h in(.05,.38)]
for i in range(14): a=6.2831853*i/14; b_=a+.224; tube('linen',[(-.05+.240*math.cos(a),-.34+.240*math.sin(a),.37),(-.05+.240*math.cos(b_),-.34+.240*math.sin(b_),.06),(-.05+.240*math.cos(a+.449),-.34+.240*math.sin(a+.449),.37)],.005,4)
[(log('deck',(x-.14,-.36+q,.447),(x+.15,-.30-q,.447),.010,7,1,0),ball('linen',(x+.16,-.298-q,.452),(.022,.022,.020),8,6)) for x,q in((-.05,.03),(-.03,-.03))]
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
