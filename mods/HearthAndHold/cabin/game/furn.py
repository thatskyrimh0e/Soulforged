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
if __name__=='__main__':
    out={}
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
