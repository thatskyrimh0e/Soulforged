# A full, banged warmblood tail, built lying straight back along the four tail bones so the game can hang and swing it.
import numpy as np, math
from shape import pr,sm
def make(seed=5,n=168,root=(0.,-68.,115.5),L=112):
    r=np.random.default_rng(seed); v=[];f=[];uv=[];c=[];w=[]; seg=11
    bones=[('HorsePelvis',0),('HorseTail1',-73.),('HorseTail2',-92.4),('HorseTail3',-114.5),('HorseTail4',-141.8)]
    def wt(y): a=[1]+[float(sm(b+(7 if b<-80 else 3),b-(7 if b<-80 else 3),y)) for _,b in bones[1:]]; return [(bones[i][0],a[i]*(1-(a[i+1] if i<4 else 0))) for i in range(5)]
    rad=lambda s: pr(s,[(0,1.5),(7,2.7),(18,4.6),(36,7.4),(60,9.2),(85,9.0),(104,7.8),(118,6.8)])
    def axis(s): return np.array((0,root[1]-s,root[2]-1.5*float(sm(0,14,s))))
    def add(rows,U,C):
        o=len(v); k=len(rows[0])
        for a,b in zip(rows,C):
            for p,cc in zip(a,b): v.append(p); c.append(cc); w.append(wt(p[1]))
        for i in range(len(rows)-1):
            for j in range(k-1): f.append([o+i*k+j,o+i*k+j+1,o+(i+1)*k+j+1,o+(i+1)*k+j]); uv.append([U[i][j],U[i][j+1],U[i+1][j+1],U[i+1][j]])
    for R,s1,al in((.62,104,(.02,.10)),):   # solid dark heart, so daylight never shows through
        S=np.linspace(-3,s1,12); add([[axis(s)+np.array((math.cos(q)*.85,0,math.sin(q)))*float(rad(max(0,s)))*R*(1 if s<s1-8 else .6) for q in np.linspace(0,2*math.pi,9)] for s in S],[[(.05+.11*j,.25+.4*s/s1) for j in range(9)] for s in S],[[.30]*9]*len(S))
    for i in range(n):
        lay=(i%3)/2; s0=r.uniform(-1,24)*(1 if lay<.9 else .7); s1=L+r.normal(0,2.2)-3*(1-lay); q0=i*2.399963; tw=r.normal(0,.22); wd=r.uniform(1.6,2.8); u0=r.integers(0,6)/6; ph=r.uniform(0,6.28); R=.70+.32*lay+r.uniform(-.04,.04); rows=[];U=[];C=[]
        for k in range(seg):
            t=k/(seg-1); s=s0+(s1-s0)*t; q=q0+tw*t+.10*math.sin(3*t+ph); rr=float(rad(s))*R*(.55+.45*min(1,t*5)); row=[]; W=wd*(.55+.75*min(1,t*3))*(1-.25*max(0,t-.8)/.2)
            for j in(-1,0,1): z=q+j*W/max(rr,2.2)*.95; row.append(axis(s)+np.array((math.cos(z)*.85,0,math.sin(z)))*rr*(1+(0.03 if j==0 else 0))+np.array((.5*math.sin(4*t+ph)*t,0,.4*math.sin(5*t+ph*2)*t)))
            rows.append(row); U.append([(u0+(j+1)/2/6*.98+.002,1-t) for j in(-1,0,1)]); C.append([.55+.45*lay]*3)
        add(rows,U,C)
    return dict(v=np.array(v),f=f,uv=uv,c=np.array(c),w=w,m=[0]*len(f))
def hair(W=1024,H=1024,seed=8):
    r=np.random.default_rng(seed); x=np.arange(W)/W; y=(np.arange(H)+.5)/H; B=np.zeros((H,W)); 
    for k,a in((48,.6),(130,1.),(330,.9)):
        b=r.normal(0,1,k); q=(x[None]+(.004*np.sin(2*np.pi*(y+r.random()))+.0015*np.sin(2*np.pi*(3*y+r.random())))[:,None])%1*k; i=q.astype(int)%k; t=q%1; t=t*t*(3-2*t); B+=a*(b[i]*(1-t)+b[(i+1)%k]*t)
    B=(B-B.mean())/B.std(); k=np.clip(.45+.2*B,0,1)[...,None]; col=np.array((.0045,.004,.004))*(1-k)+np.array((.040,.032,.028))*k
    c=(x*6)%1; edge=np.minimum(c,1-c)*2; k=220; tip=r.random(k)[(x*k).astype(int)]; A=edge[None]*2.2+.40*B*.5-.12-.5*np.clip(.10-y,0,1)[:,None]/.10; A-=np.clip((.02+.10*tip[None]-y[:,None])*40,0,3); A-=.35*np.clip(.35-y,0,1)[:,None]/.35*(B<-.3); return col,np.clip(A*2.2,0,1),B
