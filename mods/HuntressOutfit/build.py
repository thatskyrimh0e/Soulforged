# The outfit as wearable pieces: every point tied to the wearer's own bones, physics bones added, both body weights.
import numpy as np,math,pickle,struct,os,shutil
from scipy.spatial import cKDTree
p=struct.pack; f4=lambda *a:p('<%df'%len(a),*a); D=math.radians; A=np.array
Z=pickle.load(open('nyx.pkl','rb')); HP=pickle.load(open('hips.pkl','rb')); HN='NPC Pelvis [Pelv];NPC Spine [Spn0];NPC R Thigh [RThg];NPC L Thigh [LThg];NPC R Butt;NPC R Pussy02;NPC R RearThigh;NPC R FrontThigh;NPC Spine1 [Spn1]'.split(';')
N1,N0=[np.load('nodes%d.npz'%i) for i in(1,0)]; PC=pickle.load(open('outfit.pkl','rb')); TG,META,HEEL,ENV=pickle.load(open('tags.pkl','rb')); OUT='pkg/'; MD=OUT+'meshes/huntersoutfit/'; XD=OUT+'SKSE/Plugins/hdtSkinnedMeshConfigs/HuntersOutfit/'
PEL,SP2,HEAD='NPC Pelvis [Pelv]','NPC Spine2 [Spn2]','NPC Head [Head]'
swap=lambda n:n.replace('NPC R ','NPC @ ').replace('NPC L ','NPC R ').replace('NPC @ ','NPC L ').replace('[R','[@').replace('[L','[R').replace('[@','[L') if n.startswith(('NPC R ','NPC L ')) else ('L'+n[1:] if n[:2]=='R ' else 'R'+n[1:] if n[:2]=='L ' else n)
def clean(n,calm): 
    if 'Pussy' in n: return PEL
    if calm: n=PEL if 'Butt' in n else n.replace('FrontThigh','Thigh [RThg]' if ' R ' in n else 'Thigh [LThg]').replace('RearThigh','Thigh [RThg]' if ' R ' in n else 'Thigh [LThg]')
    return n
# measured spots: place at full weight, step to light weight, bones
SPOT={k:([],[],[]) for k in('torso','leg','hip')}
def spot(k,a,b,w,m=False):
    for s in((1,-1) if m else (1,)): q=A((s,1,1)); SPOT[k][0].append(a*q); SPOT[k][1].append((b-a)*q); SPOT[k][2].append({(swap(n) if s<0 else n):v for n,v in w.items()})
for r in range(180):
    for c in range(32):
        if Z['R1'][r,2+2*c]<=0: continue
        w={Z['names'][i]:v/255 for i,v in Z['W'][r,c] if v}; k='torso' if r<50 else 'leg'
        if r<50 and r<3: continue
        if r>=120 and N1['o'][r,c][2]>8.5: continue
        spot(k,N1['o'][r,c],N0['o'][r,c],w,r>=50)
for i in range(17):
    for j in range(16):
        w={HN[a]:v/255 for a,v in HP['W'][i,j] if v}; P1,P0=N1['h'][i,j],N0['h'][i,j]
        if P1[2]>61: spot('hip',P1,P0,w,True)
TREE={k:(cKDTree(A(v[0])),A(v[1]),v[2]) for k,v in SPOT.items()}
def near(k,V,n=5,side=0):   # weights and weight-slider step for points
    t,st,w=TREE[k]; d,i=t.query(V,40 if side else n); d=np.atleast_2d(d); i=np.atleast_2d(i); oW=[];oS=[]
    for dd,ii in zip(d,i):
        if side: ok=[(x,y) for x,y in zip(dd,ii) if t.data[y][0]*side>0][:n]; dd,ii=zip(*ok)
        g=1/(A(dd)**2+.15); g/=g.sum(); q={}
        for gg,y in zip(g,ii):
            for b,v in w[y].items(): q[b]=q.get(b,0)+gg*v
        oW.append(q); oS.append((g[:,None]*st[list(ii)]).sum(0))
    return oW,A(oS)
def top4(q): s=sorted(q.items(),key=lambda t:-t[1])[:4]; t=sum(v for _,v in s); s=[(b,v/t) for b,v in s if v/t>.012]; t=sum(v for _,v in s); s=[(b,round(v/t*2048)) for b,v in s]; s[0]=(s[0][0],2048-sum(v for _,v in s[1:])); return {b:v/2048 for b,v in s if v}
# ------------------------------------------------ physics bones
NC=16; ZA,ZJ=72.0,(65.0,57.5,49.5); CUST={}   # name -> (parent, place, turn about the upright axis)
def env(z,a): f=min(max(z-40,0),34.999); i=int(f); f-=i; t=(a/(math.pi/32))%64; j=int(t); t-=j; g=lambda q:ENV[40+q][j]*(1-t)+ENV[40+q][(j+1)%64]*t; return g(i)*(1-f)+g(i+1)*f
ang=lambda c:2*math.pi*c/NC
for c in range(NC):
    for k,z in enumerate((ZA,*ZJ)): q=env(z,ang(c)); q=q+A((math.cos(ang(c)),math.sin(ang(c)),0))*.6; CUST['HO Skirt%02d_%d'%(c,k)]=(PEL,q,ang(c))
for k,(b,m,*_) in META.items():
    par=SP2 if k=='pend' else PEL; n={'pend':'HO Choker','fang':'HO Fang'}.get(k,'HO Feather'+k[1:]); a=math.atan2(b[1]+3,b[0]) if par==PEL else math.pi/2; CUST[n+'_0']=(par,A(b),a); CUST[n+'_1']=(par,A(m),a)
def skirtw(v,base):
    a=math.atan2(v[1]+3,v[0])%(2*math.pi); c=a/(2*math.pi)*NC; i=int(c); t=c-i; z=v[2]; lv=[0]*4   # which link of the chain carries this height
    J=(ZA,*ZJ); k=0 if z>=ZA else 1 if z>=ZJ[0] else 2 if z>=ZJ[1] else 3; lv[k]=1.
    for m in range(3):
        u=(z-J[m])/2.4
        if abs(u)<1: lv=[0]*4; s=.5+.5*u; s=s*s*(3-2*s); lv[m]=s; lv[m+1]=1-s
    q={}
    for m,l in enumerate(lv):
        if not l: continue
        if m==0:
            for b,w in base.items(): q[b]=q.get(b,0)+w*l
        else:
            for cc,w in((i%NC,1-t),((i+1)%NC,t)): n='HO Skirt%02d_%d'%(cc,m); q[n]=q.get(n,0)+w*l
    return q
SKEL={'NPC Head [Head]':(A((0,-1.5475,120.3436)),np.eye(3))}
for n in list(Z['names'])+[]: b=A(Z['bind'][n]); M=b[:9].reshape(3,3); SKEL[n]=(-M.T@b[9:12]/b[12],M.T)
def Rz(a): c,s=math.cos(a),math.sin(a); return A(((c,-s,0),(s,c,0),(0,0,1.)))
def place(n): return (CUST[n][1],Rz(CUST[n][2])) if n in CUST else SKEL[n]
# ------------------------------------------------ turning pieces into points
RIGID={'brass','silver','bone','coin'}
def tri(pc):
    V,F,UV,C=pc; vs=[];uv=[];co=[];ix={};T=[]
    for f,u in zip(F,UV):
        r=[]
        for a,b in zip(f,u):
            k=(a,round(b[0],4),round(b[1],4))
            if k not in ix: ix[k]=len(vs); vs.append(a); uv.append(b); co.append(C[a])
            r.append(ix[k])
        T+=[(r[0],r[i],r[i+1]) for i in range(1,len(r)-1)]
    return A(vs),A(uv,float),A(co),A(T)
def normals(V,F):
    n=np.zeros_like(V)
    for f in F:
        q=V[list(f)]; c=q.mean(0); m=sum(np.cross(q[i]-c,q[(i+1)%len(f)]-c) for i in range(len(f))); n[list(f)]+=m
    w,inv=np.unique(np.round(V,4),axis=0,return_inverse=True); g=np.zeros_like(w); np.add.at(g,inv.ravel(),n); n=g[inv.ravel()]; l=np.linalg.norm(n,axis=1,keepdims=True); return n/np.where(l<1e-9,1,l)
def split(pc,deg=42):   # hard edges keep their own shading: give each smooth patch its own points
    V,F,UV,C=pc
    if len(V)>70 or len(F)<2: return pc
    fn=[]
    for f in F: q=V[list(f)]; c=q.mean(0); m=sum(np.cross(q[i]-c,q[(i+1)%len(f)]-c) for i in range(len(f))); fn.append(m/(np.linalg.norm(m)+1e-9))
    if len(V)>40: return pc
    nv=[];nf=[];nc=[]
    for f in F: nf.append(list(range(len(nv),len(nv)+len(f)))); nv+=[V[i] for i in f]; nc+=[C[i] for i in f]
    return A(nv),nf,UV,A(nc)
GW={'top':'torso','choker':'neck','corset':'torso','belt':'torso','skirt':'torso','feathers':'torso','charms':'torso','pouches':'leg','garter':'leg','boots':'leg','panties':'hip'}
def bones(g,m,tag,V):   # one set of bones per point
    side=0
    if g in('pouches','garter','boots'): side=1 if V[:,0].mean()>0 else -1
    k=GW[g]; FT_='NPC R Foot [Rft ]' if side>0 else 'NPC L Foot [Lft ]'; T_='NPC R Thigh [RThg]' if side>0 else 'NPC L Thigh [LThg]'
    if k=='neck':
        if tag=='pend': n='HO Choker'; z0=CUST[n+'_0'][1][2]; return [({SP2:.75,HEAD:.25} if v[2]>z0-.2 else {n+'_1':1.}) for v in V],near('torso',np.minimum(V,[99,99,112.5]))[1]*0
        w=np.clip((V[:,2]-110.8)/8.0,0,1); return [{HEAD:x,SP2:1-x} for x in w],np.zeros_like(V)
    if g=='garter' and V[:,2].mean()>58:   # the hanging strap stretches from hip to thigh
        W,S=near('torso',V); u=np.clip((V[:,2]-54)/17,0,1); return [{PEL:float(x),T_:float(1-x)} for x in u],S
    if g=='boots' and V[:,2].min()<13:   # from the ankle down everything follows the foot, stiff like a real stiletto
        u=np.clip((12.4-V[:,2])/6.2,0,1); u=u*u*(3-2*u); W,S=near('leg',np.c_[V[:,0],np.where(V[:,2]<11.5,np.clip(V[:,1],-8,-3.5),V[:,1]),np.maximum(V[:,2],11.5)],5,side); out=[]
        for q,x in zip(W,u): w={clean(b,False):v*(1-x) for b,v in q.items()}; w[FT_]=w.get(FT_,0)+float(x); out.append(w)
        return out,S*(1-u)[:,None]
    one=(np.ptp(V,axis=0).max()<4.3 and (m in RIGID or len(V)<90)) or m in('coin',) or tag=='rigid'; c=V.mean(0)[None]
    Q=c if one else V; 
    if k=='torso' and g=='corset' : pass
    W,S=near(k,Q,5,side); calm=g in('belt','corset','skirt','charms','feathers','pouches') or (g=='garter' and one)
    W=[{} if 0 else w for w in W]; out=[]
    for w in W:
        q={}
        for b,x in w.items(): b=clean(b,calm); q[b]=q.get(b,0)+x
        out.append(q)
    if tag=='rigid': out=[{T_:1.}]
    if one: out=out*len(V); S=np.repeat(S,len(V),0)
    if g=='skirt' or tag=='skirt': S=near('torso',V*[1,1,0]+[0,0,1]*np.maximum(V[:,2:],67))[1]; out=[skirtw(v,o) for v,o in zip(V,out)]
    if tag in META: n={'fang':'HO Fang'}.get(tag,'HO Feather'+tag[1:]); z0=CUST[n+'_0'][1][2]; S=np.repeat(near('torso',CUST[n+'_0'][1][None])[1],len(V),0); out=[(o if v[2]>z0-.05 and one is False else {n+'_1':1.}) for v,o in zip(V,out)]; L_=np.clip((z0-V[:,2])/2.0,0,1); out=[{PEL:float(1-l),n+'_1':float(l)} for l in L_]
    return out,S
# ------------------------------------------------ file writer
GLOSS={'brass':(70,1.5),'silver':(90,1.8),'coin':(60,1.3),'bone':(60,.7),'cord':(20,.25),'lace':(25,.3),'gloss':(90,1.1),'thread':(15,.1),'dark':(10,.05),'fdark':(45,.5),'fbar':(30,.3),**{k:(12,.10) for k in('rag1','rag2','rag3','rag4')}}; CUBE={'brass':('bronze_e',.85),'silver':('shinybright_e',.8),'coin':('shinydull_e',.75)}; TX='textures\\huntersoutfit\\'
half=lambda a:np.asarray(a,'<f2')
def nif(path,shapes,slot,xml=None,heel=0):   # shapes: (name, material or None, V, UV, N, Tan, Bit, C, T, weights)
    S=[];B=[]
    def st(s):
        if s is None: return -1
        if s not in S: S.append(s)
        return S.index(s)
    def add(t,d=b''): B.append([t,d]); return len(B)-1
    def av(nm,ex,t,r,fl=14): return p('<iI',st(nm),len(ex))+b''.join(p('<i',e) for e in ex)+p('<iI',-1,fl)+f4(*t,*r.ravel(),1)+p('<i',-1)
    root=add('NiNode'); ex=[add('NiStringExtraData',p('<ii',st('HDT Skinned Mesh Physics Object'),st(xml)))] if xml else []; used=[]; hh=[add('NiFloatExtraData',p('<if',st('HH_OFFSET'),heel))] if heel else []
    for s in shapes:
        for w in s[9]:
            for b in w:
                if b not in used: used.append(b)
    if xml: used+=[b for b in CUST if b not in used and b.startswith(('HO Choker',) if slot==45 else ('HO Skirt','HO F'))]
    for b in list(used):
        if b in CUST and CUST[b][0] not in used: used.append(CUST[b][0])
    node={b:add('NiNode') for b in used}; kids=[]
    for b in used:
        t,r=place(b); ch=[node[c] for c in used if c in CUST and CUST[c][0]==b]
        if b in CUST: pt,pr=place(CUST[b][0]); t,r=pr.T@(t-pt),pr.T@r
        else: kids.append(node[b])
        B[node[b]][1]=av(b,[],t,r)+p('<I',len(ch))+b''.join(p('<i',c) for c in ch)+p('<I',0)
    info=[]
    for nm,m,V,UV,N,Ta,Bi,C,T,W in shapes:
        n=len(V); bn=[]
        for w in W:
            for b in w:
                if b not in bn: bn.append(b)
        assert len(bn)<=80 and n<65536,(nm,len(bn),n); lo,hi=V.min(0),V.max(0); c=(lo+hi)/2; rad=float(np.linalg.norm(V-c,axis=1).max())
        full=m is not None; dt=[('p','<3f4'),('bx','<f4'),('uv','<2f2'),('n','u1',3),('by','u1'),('t','u1',3),('bz','u1')]+([('c','u1',4)] if full else [])+[('w','<f2',4),('i','u1',4)]; Q=np.zeros(n,np.dtype(dt)); by=lambda x:np.clip(np.round((x+1)*127.5),0,255).astype(np.uint8)
        Q['p']=V; Q['bx']=Bi[:,0]; Q['uv']=UV; Q['n']=by(N); Q['by']=by(Bi[:,1]); Q['bz']=by(Bi[:,2]); Q['t']=by(Ta)
        if full: Q['c'][:,:3]=np.clip(C[:,None]**(1/2.2)*255,0,255).astype(np.uint8); Q['c'][:,3]=255
        per=[[] for _ in bn]
        for v,w in enumerate(W):
            for k,(b,x) in enumerate(w.items()): i=bn.index(b); Q['w'][v,k]=x; Q['i'][v,k]=i; per[i].append((v,x))
        desc=((0x7B<<44|8<<28|7<<24) if full else (0x5B<<44|7<<28))|6<<20|5<<16|4<<8|(11 if full else 10); assert Q.itemsize==(44 if full else 40); d=Q.tobytes(); tb=T.astype('<u2').tobytes(); vm=np.arange(n,dtype='<u2').tobytes()
        part=p('<IIIQ',1,len(d),Q.itemsize,desc)+d+p('<5H',n,len(T),len(bn),0,4)+np.arange(len(bn),dtype='<u2').tobytes()+b'\1'+vm+b'\1'+Q['w'].astype('<f4').tobytes()+b'\1'+tb+b'\1'+Q['i'].tobytes()+p('<H',0)+p('<Q',desc)+tb
        sd=f4(1,0,0,0,1,0,0,0,1,0,0,0,1)+p('<IB',len(bn),1)
        for b,vw in zip(bn,per):
            t,r=place(b); R=r.T; tt=-R@t; q=(V[[v for v,_ in vw]]@R.T+tt) if vw else np.zeros((1,3)); c_=(q.min(0)+q.max(0))/2; sd+=f4(*R.ravel(),*tt,1,*c_,float(np.linalg.norm(q-c_,axis=1).max()))+p('<H',len(vw))+b''.join(p('<Hf',*x) for x in vw)
        da=add('NiSkinData',sd); pa=add('NiSkinPartition',part); sk=add('BSDismemberSkinInstance',p('<4i',da,pa,root,len(bn))+b''.join(p('<i',node[b]) for b in bn)+p('<IHH',1,0x101,slot)); sh=al=-1
        if full:
            cut=m[:3]=='rag' or m in('fdark','fbar'); g,ss=GLOSS.get(m,(38,.55)); cu=CUBE.get(m); tx=[TX+m+'.dds',TX+m+'_n.dds','','','textures\\cubemaps\\'+cu[0]+'.dds' if cu else '',TX+m+'_m.dds' if cu else '','','','']; ts=add('BSShaderTextureSet',p('<I',9)+b''.join(p('<I',len(x))+x.encode() for x in tx))
            sh=add('BSLightingShaderProperty',p('<I',1 if cu else 0)+p('<iIi',-1,0,-1)+p('<II',0x82400303|(0x80 if cu else 0),0x8021|(0x10 if cut else 0))+f4(0,0,1,1)+p('<i',ts)+f4(0,0,0,1)+p('<I',3)+f4(1,0,g,1,1,1,ss,.3,2)+(f4(cu[1]) if cu else b'')); al=add('NiAlphaProperty',p('<iIiHB',-1,0,-1,4844,100)) if cut else -1
        kids.append(add('BSTriShape',av(nm,hh,(0,0,0),np.eye(3))+f4(*c,rad)+p('<iii',sk,sh,al)+p('<Q',desc)+p('<HHI',0,0,0)+p('<I',0))); info.append((nm,n,len(T),len(bn))); hh=[]   # height sits on the boot's first shape, like other heels
    B[root][1]=av('Scene Root',ex,(0,0,0),np.eye(3))+p('<I',len(kids))+b''.join(p('<i',k) for k in kids)+p('<I',0)
    ty=list(dict.fromkeys(b[0] for b in B)); ss=lambda s:bytes([len(s)+1])+s.encode()+b'\0'
    o=b'Gamebryo File Format, Version 20.2.0.7\n'+p('<IBIII',0x14020007,1,12,len(B),100)+ss('')*3+p('<H',len(ty))+b''.join(p('<I',len(t))+t.encode() for t in ty)+b''.join(p('<H',ty.index(b[0])) for b in B)+b''.join(p('<I',len(b[1])) for b in B)+p('<II',len(S),max(map(len,S)))+b''.join(p('<I',len(s))+s.encode() for s in S)+p('<I',0)+b''.join(b[1] for b in B)+p('<Ii',1,0)
    open(path,'wb').write(o); return info,len(o)
def tang(V,UV,N,T):
    e1,e2=V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]; d1,d2=UV[T[:,1]]-UV[T[:,0]],UV[T[:,2]]-UV[T[:,0]]; r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; r=np.where(abs(r)<1e-12,1e-12,r)[:,None]; t=(e1*d2[:,1:]-e2*d1[:,1:])/r; b=(e2*d1[:,:1]-e1*d2[:,:1])/r; o=[]
    for x in(t,b):
        x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-9; s=np.zeros_like(V); [np.add.at(s,T[:,i],x) for i in range(3)]; s-=N*(s*N).sum(1,keepdims=True); l=np.linalg.norm(s,axis=1,keepdims=True); alt=np.cross(N,A((.3,.5,.8))); s=np.where(l<1e-6,alt,s); o.append(s/(np.linalg.norm(s,axis=1,keepdims=True)+1e-9))
    return o
def gather(groups):
    R={}
    for (g,m),L in PC.items():
        if g not in groups: continue
        for pc,tag in zip(L,TG[(g,m)]):
            pc=split((A(pc[0],float),pc[1],pc[2],pc[3])); n=normals(pc[0],pc[1]); W,S=bones(g,m,tag,pc[0]); vi,uv,co,T=tri(pc); v=pc[0][vi]; q=R.setdefault(m,[[],[],[],[],[],[],[],0]); q[0].append(v);q[1].append(v+S[vi]);q[2].append(uv);q[3].append(n[vi]);q[4].append(co);q[5].append(T+q[7]);q[6]+=[top4(W[i]) for i in vi];q[7]+=len(v)
    return R
def shapes(R,k): 
    o=[]
    for m,q in sorted(R.items()): V=np.vstack(q[k]); UV=np.vstack(q[2]); N=np.vstack(q[3]); T=np.vstack(q[5]); a,b=tang(V,UV,N,T);  o.append(('HO_'+m,m,V,UV,N,a,b,np.concatenate(q[4]),T,q[6]))
    return o
# ------------------------------------------------ what the cloth bumps into, and the cloth's own feelers (never drawn)
def proxy():
    import body as b; V=[];T=[];NR=[]; n=16
    def tube(rows,wrap=True):
        o=len(V); V.extend(q for r in rows for q in r)
        for i in range(len(rows)-1):
            for j in range(n): a,c=o+i*n+j,o+i*n+(j+1)%n; T.extend([(a,c,a+n),(c,c+n,a+n)])
    ph=lambda z,a:3.9*math.exp(-((z-44)/9.5)**4)*max(0,math.cos(a-D(34)))**.7 if math.cos(a-D(34))>0 else 0   # room for the pouches
    for s in(1,-1):
        rows=[]
        for z in(31,35.5,40,45,50,55,60,64.5): c=b.L(z,0,s,1)*.5+b.L(z,math.pi,s,1)*.5; r=[]; [r.append(b.L(z,2*math.pi*j/n,s,1)+A((math.cos(2*math.pi*j/n),math.sin(2*math.pi*j/n),0))*(.45+(ph(z,2*math.pi*j/n) if s>0 else 0))) for j in range(n)]; rows.append(r)
        tube(rows)
    tube([[b.T(z,2*math.pi*j/n,1)+A((math.cos(2*math.pi*j/n),math.sin(2*math.pi*j/n),0))*.3 for j in range(n)] for z in(66,68.5,71,74)]); V=A(V); T=A(T)
    W,S=near('leg',V); W2,S2=near('torso',V); W3,_=near('hip',V); o=[]
    for v,a,c in zip(V,W,W2):
        q={}; u=min(1,max(0,(v[2]-62)/4)); w={**{k:x*(1-u) for k,x in a.items()}}
        for k,x in c.items(): w[k]=w.get(k,0)+x*u
        for k,x in w.items(): k=clean(k,True); q[k]=q.get(k,0)+x
        o.append(top4(q))
    return V,T,o,S
def feelers():
    V=[];W=[];T=[]; n=32
    for z in(67,62.5,58,53.5,49,45): V+=[env(z,2*math.pi*j/n)+A((math.cos(2*math.pi*j/n),math.sin(2*math.pi*j/n),0))*.55 for j in range(n)]
    for i in range(5):
        for j in range(n): a,c=i*n+j,i*n+(j+1)%n; T+=[(a,c,a+n),(c,c+n,a+n)]
    W=[top4(skirtw(v,{PEL:1.})) for v in V]
    for k,(b_,m,*r) in META.items():
        if k[0]=='f' and k!='fang':
            pp,q=r; o=len(V); ts=(.15,.4,.65,.9); V+=[pp+(q-pp)*t for t in ts]; W+=[{'HO Feather'+k[1:]+'_1':1.}]*4; T+=[(o,o+1,o+2),(o+1,o+2,o+3)]
    V=A(V); return V,A(T),W,np.zeros_like(V)
def hidden(nm,q,k): V,T,W,S=q; V=V+S*(k==0); n=V-A((0,-3,0)); n[:,2]=0; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; t=np.cross(A((0,0,1.)),n); return (nm,None,V,np.zeros((len(V),2)),n,t,np.cross(n,t),None,T,W)
def xml(f,kin,chains,ties,shp):
    b=lambda L:''.join('  <bone name="%s"/>\n'%n for n in L); v=lambda t,a:'    <%s x="%g" y="%g" z="%g"/>\n'%(t,*a); ID='<basis x="0" y="0" z="0" w="1"/><origin x="0" y="0" z="0"/>'
    o='<?xml version="1.0" encoding="UTF-8"?>\n<system xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="description.xsd">\n  <!-- moved by the body itself -->\n  <bone-default><mass>0</mass></bone-default>\n'+b(kin)+b([c[0] for c,*_ in chains])
    for c,(mass,ld,ad,gr),lim in chains: o+='  <bone-default>\n    <mass>%g</mass>\n    <inertia x="5" y="5" z="5"/>\n    <centerOfMassTransform>%s</centerOfMassTransform>\n    <linearDamping>%g</linearDamping>\n    <angularDamping>%g</angularDamping>\n    <gravity-factor>%g</gravity-factor>\n    <friction>0</friction>\n    <rollingFriction>0</rollingFriction>\n    <restitution>0</restitution>\n  </bone-default>\n'%(mass,ID,ld,ad,gr)+b(c[1:])
    o+='  <bone-default><mass>0</mass></bone-default>\n'
    zero=''.join(v(t,(0,0,0)) for t in('linearStiffness','angularStiffness','linearDamping','angularDamping','linearEquilibrium','angularEquilibrium'))
    for c,_,lim in chains:
        for i in range(1,len(c)): l=lim[min(i-1,len(lim)-1)]; o+='  <generic-constraint bodyA="%s" bodyB="%s">\n    <frameInB>%s</frameInB>\n    <useLinearReferenceFrameA>false</useLinearReferenceFrameA>\n'%(c[i],c[i-1],ID)+v('linearLowerLimit',(0,0,0))+v('linearUpperLimit',(0,0,0))+v('angularLowerLimit',[-x for x in l])+v('angularUpperLimit',l)+zero+'  </generic-constraint>\n'
    for a,c,l in ties: o+='  <generic-constraint bodyA="%s" bodyB="%s">\n    <frameInLerp><translationLerp>0.5</translationLerp><rotationLerp>0.5</rotationLerp></frameInLerp>\n'%(a,c)+v('linearLowerLimit',[-x for x in l])+v('linearUpperLimit',l)+v('angularLowerLimit',(-1.2,-1.2,-1.2))+v('angularUpperLimit',(1.2,1.2,1.2))+zero+'  </generic-constraint>\n'
    open(f,'w').write(o+shp+'</system>\n')
if __name__=='__main__':
    shutil.rmtree(OUT+'meshes',True); shutil.rmtree(OUT+'SKSE',True); os.makedirs(MD); os.makedirs(XD)
    KIT={'choker':(('choker',),45),'top':(('top',),56),'skirt':(('corset','belt','skirt','feathers','charms'),49),'panties':(('panties',),52),'thigh':(('pouches','garter'),53),'boots':(('boots',),37)}; rep={}; BX={}
    X='SKSE\\Plugins\\hdtSkinnedMeshConfigs\\HuntersOutfit\\'; px,fe=proxy(),feelers()
    for n,(gs,slot) in KIT.items():
        R=gather(gs)
        for k in(0,1):   # q[0] is the full-weight shape, q[1] the light one
            sh=shapes(R,1-k)
            if n=='skirt': sh+=[hidden('HO_BodyFeel',px,k),hidden('HO_ClothFeel',fe,k)]
            i,l=nif(MD+n+'_%d.nif'%k,sh,slot,X+n+'.xml' if n in('skirt','choker') else None,HEEL if n=='boots' else 0); rep[n]=(i,l)
        V=np.vstack([s[2] for s in sh]); BX[n]=[math.floor(x) for x in V.min(0)]+[math.ceil(x) for x in V.max(0)]; print(n,slot,'points',sum(x[1] for x in i),'triangles',sum(x[2] for x in i),'most bones',max(x[3] for x in i),l//1024,'KB')
    kin=[]; [kin.append(b) for w in px[2] for b in w if b not in kin]; ch=[(['HO Skirt%02d_%d'%(c,k) for k in range(4)],(.1,.80,.80,.95),((.30,1.25,.15),(.25,.75,.15),(.25,.65,.15))) for c in range(NC)]+[(['HO Feather%d_%d'%(i,k) for k in(0,1)],(.08,.70,.75,.9),((.22,.28,.15),)) for i in range(6)]+[(['HO Fang_0','HO Fang_1'],(.15,.55,.6,1),((.40,.40,.30),))]
    ties=[('HO Skirt%02d_%d'%(c,k),'HO Skirt%02d_%d'%((c+1)%NC,k),(1.2+.9*k,1.2+.9*k,1.5+k)) for k in(1,2,3) for c in range(NC)]
    kin and xml(XD+'skirt.xml',([PEL] if PEL not in kin else [])+kin,ch,ties,'''  <per-triangle-shape name="HO_BodyFeel">
    <margin>0.3</margin>
    <penetration>1.5</penetration>
    <shared>private</shared>
    <tag>HO_body</tag>
    <no-collide-with-tag>HO_body</no-collide-with-tag>
  </per-triangle-shape>
  <per-vertex-shape name="HO_ClothFeel">
    <margin>0.3</margin>
    <shared>private</shared>
    <tag>HO_cloth</tag>
    <can-collide-with-tag>HO_body</can-collide-with-tag>
  </per-vertex-shape>
''')
    xml(XD+'choker.xml',[SP2,HEAD],[(['HO Choker_0','HO Choker_1'],(.15,.6,.65,1),((.40,.14,.25),))],[],''); pickle.dump((rep,BX),open('built.pkl','wb'))
