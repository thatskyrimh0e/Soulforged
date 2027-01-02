# Button braids: three strands really woven into a knot, with the mane drawn into it. Shape only; needs just numpy.
# S(x,y) -> (point, normal) on the neck. make(S, feet) -> dict of arrays.
import numpy as np, math
A=np.array; un=lambda v:v/(np.linalg.norm(v)+1e-9)
class Mesh:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.c=[];s.w=[];s.m=[]
    def grid(s,P,U,C,W,mat,flip=False):   # P[i][j]; W = (foot number, how stiffly it follows that foot)
        n,k=len(P),len(P[0]); o=len(s.v)
        for i in range(n):
            for j in range(k): s.v.append(P[i][j]); s.c.append(C[i][j] if hasattr(C[i],'__len__') else C[i]); s.w.append((W[0],W[1][i] if hasattr(W[1],'__len__') else W[1]))
        for i in range(n-1):
            for j in range(k-1):
                q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; q=q[::-1] if flip else q; s.f.append([o+a*k+b for a,b in q]); s.uv.append([U[a][b] for a,b in q]); s.m.append(mat)
def tube(M,P,N,hw,ht,U0,W,mat,sides=8,closed=False,shade=None,ulen=.10,uw=.75):
    n=len(P); rows=[];U=[];C=[]; l=0
    for i in range(n):
        a,b=(P[(i+1)%(n-1)],P[i-1 if i else n-2]) if closed else (P[min(i+1,n-1)],P[max(i-1,0)])
        t=un(a-b); s=un(np.cross(t,N[i])); u=un(np.cross(s,t)); l+=np.linalg.norm(P[i]-P[i-1]) if i else 0; w=hw[i] if hasattr(hw,'__len__') else hw; h=ht[i] if hasattr(ht,'__len__') else ht; r=[]
        for j in range(sides+1):
            q=2*math.pi*j/sides; c,d=math.cos(q),math.sin(q); r.append(P[i]+s*w*c+u*h*math.copysign(abs(d)**.85,d))
        rows.append(r); U.append([(U0+uw*j/sides,l*ulen) for j in range(sides+1)]); C.append([(shade[i] if shade is not None else 1)*(.42+.58*max(0,math.sin(2*math.pi*j/sides)*.6+.4)) for j in range(sides+1)])
    M.grid(rows,U,C,W,mat)
def knot(M,c,ax,ref,R,i,rng,q=7,n=169,sides=8):
    ax=un(ax); e1=un(ref-ax*(ref@ax)); e2=np.cross(ax,e1); ph=rng.uniform(0,6.28); P=[];N=[];sh=[]; LM=1.0
    for k in range(n):
        t=6*math.pi*k/(n-1); b=q*t/3; lat=LM*math.sin(b); over=math.sin(2*b); az=t+ph+.10*math.sin(2*t+ph); r=R*(.84+.11*over); d=(e1*math.cos(az)+e2*math.sin(az))*math.cos(lat)+ax*math.sin(lat)*.84
        P.append(c+d*r); N.append(d); sh.append(.80+.20*over)
    tube(M,P,N,R*.315,R*.19,rng.uniform(0,.75),(i,1.),0,sides=sides,closed=True,shade=sh)
    rows=[];U=[];C=[]   # dark heart, so no daylight shows through the weave
    for a in range(7):
        la=-math.pi/2+math.pi*a/6; rows.append([c+((e1*math.cos(z)+e2*math.sin(z))*math.cos(la)+ax*math.sin(la)*.84)*R*.84 for z in np.linspace(0,2*math.pi,11)]); U.append([(.05+.02*z,.1*a) for z in range(11)]); C.append([.22]*11)
    M.grid(rows,U,C,(i,1.),0)
    # the tail of the plait, tucked over the top and down into the base
    az=rng.uniform(-.5,.5); d0=e1*math.cos(az)+e2*math.sin(az); Q=[];NN=[]
    for k in range(11): la=1.62-2.1*k/10; d=d0*math.cos(la)+ax*math.sin(la)*.94; Q.append(c+d*R*(1.0+.05*math.sin(math.pi*k/10)-.22*max(0,(k-7)/3))); NN.append(d)
def foot_frame(S,x,y,h=.6):
    p,_=S(x,y); a,_=S(x,y+h); b,_=S(x,y-h); t=un(a-b); l,_=S(x+.5,y); r_,_=S(x-.5,y); s=un(l-r_); n=un(np.cross(s,t)); n=n if n[2]>0 else -n; return p,t,s,n
def make(S,feet,seed=4,lite=False):
    # feet: (y, radius, half length of crest it gathers toward the withers, toward the ears, lean to the right)
    M=Mesh(); rng=np.random.default_rng(seed); info=[]
    for i,(y,R,lb,lf,lean) in enumerate(feet):
        p,t,s,n=foot_frame(S,0,y); R*=rng.uniform(.96,1.04); ax=un(n+s*lean+t*rng.uniform(-.16,.16)); nk=R*.50; c=p+ax*(R*.80); info.append((p,c,R))
        NS,NL=(26,6) if lite else (56,9); rows=[];U=[];C=[]; top=p+ax*R*.30; jit=rng.normal(0,1,NS); jit[0]=0; jag=rng.uniform(.90,1.06,NS)
        for k in range(NL):
            u=k/(NL-1); r=[];cc=[]
            for j in range(NS+1):
                J=j%NS; q=2*math.pi*J/NS; L=(lf if math.sin(q)>0 else lb); ex=math.copysign(abs(math.cos(q))**.8,math.cos(q))*(R*.80); ey=math.copysign(abs(math.sin(q))**.9,math.sin(q))*L*jag[J]
                g,gn=S(ex,y+ey*t[1]); ring=top+un(s*math.cos(q)+t*math.sin(q))*nk; e=u**.85; hug=(1-u)**1.5   # drawn flat along the crest, then sweeps up into the knot
                f=p+(g-p)*(1-e); gg,nn=S(f[0]*0+ex*(1-e),y+ey*t[1]*(1-e)); on=gg+nn*(.05+.34*math.sin(math.pi*min(1,u*1.15))*R/2); w=u**2.6; q3=on*(1-w)+ring*w; q3=q3+n*.035*jit[J]*math.sin(math.pi*u)*R/2; r.append(q3); cc.append((.34+.20*u+.05*jit[J])*(1 if u<.9 else .5))
            rows.append(r); U.append([(j/NS*3.,.02+u*.9) for j in range(NS+1)]); C.append([max(.15,x) for x in cc])
        M.grid(rows,U,C,(i,[min(1,(k/(NL-1))*1.1) for k in range(NL)]),2,flip=True)
        for z in((.05,) if lite else (-.10,.06,.20)):   # waxed thread
            PP=[top+ax*z*R*.5+(s*math.cos(a)+t*math.sin(a))*nk*1.10 for a in np.linspace(0,2*math.pi,15)]; tube(M,PP,[ax]*15,.065*R/2,.065*R/2,0,(i,1.),1,sides=5,closed=True)
        knot(M,c,ax,s,R,i,rng,n=91 if lite else 169,sides=5 if lite else 8)
        for _ in range(5 if lite else 9):   # a few loose hairs
            q=rng.uniform(0,6.28); ey=math.sin(q)*(lf if math.sin(q)>0 else lb)*rng.uniform(.3,.9); g,gn=S(math.cos(q)*R*.4,y+ey*t[1]); d=un(gn+t*rng.uniform(-.6,.6)+s*rng.uniform(-.5,.5)); ln=rng.uniform(.35,.8)*R*.55; PP=[g+d*ln*k/3-n*.10*ln*(k/3)**2 for k in range(4)]; side=un(np.cross(d,rng.normal(0,1,3))); M.grid([[x-side*.022*(1-k/3.3),x+side*.022*(1-k/3.3)] for k,x in enumerate(PP)],[[(.1,.2*k),(.13,.2*k)] for k in range(4)],[[.9,.9]]*4,(i,.4),0)
    return dict(v=A(M.v),f=M.f,uv=M.uv,c=A(M.c),w=M.w,m=M.m,info=info)
def spacing(y0,y1,S,n,R0,R1):   # even steps along the crest, a little closer together toward the ears
    ys=np.linspace(y0,y1,400); p=A([S(0,y)[0] for y in ys]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; w=np.linspace(1.12,.88,n-1); at=np.r_[0,np.cumsum(w)/w.sum()]*l[-1]; y=np.interp(at,l,ys); st=np.gradient(at); return [(float(a),float(R0+(R1-R0)*k/(n-1)),float(s*.56),float(s*.56),.22) for k,(a,s) in enumerate(zip(y,st))]
def hair(n=1024,seed=2):   # own hair picture: colour and bump
    r=np.random.default_rng(seed); x=np.arange(n)/n; H=np.zeros((n,n)); yy=np.arange(n)/n
    for f,a in((24,.5),(60,.7),(140,1.),(300,.8)):
        base=r.normal(0,1,f); dr=r.uniform(-1,1,3)
        sh=(.006*np.sin(2*np.pi*(yy+dr[0]))+.003*np.sin(2*np.pi*(3*yy+dr[1])))[:,None]; q=((x[None]+sh)%1)*f; i=q.astype(int)%f; t=q-np.floor(q); t=t*t*(3-2*t); H+=a*(base[i]*(1-t)+base[(i+1)%f]*t)
    H=(H-H.mean())/H.std(); k=np.clip(.45+.20*H,0,1)[...,None]; col=A((.006,.005,.0045))*(1-k)+A((.058,.043,.034))*k; gold=np.clip((H-1.35)/1.2,0,1)[...,None]*.35; col=col*(1-gold)+A((.26,.16,.085))*gold
    gx=(np.roll(H,-1,1)-np.roll(H,1,1))*.42; gy=(np.roll(H,-1,0)-np.roll(H,1,0))*.42; N=np.stack([-gx,-gy,np.ones_like(H)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); end=np.clip((yy[:,None]-(.05+.085*(base[i]*(1-t)+base[(i+1)%f]*t)+.05*H.clip(-1,1)+.03))*30,0,1); return col,N*.5+.5,end
