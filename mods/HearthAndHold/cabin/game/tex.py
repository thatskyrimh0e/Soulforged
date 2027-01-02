# Original, seamless textures for the cabin. Pure maths, nothing copied.
import numpy as np, etcpak, struct, os, sys
from concurrent.futures import ProcessPoolExecutor as PP
N=1024; OUT='out/textures/hearthhold/cabin/'; os.makedirs(OUT,exist_ok=True)
def noise(seed,fu,fv,p=1.0,n=N):   # seamless filtered noise; fu/fv = roughly how many features across u(x) and v(y)
    r=np.random.default_rng(seed); f=np.fft.fft2(r.standard_normal((n,n))); ky=np.fft.fftfreq(n)[:,None]*n; kx=np.fft.fftfreq(n)[None,:]*n; k=np.sqrt((kx/fu)**2+(ky/fv)**2); a=1/(1+k**2)**(p+.5); a[0,0]=0; x=np.fft.ifft2(f*a).real; return x/x.std()
S=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
enc=lambda l:np.where(l<=.0031308,l*12.92,1.055*np.maximum(l,1e-6)**(1/2.4)-.055)
def warp(img,du,dv): y,x=np.mgrid[0:N,0:N]; return img[(y+dv).astype(int)%N,(x+du).astype(int)%N]
def normal(h,strength):   # h in metres-ish, x=u, y=v
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength; n=np.stack([-dx,-dy,np.ones_like(h)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
def dds(name,rgba):
    a=np.clip(rgba*255+.5,0,255).astype(np.uint8); mips=[]; f=a.astype(np.float32); w,h=a.shape[1],a.shape[0]
    while True:
        im=np.clip(f+.5,0,255).astype(np.uint8); hh,ww=im.shape[:2]
        if hh<4 or ww<4: im=np.pad(im,((0,max(0,4-hh)),(0,max(0,4-ww)),(0,0)),'edge')
        mips.append(etcpak.compress_bc7(im.tobytes(),im.shape[1],im.shape[0]))
        if hh==1 and ww==1: break
        f=f[:hh//2*2 or 1,:ww//2*2 or 1]; f=(f[0::2]+f[1::2])/2 if hh>1 else f; f=(f[:,0::2]+f[:,1::2])/2 if ww>1 else f
    hd=b'DDS '+struct.pack('<7I',124,0xA1007,h,w,len(mips[0]),1,len(mips))+b'\0'*44+struct.pack('<2I4s5I',32,4,b'DX10',0,0,0,0,0)+struct.pack('<5I',0x401008,0,0,0,0)+struct.pack('<5I',98,3,0,1,0)
    open(OUT+name+'.dds','wb').write(hd+b''.join(mips))
def save(name,col,h,ns,spec):
    c=enc(np.clip(col,0,1)); dds(name,np.concatenate([c,np.ones((N,N,1))],-1)); n=normal(h,ns); dds(name+'_n',np.concatenate([n*.5+.5,np.clip(spec,0,1)[...,None]],-1)); np.save('prev_'+name,(c*255).astype(np.uint8)); return name,[round(float(x),3) for x in c.reshape(-1,3).mean(0)]
mix=lambda a,b,t:np.array(a)[None,None]*(1-t[...,None])+np.array(b)[None,None]*t[...,None]
def wood(name,dark,light,seed,knots=5,crack=.5,ns=34,sp=.22):   # grain runs along u
    bend=noise(seed,2,3,1.5)*9; g=noise(seed+1,2.2,46,.55); fine=noise(seed+2,7,230,.35); big=noise(seed+3,1.5,7,1.2); y,x=np.mgrid[0:N,0:N]; r=np.random.default_rng(seed)
    kn=np.zeros((N,N)); off=np.zeros((N,N))
    for _ in range(knots):
        cx,cy,s=r.uniform(0,N),r.uniform(0,N),r.uniform(9,19); dx=(x-cx+N/2)%N-N/2; dy=(y-cy+N/2)%N-N/2; d=np.sqrt((dx/1.9)**2+dy**2)/s; kn=np.maximum(kn,np.exp(-d**2*1.1)); off+=np.sign(dy+.01)*s*1.5*np.exp(-d**2*.22)*np.exp(-np.abs(dy)/(s*2.2)); 
    G=warp(g,0,-off+bend); FF=warp(fine,0,-off+bend); ring=np.sin(6.2832*(warp(y.astype(float),0,-off*1+bend)*13/N)+big*1.2); t=np.clip(.5+.17*G+.10*FF+.11*big+.07*ring,0,1); cr=S(1.75,2.5,-G+.35*FF)*crack
    c=mix(dark,light,S(.1,.9,t)); c*=(1-.72*cr)[...,None]; kc=mix(np.array(dark)*.42,np.array(dark)*.9,S(-1,1,FF)); c=c*(1-kn[...,None]*.85)+kc*kn[...,None]*.85
    h=.35*t+.10*FF*.3-.9*cr-.25*kn; return save(name,c,h,ns/10,sp*(.55+.9*t)*(1-.7*cr))
def stone(name,seed,dark,light,ns,sz=(95,250),rows=(70,140),gap=7,hue=.10,sp=.16,flat=False):
    r=np.random.default_rng(seed); y,x=np.mgrid[0:N,0:N].astype(float); wx=noise(seed+5,9,9,1)*(2 if flat else 7); wy=noise(seed+6,9,9,1)*(2 if flat else 7); H=np.zeros((N,N)); C=np.zeros((N,N,3)); hs=[]
    while sum(hs)<N-rows[0]: hs.append(r.integers(*rows))
    hs=np.array(hs)*N/sum(hs); y0=0
    for hh in hs:
        ws=[]
        while sum(ws)<N-sz[0]: ws.append(r.integers(*sz))
        ws=np.array(ws)*N/sum(ws); x0=r.uniform(0,N)
        for ww in ws:
            cx,cy=x0+ww/2,y0+hh/2; dx=(x+wx-cx+N/2)%N-N/2; dy=(y+wy-cy+N/2)%N-N/2; dy=dy+dx*r.uniform(-.05,.05)*(0 if flat else 1); a=np.abs(dx)/(ww/2-gap/2); b=np.abs(dy)/(hh/2-gap/2); e=3.2 if not flat else 14; d=(a**e+b**e)**(1/e); k=np.clip(1-d,0,1); hh_=np.sqrt(1-(1-np.clip(k*(2.1 if not flat else 9),0,1))**2)*r.uniform(.8,1.1); m=hh_>H; tt=r.uniform(0,1); hv=r.uniform(-1,1)*hue; base=np.array(dark)*(1-tt)+np.array(light)*tt; base=base*np.array([1+hv,1,1-hv*1.3]); H=np.where(m,hh_,H); C[m]=base; x0+=ww
        y0+=hh
    n1=noise(seed+7,14,14,.8); n2=noise(seed+8,70,70,.5); body=S(.02,.25,H); C=C*(1+.16*n1+.11*n2)[...,None]; mort=np.array(dark)*.42; C=C*body[...,None]+mort*(1-body[...,None])*(1+.15*n2)[...,None]; C*=(.62+.38*S(0,.8,H))[...,None]
    return save(name,C,H*(9 if not flat else 3.5)+.45*n1+.32*n2,ns/10,sp*(.5+.5*body)*(1+.2*n2))
def rings():
    y,x=(np.mgrid[0:N,0:N]/N-.5)*2; r=np.hypot(x,y); a=np.arctan2(y,x); w=noise(5,5,5,1.3)*.035; rr=r+w; g=.5+.5*np.sin(rr*68+noise(6,4,4,1)*.5); fine=noise(8,120,120,.4); cr=np.zeros((N,N)); q=np.random.default_rng(3)
    for _ in range(6): t=q.uniform(-3.14,3.14); L=q.uniform(.35,.95); d=np.abs(np.angle(np.exp(1j*(a-t-.1*np.sin(r*9)))))*r; cr=np.maximum(cr,np.clip(1-d/(.010*(1-.5*r)+.002),0,1)*(r<L)*(r>.03))
    c=mix((.17,.082,.036),(.40,.235,.115),np.clip(.25+.55*g+.1*fine,0,1)); c*=(1-.35*S(.82,.98,r))[...,None]*(1-.75*cr)[...,None]; return save('logend',c,.4*g+.1*fine-1.6*cr,2.2,.10+.05*g)
def simple(name,c1,c2,seed,f,ns,sp,an=1,p=.9):
    a=noise(seed,f,f*an,p); b=noise(seed+1,f*6,f*6*an,.5); return save(name,mix(c1,c2,np.clip(.5+.2*a+.1*b,0,1)),a*.6+b*.25,ns,np.clip(sp+.05*b,0,1))
J=[(wood,('log',(.115,.052,.022),(.36,.19,.088),11,7,.8,38,.22)),(wood,('logdk',(.045,.02,.010),(.155,.075,.037),21,6,.9,38,.18)),(wood,('plank',(.15,.072,.032),(.38,.21,.10),31,8,.35,24,.24)),(wood,('floor',(.075,.034,.016),(.235,.115,.052),41,5,.45,22,.42)),(wood,('deck',(.13,.066,.038),(.30,.17,.10),51,5,.9,34,.16)),(wood,('cabdoor',(.016,.021,.025),(.045,.055,.06),61,1,.3,18,.25)),
 (stone,('stone',71,(.10,.088,.074),(.31,.275,.225),22)),(stone,('tile',81,(.15,.135,.118),(.27,.245,.212),16,(330,345),(330,345),9,.05,.30,True)),(rings,()),
 (simple,('metal',(.055,.056,.06),(.12,.12,.128),91,5,1.0,.45,3)),(simple,('snow',(.74,.78,.84),(.90,.92,.95),101,6,2.2,.12)),(simple,('soot',(.008,.007,.007),(.03,.027,.024),111,8,2.5,.03)),(simple,('iron',(.02,.019,.018),(.06,.056,.05),121,20,1.6,.55)),(simple,('rock',(.10,.088,.074),(.30,.265,.215),131,4,4.5,.14)),(wood,('straw',(.20,.13,.045),(.52,.37,.15),161,0,.9,40,.10)),(simple,('dirt',(.05,.035,.025),(.15,.105,.07),171,7,3.5,.06)),(simple,('leather',(.075,.032,.014),(.16,.075,.035),181,9,1.6,.30)),(simple,('glow',(1,.52,.2),(1,.66,.32),141,3,.1,.0)),(simple,('glass',(.30,.36,.42),(.36,.42,.48),151,2,.15,.9))]
def go(i): f,a=J[i]; return f(*a)
if __name__=='__main__':
    with PP(4) as p:
        for r in p.map(go,range(len(J))): print(r)
    from PIL import Image
    T=['log','logdk','plank','floor','deck','stone','tile','logend','metal','snow','rock','cabdoor']; im=Image.new('RGB',(1600,1200))
    for i,t in enumerate(T): im.paste(Image.fromarray(np.load('prev_'+t+'.npy')).resize((400,400)),(i%4*400,i//4*400))
    im.save('tex.png'); [os.remove(f) for f in os.listdir('.') if f.startswith('prev_')]; print(len(os.listdir(OUT)),'files',sum(os.path.getsize(OUT+f) for f in os.listdir(OUT))//1000000,'MB')
