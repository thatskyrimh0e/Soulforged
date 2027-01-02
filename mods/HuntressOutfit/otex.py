# Leather, cloth, metal, bone and feather pictures for the outfit. Original, pure maths. Saved as npy colour+alpha, normal, rough.
import numpy as np,sys,os
from concurrent.futures import ProcessPoolExecutor as PP
N=1024; y,x=np.mgrid[0:N,0:N]/N; PI2=6.28318530718; S=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def nz(seed,lo,hi,ax=1,ay=1):   # seamless noise between two sizes
    r=np.random.default_rng(seed); f=np.fft.rfft2(r.standard_normal((N,N))); ky=np.fft.fftfreq(N,1/N)[:,None]*ay; kx=np.fft.rfftfreq(N,1/N)[None]*ax; k=np.hypot(kx,ky)+1e-9
    v=np.fft.irfft2(f*(k>lo)*(k<hi)/k**1.0,(N,N)); return v/v.std()
def mix(a,b,t): t=np.asarray(t)[...,None]; return np.asarray(a)*(1-t)+np.asarray(b)*t
def save(n,c,h,st,ro,al=None,me=0):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*st*N/1024; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*st*N/1024; v=np.dstack([-gx,gy,np.ones_like(h)]); v/=np.linalg.norm(v,axis=2,keepdims=True)
    al=np.ones((N,N)) if al is None else al
    np.savez('tx/'+n+'.npz',c=np.dstack([np.clip(c,0,1),al]).astype('f4'),n=(v*.5+.5).astype('f4'),r=np.dstack([np.clip(ro*np.ones((N,N)),.05,1)]*3).astype('f4'),me=me)
def hide(seed):   # creased leather: fine grain, folds, scratches, rubbed patches
    g=-abs(nz(seed,40,110)); f=-abs(nz(seed+1,6,22)); sc=sum(S(2.6,3.4,nz(seed+20+i,10,300,*a)) for i,a in enumerate(((1,14),(13,2),(6,6.5)))); w=nz(seed+2,1,9); w2=nz(seed+3,14,90); return g*.5+f*.5-sc*.9,S(.5,2.1,w+.55*w2),np.clip(sc,0,1),w
def leather(n,c,worn,seed,ro=.5): h,w,sc,b=hide(seed); save(n,mix(mix(np.array(c)*.62,np.array(c)*1.35,S(-2,2,b)),worn,np.clip(.40*w*S(-.5,1.6,b)+.42*sc,0,1)),h,1.1,ro+.16*w-.03*h)
def strap(n,c,worn,seed,tool=0):   # v runs across the strap (4 widths long): stitches near both edges, rubbed rims, tooling in the middle
    h,w,sc,b=hide(seed); e=np.minimum(y,1-y); rim=S(.10,.0,e+.018*nz(seed+5,8,60)); gr=np.exp(-((e-.135)/.016)**2); st=np.exp(-((e-.135)/.014)**4)*S(.12,.3,np.sin(PI2*x*26)*.5+.5); k=np.zeros((N,N))
    if tool:
        u=(x*6)%1-.5; v=(y-.5)*3.1; d=abs(v); ch=lambda o,t:np.exp(-((d*.8-(u+o))/t)**2); k=np.maximum.reduce([ch(.16,.04),ch(.0,.04),ch(-.16,.04),np.exp(-((np.hypot(u+.36,v*.55)-.10)/.03)**2)])*S(.95,.8,d)
    col=mix(mix(np.array(c)*.62,np.array(c)*1.35,S(-2,2,b)),worn,np.clip(.34*w+.4*sc+.62*rim+.62*k,0,1)); col=mix(col,(.20,.15,.095),st*.85); col=mix(col,np.array(c)*.25,np.clip(gr-st,0,1)*.8)
    save(n,col,h*.8+3.2*S(0,.07,e)-2.2*gr+3.4*st+3.0*k,1.1,.5+.1*w-.12*k)
def cloth(n,c,c2,seed,strips=4,slit=(.12,.5)):   # ripped rag: v=0 top, v=1 bottom. Long tongues of cloth with rips between them, edges unravelling into threads
    rg=np.random.default_rng(seed); wv=np.sin(PI2*x*150)*np.sin(PI2*y*150); thr=nz(seed,30,200,1,9); th2=nz(seed+9,40,260,9,1); b=nz(seed+1,1,8); d=nz(seed+2,3,40); fold=nz(seed+3,2,6,1,9)
    wob=.012*nz(seed+4,2,14,9,1); cut=np.sort(np.linspace(0,1,strips+1)+np.r_[0,rg.uniform(-.06,.06,strips-1),0]); best=np.full((N,N),-9.); own=np.zeros((N,N))
    st=rg.uniform(*slit,strips+1); st[[0,-1]]=rg.uniform(-.1,.12,2); end=rg.uniform(.70,1.0,strips); end[rg.integers(strips)]=.995; end[rg.integers(strips)]*=.72
    for i in range(strips):
        l=cut[i]+np.where(y<st[i],-.06 if i else .016,.012)+.20*np.clip(y-st[i],0,1)**1.25*(1.3/strips)*2; r=cut[i+1]-np.where(y<st[i+1],-.06 if i<strips-1 else .016,.012)-.20*np.clip(y-st[i+1],0,1)**1.25*(1.3/strips)*2; m=(l+r)/2+.05*rg.uniform(-1,1)*y*y; h=(r-l)/2*np.clip((end[i]-y)/(.42*end[i]),0,1)**.62; q=h-abs(x+wob-m); q=np.where(y>end[i],-9,q); own=np.where(q>best,i,own); best=np.maximum(best,q)
    saw=.014*np.maximum(0,nz(seed+5,50,300,.35,1.6))+.010*nz(seed+6,8,60,1.5,1)   # teeth along every torn edge
    al=(best-saw>0)&(y>-1); hole=(nz(seed+8,7,26,1,1.7)>2.75-.5*y)&(y>.15); hole|=(nz(seed+12,5,16,.8,2.2)>3.0)&(y>.2); near=S(.045,0,best); al&=~hole
    dn=np.zeros((N,N),bool); base=al.copy(); ln=(rg.random(N)**4*130).astype(int)*(rg.random(N)<.34); ln=np.maximum(ln,np.roll(ln,1)*.98).astype(int); cnt=np.full(N,999); drift=np.zeros(N)   # loose threads hanging from every torn lower edge
    for j in range(1,N): cnt=np.where(base[j],0,cnt+1); dn[j]=(cnt>0)&(cnt<ln)&(j>60)
    sh=(5*np.sin(y[:,0]*37+seed)).astype(int); dn=np.stack([np.roll(dn[j],sh[j]) for j in range(N)]); al2=al|dn; t=np.clip(.45+.17*b+.10*d+.16*fold+.10*thr+.06*th2,0,1); col=mix(mix(c,c2,t),np.array(c)*.5,np.clip(.35*S(.6,2,d)+.25*S(.5,1,y),0,1)); fr=np.clip(.55*near+1.*(dn&~al),0,1); col=mix(col,np.array(c2)*1.25,fr*.55)
    save(n,col,wv*.35+.35*thr+.25*th2+1.5*fold+.3*d-1.2*near,.9,.94,al2.astype(float))
def feather(n,a,b,bars,seed):   # v=0 quill, v=1 tip
    u=(x-.5)*2; w=.80*S(-.02,.22,y)*S(1.01,.62,y)**.62*(1+.06*np.sin(y*9+seed)); bx=np.abs(u)/np.maximum(w,1e-3); barb=y-.30*abs(u); nt=nz(seed,5,40,.3,3); sp=np.zeros((N,N)); r=np.random.default_rng(seed)
    for i in range(7): c0=r.uniform(.25,.9); sd=r.choice((-1,1)); sp=np.maximum(sp,(np.sign(u)==sd)*(abs(barb-c0)<.008*(bx-.35)*2.2)*(bx>.45))
    al=((bx<1+.05*np.sin(barb*420))&(sp<.5)|(abs(u)<.022+.02*(1-y)))&(y<.995); fine=np.sin(barb*PI2*120); q=np.exp(-(u/(.035-.018*y))**2)
    col=mix(a,b,S(-.5,.7,np.sin(barb*PI2*bars+.9*nz(seed+3,1,9)*.8+.5*nt)+.45*nt-.15)) if bars else mix(a,b,S(.2,2.4,nt+.5*fine)); col=mix(col,(.30,.24,.16) if bars else (.06,.05,.045),q); save(n,col*(1+.10*fine)[...,None],.5*fine+4*q,.7,.5,al.astype(float))
def metal(n,c,dk,seed,ro): w=nz(seed,2,20); s=nz(seed+1,20,300,1,6); p=S(1.2,2.4,nz(seed+2,14,70)); save(n,mix(mix(c,dk,S(-.4,2.2,w+.5*p)),np.array(c)*1.25,S(1.4,3,s)*.5),.2*s-.9*p+.25*w,.8,ro+.10*S(-1,2,w)+.1*p,None,1)
def bone(n): w=nz(81,2,14,6,1); s=nz(82,20,200,9,1); save(n,mix((.60,.50,.36),(.22,.145,.085),S(.0,2.4,w+.4*s)),-.4*s-.4*w,.7,.42)
def coin(n):
    u,v=(x-.5)*2,(y-.5)*2; r=np.hypot(u,v); t=np.arctan2(v,u); k=np.maximum.reduce([np.exp(-((r-.86)/.045)**2),np.exp(-((r-.62)/.02)**2),(r>.68)*(r<.80)*S(.1,.5,np.sin(t*23)),*[np.exp(-((u*np.cos(q)+v*np.sin(q))/.045)**2)*(r<.5) for q in(0,1.0472,2.0944)],*[np.exp(-((np.hypot(u-.33*np.cos(q),v-.33*np.sin(q))-.11)/.028)**2) for q in np.arange(6)*1.0472]]); w=nz(91,3,40); save(n,mix((.055,.05,.042),(.36,.34,.30),np.clip(.25+.65*k+.12*w,0,1)),4*k+.3*w,.9,.34,None,1)
def cord(n): h=np.sin(PI2*(x*16+y*2)); w=nz(95,20,200); save(n,mix((.030,.016,.010),(.16,.088,.048),np.clip(.45+.4*h+.1*w,0,1)),1.6*h+.2*w,1,.7)
def cordb(n): h=np.sin(PI2*(x*16+y*2)); w=nz(96,20,200); save(n,mix((.010,.009,.009),(.060,.054,.048),np.clip(.45+.4*h+.1*w,0,1)),1.6*h+.2*w,1,.62)
J=[(leather,('blk',(.024,.021,.019),(.17,.125,.085),11,.44)),(leather,('brn',(.085,.042,.024),(.27,.19,.12),21,.5)),(leather,('tan',(.17,.118,.075),(.36,.27,.18),31,.58)),(strap,('sblk',(.024,.021,.019),(.15,.11,.075),41)),(strap,('sbrn',(.080,.038,.021),(.25,.165,.10),51)),(strap,('tool',(.022,.018,.015),(.25,.185,.12),61,1)),(cloth,('rag1',(.020,.020,.018),(.078,.074,.062),71,3,(.15,.45))),(cloth,('rag2',(.125,.108,.080),(.36,.32,.25),75,4,(.25,.6))),(cloth,('rag3',(.048,.046,.037),(.135,.125,.098),79,4,(.1,.5))),(cloth,('rag4',(.030,.029,.024),(.098,.09,.072),86,2,(.2,.5))),(feather,('fdark',(.012,.010,.009),(.060,.045,.035),0,101)),(feather,('fbar',(.10,.068,.045),(.46,.385,.285),9,111)),(metal,('brass',(.34,.235,.125),(.055,.036,.02),121,.34)),(metal,('silver',(.36,.335,.30),(.05,.045,.04),131,.32)),(bone,('bone',)),(coin,('coin',)),(cord,('cord',)),(leather,('gloss',(.016,.015,.015),(.10,.085,.07),141,.26)),(cordb,('lace',))]
def go(i): J[i][0](*J[i][1]); return J[i][1][0]
if __name__=='__main__':
    os.makedirs('tx',exist_ok=True); W=[i for i,j in enumerate(J) if len(sys.argv)<2 or j[1][0] in sys.argv[1:]]
    with PP(4) as p: print(*p.map(go,W))
