import struct,numpy as np
from scipy.spatial import ConvexHull
U=87.5; HK=69.99125   # one cabin metre in game units; game units per physics metre
p=struct.pack; f4=lambda *a:p('<%df'%len(a),*a)
TP='textures\\hearthhold\\cabin\\'
GL={'silvercloth':(50,.6),'silver':(110,2.2),**{k:(20,.15) for k in('linen','knit','woolblue','woolrust','bark','furcream','furbrown','furgrey','furcream_t','furbrown_t','furgrey_t')},'stumptop':(60,.5),'metal':(60,.8),'glass':(150,1.5),'floor':(70,.7),'snow':(20,.25),'iron':(60,.9),'tile':(45,.5)}
def write(path,name,parts,hulls,sse=True):
    S=[];B=[]
    def st(s):
        if s is None: return -1
        if s not in S: S.append(s)
        return S.index(s)
    def add(t,d): B.append([t,d]); return len(B)-1
    av=lambda nm,ex,col:p('<iI',st(nm),len(ex))+b''.join(p('<i',e) for e in ex)+p('<iI',-1,14)+f4(0,0,0,1,0,0,0,1,0,0,0,1,1)+p('<i',col)
    root=add('BSFadeNode',b''); bsx=add('BSXFlags',p('<iI',st('BSX'),130)); col=-1; kids=[]
    if hulls:
        col=add('bhkCollisionObject',b''); ids=[]; prop=p('<3I',0,0,0x80000000)
        for m,P in hulls:
            Q=np.array(P)*U/HK; h=ConvexHull(Q); E=np.unique(np.round(h.equations,5),axis=0); Q=Q[h.vertices]
            ids.append(add('bhkConvexVerticesShape',p('<If',m,.01)+prop*2+p('<I',len(Q))+b''.join(f4(*q,0) for q in Q)+p('<I',len(E))+b''.join(f4(*e) for e in E)))
        ls=add('bhkListShape',p('<I',len(ids))+p('<%di'%len(ids),*ids)+p('<I',hulls[0][0])+prop*2+p('<I',len(ids))+p('<%dI'%len(ids),*[1]*len(ids)))
        rb=add('bhkRigidBody',p('<iI',ls,1)+p('<I B3x',0,1)+prop+p('<BBH',1,0,0xffff)+p('<4I',0,1,0,0)+p('<BBH',1,0,0xffff)+f4(*[0]*4,0,0,0,1,*[0]*8,*[0]*12,*[0]*4)+f4(0,.0996,.0498,1,1,.5,0,.4,104.4,31.57,.15)+p('<4B',7,1,1,1)+p('<4B',0,0,0,0)+p('<3I',0,0,0)+p('<I',0)+p('<H',0))
        assert len(ids)<200; B[col][1]=p('<iHi',root,129,rb)
    for i,(m,A,T,tu,tv) in enumerate(parts if sse else []):
        V=A[:,:3]*U; lo,hi=V.min(0),V.max(0); c=(lo+hi)/2; rad=float(np.linalg.norm(V-c,axis=1).max()); n=len(V); D=np.zeros(n,np.dtype([('p','<3f4'),('bx','<f4'),('uv','<2f2'),('n','u1',3),('by','u1'),('t','u1',3),('bz','u1'),('c','u1',4)])); by=lambda x:np.clip(np.round((x+1)*127.5),0,255).astype(np.uint8)
        D['p']=V; D['bx']=tv[:,0]; uv=A[:,3:5].copy(); D['uv']=uv; D['n']=by(A[:,5:8]); D['by']=by(tv[:,1]); D['bz']=by(tv[:,2]); D['t']=by(tu); D['c'][:,:3]=np.clip(A[:,8:9]*255,0,255).astype(np.uint8); D['c'][:,3]=255
        assert D.itemsize==32 and n<65536 and len(T)<65536
        full=m; m,_,hair=m.partition('#'); ts=add('BSShaderTextureSet',p('<I',9)+b''.join(p('<I',len(x))+x.encode() for x in(TP+m+'.dds',TP+m+'_n.dds',*['']*7))); g,ss=GL.get(m,(30,.45)); gw=m=='glow'; gl=m=='glass'
        sh=add('BSLightingShaderProperty',p('<I',0)+p('<iIi',-1,0,-1)+p('<II',0x82400301&~(0x200 if gl else 0),0x8021&~(1 if gl else 0)|(0x10 if hair else 0))+f4(0,0,1,1)+p('<i',ts)+f4(*((1,.55,.25,1.6) if gw else (0,0,0,1)))+p('<I',3)+f4(.22 if gl else 1,0,g,1,1,1,ss,.3,2)); al=add('NiAlphaProperty',p('<iIiHB',-1,0,-1,4333,0)) if gl else add('NiAlphaProperty',p('<iIiHB',-1,0,-1,4844,100)) if hair else -1
        d=D.tobytes(); tb=T.astype('<u2').tobytes(); kids.append(add('BSTriShape',av(name+':'+m+str(i),[],-1)+f4(*c,rad)+p('<iii',-1,sh,al)+p('<Q',0x0003B00007650408)+p('<HHI',len(T),n,len(d)+len(tb))+d+tb+p('<I',0)))
    B[root][1]=av(name,[bsx],col)+p('<I',len(kids))+b''.join(p('<i',k) for k in kids)+p('<I',0)
    ty=list(dict.fromkeys(b[0] for b in B)); ss=lambda s:bytes([len(s)+1])+s.encode()+b'\0'
    o=b'Gamebryo File Format, Version 20.2.0.7\n'+p('<IBIII',0x14020007,1,12,len(B),100 if sse else 83)+ss('')*3+p('<H',len(ty))+b''.join(p('<I',len(t))+t.encode() for t in ty)+b''.join(p('<H',ty.index(b[0])) for b in B)+b''.join(p('<I',len(b[1])) for b in B)+p('<II',len(S),max(map(len,S)))+b''.join(p('<I',len(s))+s.encode() for s in S)+p('<I',0)+b''.join(b[1] for b in B)+p('<Ii',1,0)
    open(path,'wb').write(o); return len(o)
