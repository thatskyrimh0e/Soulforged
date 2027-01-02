# Fabrics, fur and bark for the furniture. Original, pure maths.
import re,os,numpy as np
from concurrent.futures import ProcessPoolExecutor as PP
import tex; from tex import N,noise,S,mix,save,enc,normal,dds,warp
y,x=np.mgrid[0:N,0:N].astype(float); T=6.28318530718
def weave(name,c1,c2,seed,k=96):   # plain woven cloth
    a=np.sin(T*x*k/N); b=np.sin(T*y*k/N); chk=np.sign(np.sin(T*x*k/2/N+.01)*np.sin(T*y*k/2/N+.01)); h=np.where(chk>0,abs(np.sin(T*x*k/2/N)),abs(np.sin(T*y*k/2/N))); sl=noise(seed,3,60,.6)*.5+noise(seed+1,60,3,.6)*.5; bl=noise(seed+2,4,4,1)
    return save(name,mix(c1,c2,np.clip(.35+.35*h+.14*sl+.10*bl,0,1)),h*1.1+.25*sl,.9,.05+.03*h)
def knit(name,c1,c2,seed):   # cable knit: twisted ropes between ribs
    c=6; p=(x*c/N)%1; h=np.zeros((N,N)); v=y*c/N
    for s in(0,.5):
        ph=T*(v+s); cx=.36+.15*np.sin(ph); up=.55+.45*np.cos(ph); d=np.abs(p-cx)/.15; h=np.maximum(h,np.where(d<1,np.sqrt(np.clip(1-d*d,0,1))*(.65+.35*up),0))
    for q in(.73,.90): d=np.abs(p-q)/.07; h=np.maximum(h,np.where(d<1,np.sqrt(np.clip(1-d*d,0,1))*.55,0))
    st=np.abs(np.sin(T*(y*c*4/N+np.abs(((p*12)%1)-.5)*.9)/1)); f=noise(seed,160,160,.3); H=h*(.8+.2*st)
    return save(name,mix(c1,c2,np.clip(.15+.75*H+.06*f,0,1)),H*9+.4*st+.3*f,1.1,.04+.03*H)
def bark(name):
    b=noise(3,2,4,1.2)*14; r=np.abs(warp(noise(4,3.5,20,.9),0,b)); r2=np.abs(warp(noise(5,8,44,.7),0,b)); f=noise(6,60,120,.4); h=S(.05,1.0,r)*.75+S(0,1.2,r2)*.35; return save(name,mix((.028,.016,.010),(.19,.115,.068),np.clip(h*.8+.06*f,0,1)),h*7+.4*f,2.0,.05+.05*h)
def furt(name,root,tip,seed):   # the felt underneath, and name+"_t": four locks of hair with see-through gaps (roots at the bottom)
    f=noise(seed,70,70,.5); f2=noise(seed+1,12,12,.8); save(name,mix(np.array(root)*.95,np.array(root)*.55+np.array(tip)*.5,np.clip(.5+.2*f+.15*f2,0,1)),f,1.2,np.full((N,N),.04))
    g=np.random.default_rng(seed); A=np.zeros((N,N)); H=np.zeros((N,N)); C=np.zeros((N,N)); xs=np.arange(N)[None,:]; t=1-np.arange(N)[:,None]/N; Wd=N//4
    for v in range(4):
        sway=g.uniform(-.16,.16)*Wd
        for k in range(64):
            x0=(v+.5)*Wd+g.normal(0,.145)*Wd; L=g.uniform(.55,.985) if k<50 else g.uniform(.3,.6); tt=t/L; c=x0+(((v+.5)*Wd-x0)*.28+sway)*tt**1.8+g.normal(0,.07)*Wd*tt**2+4*np.sin(tt*g.uniform(4,9)+k); w=g.uniform(4.5,8)*(1-np.clip(tt,0,1)**2.2)+.9; d=np.abs(xs-c)/w; m=(d<1)&(tt<1); z=np.where(m,np.sqrt(np.clip(1-d*d,0,1))*.5+k/64,0); u=z>H; H=np.where(u,z,H); C=np.where(u,g.uniform(-1,1),C); A=np.maximum(A,m)
        lo,hi=v*Wd+5,(v+1)*Wd-5; A[:,v*Wd:lo]=0; A[:,hi:(v+1)*Wd]=0
    k=np.clip(t*1.15,0,1)**.8*.9+.13*C*A; c=mix(np.array(root)*.75,tip,np.clip(k,0,1)); c=enc(np.clip(c,0,1)); dds(name+'_t',np.concatenate([c,A[...,None]],-1)); n=normal(H,1.5); dds(name+'_t_n',np.concatenate([n*.5+.5,np.full((N,N,1),.09)],-1)); np.save('prev_'+name,(c*A[...,None]*255).astype(np.uint8)); return name
def stump():
    u,v=(x/N-.5)*2,(y/N-.5)*2; r=np.hypot(u,v); a=np.arctan2(v,u); rr=r*(1+.035*np.sin(a*3+.6)+.03*np.sin(a*7+2))+noise(5,5,5,1.3)*.016; q=rr*46+noise(6,3,3,1)*.35; k=q%1; line=np.clip(1-k/.42,0,1)**1.6; var=noise(7,2,2,1)*.1; fine=noise(8,140,140,.4); cr=np.zeros((N,N)); g=np.random.default_rng(3)
    for _ in range(7): t=g.uniform(-3.14,3.14); L=g.uniform(.25,.8); d=np.abs(np.angle(np.exp(1j*(a-t-.1*np.sin(r*9)))))*r; cr=np.maximum(cr,np.clip(1-d/(.007*(1-.6*r/L)+.0005),0,1)*(r<L)*(r>.02))
    heart=1-S(.1,.55,r); c=mix((.46,.285,.145),(.27,.145,.065),np.clip(.62*line+.28*heart+var+.05*fine,0,1)); c*=(1-.45*S(.93,1.0,r))[...,None]*(1-.8*cr)[...,None]; return save('stumptop',c,-.25*line+.1*fine-2*cr,1.6,.20+.05*line)
def water():
    a=noise(301,7,7,1.1); b=noise(302,16,16,.9); h=-np.abs(warp(a,b*6,b*6))*.9+.25*b; return save('water',mix((.055,.15,.145),(.13,.27,.25),np.clip(.5+.25*a,0,1)),h*3,1.0,np.full((N,N),.95))
def steam():   # soft wisps, drawn out upwards
    a=noise(311,5,2.2,1.3); b=noise(312,14,6,.9); w=warp(a,b*16,b*22); al=S(-1.3,2.6,w+.22*b)**1.5; c=np.full((N,N,3),.93); dds('steam',np.concatenate([c,al[...,None]],-1)); np.save('prev_steam',(np.repeat(al[...,None],3,2)*255).astype(np.uint8)); return 'steam'
J=[(stump,()),(tex.simple,('wax',(.62,.54,.40),(.82,.75,.60),321,5,.6,.25)),(weave,('silvercloth',(.34,.35,.38),(.74,.75,.79),281,80)),(tex.simple,('silver',(.24,.25,.27),(.60,.61,.63),271,7,.5,.85)),(weave,('linen',(.42,.35,.265),(.72,.64,.52),201)),(weave,('woolblue',(.018,.034,.062),(.060,.098,.155),211,64)),(weave,('woolrust',(.10,.026,.014),(.25,.075,.036),221,64)),(knit,('knit',(.30,.24,.175),(.74,.66,.54),231)),(bark,('bark',)),(furt,('furcream',(.52,.44,.34),(.90,.84,.74),241)),(furt,('furbrown',(.045,.022,.012),(.26,.145,.075),251)),(furt,('furgrey',(.07,.066,.064),(.40,.385,.37),261))]
def sprigs(name,stem,leaf1,leaf2,lav,seed):   # four dried sprigs hanging from their stems (stems at the bottom of the picture)
    g=np.random.default_rng(seed); A=np.zeros((N,N)); C=mix(stem,leaf1,np.full((N,N),.5)); H=np.zeros((N,N)); Wd=N//4
    def ell(cx,cy,a,b,th,col,h):
        x0,x1=int(max(0,cx-a-2)),int(min(N,cx+a+3)); y0,y1=int(max(0,cy-a-2)),int(min(N,cy+a+3))
        if x1<=x0 or y1<=y0: return
        X,Y=x[y0:y1,x0:x1]-cx,y[y0:y1,x0:x1]-cy; u=X*np.cos(th)+Y*np.sin(th); v=-X*np.sin(th)+Y*np.cos(th); d=(u/a)**2+(v/b)**2*(1+.5*u/a); m=d<1; z=h+np.sqrt(np.clip(1-d,0,1))*.4-.25*(np.abs(v)<1.6)*(not lav); A[y0:y1,x0:x1][m]=1; C[y0:y1,x0:x1][m]=(np.array(col)[None,None]*(.72+.45*(1-np.abs(v)/b*.5))[...,None])[m]; H[y0:y1,x0:x1][m]=z[m]
    for w in range(4):
        cx=(w+.5)*Wd
        for k in range(5):
            x0=cx+g.normal(0,10); lean=g.uniform(-.15,.15)+(k-2)*.075; L=g.uniform(.72,.97)*N; cur=g.uniform(-30,30)
            for t in np.linspace(0,1,150): ell(x0+lean*t*Wd*1.1+cur*t*t*.6,N-1-t*L,3.6-1.6*t,3.6-1.6*t,0,stem,.1)
            n=46 if lav else 17
            for i in range(n):
                t=(.55+.45*i/n) if lav else .14+.86*(i/n)**.9; px=x0+lean*t*Wd*1.1+cur*t*t*.6; py=N-1-t*L; sd=1 if i%2 else -1; tt=g.random(); col=np.array(leaf1)*(1-tt)+np.array(leaf2)*tt
                if lav: ell(px+sd*g.uniform(3,9),py,11,6,-1.57+sd*.7+g.normal(0,.2),col,.3)
                else: q=g.uniform(20,40)*(1-.45*t); ell(np.clip(px+sd*q*.8,w*Wd+q+3,(w+1)*Wd-q-3),py-q*.35,q,q*.36,(-.55 if sd>0 else 3.69)+g.normal(0,.2),col,.3)
    k=A[...,None]; avg=(C*k).sum((0,1))/k.sum(); c=enc(np.clip(C*k+avg*(1-k),0,1)); dds(name,np.concatenate([c,k],-1)); nn=normal(H,2.5); dds(name+'_n',np.concatenate([nn*.5+.5,np.full((N,N,1),.08)],-1)); return name
def food(name,c1,c2,seed,kind):
    a=noise(seed,5,5,1); b=noise(seed+1,45,45,.6)
    if kind=='bread': t=np.clip(.45+.22*a+.10*b,0,1); col=mix(c1,c2,t); fl=S(.7,1.9,noise(seed+2,9,9,.8)); col=col*(1-.45*fl[...,None])+np.array((.78,.68,.52))*.45*fl[...,None]; h=b*.6+a*.5
    else: st=noise(seed+2,40,5,.8); t=np.clip(.5+.3*st+.15*a,0,1); col=mix(c1,c2,t); dots=S(2.0,2.6,noise(seed+3,90,90,1.2)); col=col*(1-.5*dots[...,None])+np.array((.80,.62,.30))*.5*dots[...,None]; h=b*.1
    return save(name,col,h,.9,np.full((N,N),.10 if kind=='bread' else .55))
def pondice():   # clear dark ice with pale cracks and frosty patches
    a=noise(501,4,4,1.1); b=noise(502,40,40,.7); cr=np.zeros((N,N))
    for k,(f,w,s) in enumerate(((3,.030,1.),(6,.045,.7),(13,.07,.4))): z=warp(noise(510+k,f,f,1.3),b*3,a*3); cr=np.maximum(cr,s*np.exp(-(z/w)**2))
    fr=S(-.7,1.7,a+.35*b); col=mix((.20,.31,.37),(.42,.55,.62),np.clip(.4+.25*noise(503,9,9,1),0,1)); col=mix((1,1,1),(1,1,1),fr)*.74*fr[...,None]+col*(1-fr[...,None]); col=col*(1-.75*cr[...,None])+np.array((.78,.88,.93))*.75*cr[...,None]; return save('pondice',col,b*.15-cr*.8+fr*b*.4,.8,np.clip(.95-.6*fr,0,1))
def feathers(name,c1,c2,seed):   # overlapping rounded feathers, tips pointing down
    c=8; h=np.zeros((N,N)); e=np.zeros((N,N)); st=noise(seed,60,8,.6)
    for k in range(3):   # a pixel belongs to the lowest feather tip that covers it
        r=np.floor(y*c/N)-k+1; X=(x*c/N+.5*(r%2))%1-.5; Y=y*c/N-r+.0; d=(X/.56)**2+(np.clip(Y-.55,0,9)/1.0)**2; m=(d<1)&(h==0); h[m]=(1.2-.45*np.sqrt(d)+.25*(1-k*.3))[m]; e[m]=d[m]
    return save(name,mix(c1,c2,np.clip(.62-.55*e**2+.08*st,0,1)),h*3+st*.15,1.1,np.full((N,N),.5))
MORE=[(feathers,('featred',(.20,.010,.008),(.62,.045,.028),601)),(feathers,('featblue',(.010,.035,.16),(.035,.17,.55),611)),(feathers,('featgold',(.50,.24,.012),(.88,.56,.05),621)),(weave,('blackcloth',(.006,.006,.007),(.030,.029,.031),631,72)),(water,()),(steam,()),(sprigs,('herb_t',(.14,.11,.045),(.085,.13,.045),(.19,.21,.085),False,401)),(sprigs,('lav_t',(.17,.17,.08),(.20,.13,.30),(.34,.25,.46),True,402)),(food,('bread',(.24,.105,.035),(.50,.27,.10),411,'bread')),(food,('apple',(.28,.018,.012),(.50,.075,.030),421,'apple')),(tex.simple,('cheese',(.66,.42,.12),(.80,.56,.20),431,6,.6,.25)),(tex.simple,('clay',(.20,.085,.045),(.36,.17,.09),441,7,1.1,.18,.3)),(tex.simple,('glaze',(.055,.085,.10),(.13,.18,.20),451,5,.5,.7)),(tex.simple,('copper',(.42,.17,.085),(.72,.34,.19),461,8,.6,.85)),(pondice,()),(tex.simple,('leafy',(.06,.12,.035),(.24,.36,.13),491,9,1.2,.3)),(tex.simple,('gold',(.42,.24,.045),(.86,.58,.16),531,9,.7,.9)),(tex.simple,('gem',(.07,.02,.16),(.45,.20,.75),481,4,.5,.9)),(tex.simple,('stew',(.13,.05,.018),(.26,.115,.04),471,14,1.6,.6))]
def go(i): return J[i][0](*J[i][1]) if i<len(J) else MORE[i-len(J)][0](*MORE[i-len(J)][1])
if __name__=='__main__':
    with PP(4) as p: print(list(p.map(go,range(len(J)+len(MORE)))))
    from PIL import Image
    im=Image.new('RGB',(2000,800))
    for i,j in enumerate(J): im.paste(Image.fromarray(np.load('prev_%s.npy'%(j[1]+('stumptop',))[0])).resize((400,400)),(i%5*400,i//5*400))
    [os.remove(q_) for q_ in os.listdir('.') if q_.startswith('prev_')]; im.save('ftex.png')
