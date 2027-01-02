# Paints a coat from scratch: a golden bay with black points, socks, blaze and striped hooves. Every hair follows the way a real coat lies.
import numpy as np
from shape import sm,pr,G,AX,NO,N0,HA,HN,H0
lin=lambda c: np.where(np.array(c)/255<=.04045,np.array(c)/255/12.92,((np.array(c)/255+.055)/1.055)**2.4)
un=lambda v: v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def smooth_noise(p,f,seed):   # soft 3D noise, so both sides and every seam agree. Worked out on a smaller picture: it has no fine detail
    r=np.random.default_rng(seed); o=np.zeros(p.shape[:-1],np.float32)
    for k in range(7): d=r.normal(0,1,3); d=(d/np.linalg.norm(d)*f*r.uniform(.6,1.5)).astype(np.float32); o+=np.sin(p[...,0]*d[0]+p[...,1]*d[1]+p[...,2]*d[2]+np.float32(r.uniform(0,6.28)))
    return o/2.6
def flow(p):   # which way the hair lies
    x,y,z=np.moveaxis(p,-1,0); d=np.zeros(p.shape,np.float32); d[...,1]=-1; d[...,2]=-.28
    nk=sm(38,62,y)*sm(108,126,z+.35*(y-60)); d=d*(1-nk[...,None])+nk[...,None]*np.array((0,-.62,-.78),np.float32)
    hd=sm(92,99,y); d=d*(1-hd[...,None])+hd[...,None]*np.array((0,.55,-.83),np.float32)
    lg=sm(84,60,z); d=d*(1-lg[...,None])+lg[...,None]*np.array((0,-.12,-1),np.float32); rp=sm(-42,-66,y)*(1-lg); d[...,2]-=rp*1.1; return d
def raster(P,N,F,uv,W,H):   # for every dot of the picture: where on the horse it is, and how the surface turns there
    pos=np.full((H,W,3),np.nan,np.float32); nor=np.zeros((H,W,3),np.float32); J=np.zeros((H,W,2,3),np.float32); w=np.array((W,H))
    for k in np.argsort(P[F][:,:,0].mean(1)):
        t=uv[k]*w; lo=np.floor(t.min(0)).astype(int); off=np.floor(uv[k].mean(0)).astype(int)*w; x0,y0=lo; x1,y1=np.ceil(t.max(0)).astype(int)
        if x1-x0>W//3: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); a,b,c=t; d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9: continue
        u=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d; v=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d; g=1-u-v; tol=-min(.6,.9*max(np.ptp(t[:,0]),np.ptp(t[:,1]))/abs(d)); m=(u>=tol)&(v>=tol)&(g>=tol)
        if not m.any(): continue
        Xi=(X[m]-.5).astype(int)%W; Yi=(Y[m]-.5).astype(int)%H; B=np.stack([u[m],v[m],g[m]],-1); q=P[F[k]]; pos[Yi,Xi]=B@q; nor[Yi,Xi]=B@N[F[k]]; E=np.stack([q[1]-q[0],q[2]-q[0]]); J[Yi,Xi]=(np.stack([t[1]-t[0],t[2]-t[0]],1)@np.linalg.pinv(E.T)).astype(np.float32)
    return pos,un(nor),J
def strands(D,ok,L,seed,grain=1):   # drags fine dust along the lie of the coat until it becomes hair
    if grain>1:   # soft locks need no more than a smaller picture
        o=strands(D[::grain,::grain],ok[::grain,::grain],L//grain,seed); o=np.repeat(np.repeat(o,grain,0),grain,1)[:ok.shape[0],:ok.shape[1]]
        for a in(0,1): o=(np.roll(o,1,a)+2*o+np.roll(o,-1,a))/4
        return o
    H,W=ok.shape; n=np.random.default_rng(seed).random(H*W,dtype=np.float32); ids=np.flatnonzero(ok).astype(np.int32); DX=D[...,0].ravel().astype(np.float32); DY=D[...,1].ravel().astype(np.float32); tot=n[ids].copy(); hm,wm=H-1,W-1   # sizes are powers of two, so wrapping is a quick mask
    def run(part):
        t=np.zeros(len(part),np.float32)
        for s in(-1,1):
            k=part; fx=(part&wm).astype(np.float32)+.5; fy=(part//W).astype(np.float32)+.5
            for _ in range(L): fx+=s*DX.take(k); fy+=s*DY.take(k); k=(np.floor(fy).astype(np.int32)&hm)*W+(np.floor(fx).astype(np.int32)&wm); t+=n.take(k)
        return t
    from concurrent.futures import ThreadPoolExecutor as TP
    with TP(6) as ex: tot+=np.concatenate(list(ex.map(run,np.array_split(ids,48))))
    t=tot/(2*L+1); o=np.zeros(H*W,np.float32); o[ids]=np.clip((t-t.mean())/t.std(),-2.4,2.4); return o.reshape(H,W)
def spread(a,ok,n=16):   # bleed past the edges so seams never show. Only the growing edge is touched, so it is quick
    H,W=ok.shape; c=a.shape[-1]; a=a.reshape(-1,c).copy(); k=ok.ravel().copy(); near=lambda i: (i-i%W+(i+1)%W,i-i%W+(i-1)%W,(i+W)%(H*W),(i-W)%(H*W)); o=ok; e=np.flatnonzero(o&~(np.roll(o,1,0)&np.roll(o,-1,0)&np.roll(o,1,1)&np.roll(o,-1,1)))
    for _ in range(n):
        t=np.unique(np.concatenate(near(e))); t=t[~k[t]]
        if not len(t): break
        v=np.zeros((len(t),c),np.float32); m=np.zeros(len(t),np.float32)
        for q in near(t): g=k[q]; v+=a[q]*g[:,None]; m+=g
        a[t]=v/m[:,None]; k[t]=True; e=t
    return a.reshape(H,W,c),k.reshape(H,W)
def paint(P,N,F,uv,old,oldn,W=4096,H=2048,seed=3):
    """old, oldn: the existing colour and bump pictures at W x H, used for the mouth and the veins. Colours are linear."""
    pos,nor,J=raster(P,N,F,uv,W,H); ok=~np.isnan(pos[...,0]); pos=np.nan_to_num(pos).astype(np.float32); x,y,z=np.moveaxis(pos,-1,0); ax=np.abs(x)
    d=flow(pos); d+=.20*np.stack([smooth_noise(pos,.16,k) for k in(1,2,3)],-1); d=un(d-nor*(d*nor).sum(-1,keepdims=True)); d=d.astype(np.float32); D=(J*d[...,None,:]).sum(-1); del J; D/=np.linalg.norm(D,axis=-1,keepdims=True)+1e-6
    hair=strands(D,ok,13,seed); lock=strands(D,ok,30,seed+1,2); fine=.75*hair+.32*lock; lo=smooth_noise(pos,.10,5); mid=smooth_noise(pos,.32,6)
    q=pos[...,1:]; a=(q-H0)@HA; h=(q-H0)@HN; head=sm(90,97,y)*(z>100)
    C=lambda *c: lin(c).astype(np.float32); mix=lambda A,B,t: A*(1-t[...,None])+B*t[...,None]
    gold=C(164,113,71); warm=C(132,85,51); deep=C(80,53,36); black=C(22,18,17); white=C(226,218,208)
    col=mix(np.broadcast_to(gold,pos.shape).copy(),warm,np.clip(.42+.20*lo+.10*mid,0,1))
    back=np.clip(sm(.35,1,nor[...,2])*sm(95,120,z)*.85*(1-head)+.45*sm(108,128,z)*(1-head)*sm(50,20,y),0,1); col=mix(col,deep,np.clip(back+.05*lo,0,.8))
    crest=sm(7,1.5,ax)*sm(.2,.9,nor[...,2])*sm(24,40,y)*(1-head); col=mix(col,deep,crest*.6)
    col=mix(col,deep,(.45*G(y,46,10)*G(z,98,12)+.28*G(y,-58,12)*G(z,104,14)+.45*sm(84,70,z)*(z>50)))     # sooty shoulder and quarter, darker thighs
    col=mix(col,gold*1.12,.35*G(y,-34,9)*G(z,92,9)*(1-back)+.25*G(y,0,24)*sm(92,80,z)*(z>70))
    col*=(1+.125*fine*sm(0,1,ok))[...,None]
    fr=y>10; jag=1.1*lock+.8*hair+1.6*mid
    pt=np.where(fr,sm(62,50,z+.9*jag),sm(67,51,z+.9*jag+.35*np.where(fr,0,y+62)*.0)); pt=pt*(z<80); col=mix(col,black*(1+.35*np.clip(fine,-2,2))[...,None],pt)
    st=np.where(fr,30.5,36.5)+1.6*np.sin(np.arctan2(x-np.sign(x)*12.4,y-np.where(fr,40,-65))*1.0)+1.2*mid+.55*lock+.35*hair; so=sm(.35,-.35,z-st); col=mix(col,white*(1+.075*fine)[...,None]*(1-.10*sm(14,9,z))[...,None],so)
    # face: blaze, soft dark muzzle, dark around the eyes
    bw=pr(a,[(4,0),(7,.5),(10,2.0),(14,2.2),(20,1.35),(28,.95),(35,1.0),(40,1.35),(44,1.3),(47,.4),(50,0)])*(1+.10*mid)+.12*lock+.10*hair; bl=sm(.22,-.22,np.abs(x-.25*np.sin(a*.22))-bw)*sm(.15,.5,nor[...,1:]@HN)*head*(bw>.2)*(a>6)*(a<48.5)
    eye=np.sqrt((ax-8)**2+(y-106)**2+(z-147.1)**2); col=mix(col,C(46,30,24),head*np.clip(.80*sm(4.2,2.2,eye)+.22*sm(8,4,eye),0,1)); col=mix(col,warm*.8,head*.35*sm(6,1.5,ax)*sm(30,10,a)); mz=head*sm(34,43,a+.5*mid); col=mix(col,C(50,38,36),mz*.92); col=mix(col,white*(1+.07*fine)[...,None],bl); col=mix(col,C(196,150,142),bl*sm(41,45,a)*.75)
    ear=(y>90)*sm(157,160,z)*(ax>3.5); col=mix(col,black*1.3,ear*np.clip(.75*sm(162,167,z)+.55*sm(.25,.7,nor[...,1]),0,1))
    # hooves: pale horn with dark stripes and growth rings
    y0=np.where(fr,46.,-55.); hz=(z<11.3-.45*np.maximum(0,y0-y))&(ax>5); cx=np.sign(x)*np.where(fr,13.1,13.7); th=np.arctan2(x-cx,y-np.where(fr,45.5,-57)); str_=.5+.5*np.sin(th*7+1.5*np.sin(th*2+x.clip(-1,1)*1.7)+.9*np.sin(th*3.3)+.8); str_=sm(.30,1.0,str_+.10*np.sin(th*31)+.06*np.sin(th*67)); horn=mix(np.broadcast_to(C(150,122,94),pos.shape).copy(),C(50,37,30),str_*.68); horn*=(1+.06*np.sin(z*4.2+.5*np.sin(th*3))+.05*np.sin(th*90))[...,None]; horn=mix(horn,C(60,46,38),(nor[...,2]<-.6)*.7); col=np.where(hz[...,None],horn,col)
    u=(np.arange(W)+.5)/W; v=1-(np.arange(H)+.5)/H; U,Vt=np.meshgrid(u,v); mouth=(z>95)&(U>.245)&(U<.5)&(Vt>.45)&ok; col=np.where(mouth[...,None],old,col)
    bump=(.55*hair+.45*lock)*np.where(hz|mouth,0,1)*np.where(mz>.5,.35,1); n=oldn*2-1; gx=(np.roll(bump,-1,1)-np.roll(bump,1,1))*.085; gy=(np.roll(bump,-1,0)-np.roll(bump,1,0))*.085; n=n.copy(); n[...,0]=n[...,0]*.85-gx; n[...,1]=n[...,1]*.85-gy; n[hz,:2]*=.5; n[...,:2]*=(1-.6*sm(38,50,y)*sm(68,78,z)*sm(120,106,z)*(1-head))[...,None]; n[...,2]=np.maximum(n[...,2],.3); n=un(n)
    spec=np.where(hz,.45,.30+.07*np.clip(fine,-2,2))*np.where(mz>.5,.8,1); spec=np.where(mouth,.6,spec)
    col,k=spread(np.clip(col,0,1).astype(np.float32),ok); nn,_=spread(n.astype(np.float32),ok); base=C(120,76,44); col[~k]=base; nn[~k]=(0,0,1); return col,nn*.5+.5,np.clip(spec,0,1).astype(np.float32),ok
