import struct,numpy as np
from scipy.spatial import ConvexHull
U=87.5; HK=69.99125   # one cabin metre in game units; game units per physics metre
p=struct.pack; f4=lambda *a:p('<%df'%len(a),*a)
TP='textures\\hearthhold\\cabin\\'
F_='textures\\architecture\\farmhouse\\'; VT={'log':F_+'woodpost02','logdk':F_+'woodpost02','plank':F_+'woodwall01','floor':F_+'woodwalkway01','deck':F_+'woodwalkway01','stone':F_+'stonewall01','tile':F_+'stonefloor01','rock':'textures\\landscape\\mountains\\mountainslab02','snow':'textures\\landscape\\snow01','dirt':'textures\\landscape\\dirt02','logend':'textures\\landscape\\trees\\treepineforestcut01'}   # Skyrim's own textures, only pointed at
GL={**{k:(45,.5) for k in('featred','featblue','featgold')},'blackcloth':(20,.12),'gold':(120,2.3),'pondice':(160,2.2),'leafy':(40,.5),'gem':(150,2.6),'copper':(110,2.0),'glaze':(120,1.4),'apple':(90,.9),'stew':(90,1.0),'clay':(30,.35),'bread':(20,.2),'cheese':(40,.4),'herb_t':(20,.15),'lav_t':(20,.15),'water':(190,2.6),'wax':(40,.5),'silvercloth':(50,.6),'silver':(110,2.2),**{k:(20,.15) for k in('linen','knit','woolblue','woolrust','bark','furcream','furbrown','furgrey','furcream_t','furbrown_t','furgrey_t')},'stumptop':(60,.5),'metal':(60,.8),'glass':(150,1.5),'floor':(70,.7),'snow':(20,.25),'iron':(60,.9),'tile':(45,.5)}
def write(path,name,parts,hulls,sse=True,marks=()):   # marks: where people sit, sleep or stand to work (x,y,z in units, facing, kind, sides they can get in from)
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
        ls=add('bhkListShape',p('<I',len(ids))+p('<%di'%len(ids),*ids)+p('<I',hulls[0][0])+prop*2+p('<I',len(ids))+bytes(4*len(ids)))
        rb=add('bhkRigidBody',p('<iI',ls,1)+p('<I B3x',0,1)+prop+p('<BBH',1,0,0xffff)+p('<4I',0,1,0,0)+p('<BBH',1,0,0xffff)+f4(*[0]*4,0,0,0,1,*[0]*8,*[0]*12,*[0]*4)+f4(0,.0996,.0498,1,1,.5,0,.4,104.4,31.57,.15)+p('<4B',5,1,1,0)+p('<4B',0,0,3,0)+p('<3I',0,0,0)+p('<I',0)+p('<H',0))
        assert len(ids)<200; B[col][1]=p('<iHi',root,129,rb)
    for i,(m,A,T,tu,tv) in enumerate(parts if sse else []):
        V=A[:,:3]*U; lo,hi=V.min(0),V.max(0); c=(lo+hi)/2; rad=float(np.linalg.norm(V-c,axis=1).max()); n=len(V); D=np.zeros(n,np.dtype([('p','<3f4'),('bx','<f4'),('uv','<2f2'),('n','u1',3),('by','u1'),('t','u1',3),('bz','u1'),('c','u1',4)])); by=lambda x:np.clip(np.round((x+1)*127.5),0,255).astype(np.uint8)
        D['p']=V; D['bx']=tv[:,0]; uv=A[:,3:5].copy(); D['uv']=uv; D['n']=by(A[:,5:8]); D['by']=by(tv[:,1]); D['bz']=by(tv[:,2]); D['t']=by(tu); D['c'][:,:3]=np.clip(A[:,8:9]*255,0,255).astype(np.uint8); D['c'][:,3]=255 if A.shape[1]<10 else np.clip(A[:,9]*255,0,255).astype(np.uint8)
        assert D.itemsize==32 and n<65536 and len(T)<65536
        m,_,hair=m.partition('#'); sh=None
        def scroll(kind,var,secs,to):   # slides the texture for ever
            k=add('NiFloatData',p('<II',2,1)+f4(0,0,secs,to)); i_=add('NiFloatInterpolator',f4(0)+p('<i',k)); c_=add(kind,b''); return c_,i_,var,secs
        def tie(x,target): c_,i_,var,secs=x; B[c_][1]=p('<iH',-1,72)+f4(1,0,0,secs)+p('<iiI',target,i_,var)
        if m=='steam':
            x=scroll('BSEffectShaderPropertyFloatController',8,26.,1.); s_=(TP+'steam.dds').encode(); sh=add('BSEffectShaderProperty',p('<iIi',-1,0,x[0])+p('<II',0xC0000048,0x30)+f4(0,0,1,1)+p('<I',len(s_))+s_+p('<BBBB',3,255,0,0)+f4(.80,.12,1,0,.80,.86,.90,.55,1.0,24.)+p('<I',0)); tie(x,sh); al=add('NiAlphaProperty',p('<iIiHB',-1,0,-1,4333,0))
        if m=='water' and A.shape[1]>9: x=scroll('BSLightingShaderPropertyFloatController',20,38.,1.)
        if sh is None: pass
        ts=-1 if m=='steam' else add('BSShaderTextureSet',p('<I',9)+b''.join(p('<I',len(x))+x.encode() for x in(VT.get(m,TP+m)+'.dds',VT.get(m,TP+m)+'_n.dds',*['']*7))); g,ss=GL.get(m,(30,.45)); gw=m=='glow'; gl=m=='glass'; wa=m=='water' and A.shape[1]>9
        if m!='steam':
            sh=add('BSLightingShaderProperty',p('<I',0)+p('<iIi',-1,0,x[0] if wa else -1)+p('<II',0x82400301&~(0x200 if gl or wa else 0)|(8 if wa else 0),0x8021&~(1 if gl or wa else 0)|(0x10 if hair else 0))+f4(0,0,1,1)+p('<i',ts)+f4(*((1,.55,.25,1.6) if gw else (0,0,0,1)))+p('<I',3)+f4(.22 if gl else 1,0,g,1,1,1,ss,.3,2)); al=add('NiAlphaProperty',p('<iIiHB',-1,0,-1,4333,0)) if gl or wa else add('NiAlphaProperty',p('<iIiHB',-1,0,-1,4844,100)) if hair else -1
            if wa: tie(x,sh)
        d=D.tobytes(); tb=T.astype('<u2').tobytes(); kids.append(add('BSTriShape',av(name+':'+m+str(i),[],-1)+f4(*c,rad)+p('<iii',-1,sh,al)+p('<Q',0x0003B00007650408)+p('<HHI',len(T),n,len(d)+len(tb))+d+tb+p('<I',0)))
    B[bsx][1]=p('<iI',st('BSX'),131 if any(x[0] in('water','steam') for x in parts) else 130)
    fm=[add('BSFurnitureMarkerNode',p('<iI',st('FRN'),len(marks))+b''.join(f4(*q[:4])+p('<HH',*q[4:]) for q in marks))] if marks else []
    B[root][1]=av(name,[bsx]+fm,col)+p('<I',len(kids))+b''.join(p('<i',k) for k in kids)+p('<I',0)
    ty=list(dict.fromkeys(b[0] for b in B)); ss=lambda s:bytes([len(s)+1])+s.encode()+b'\0'
    o=b'Gamebryo File Format, Version 20.2.0.7\n'+p('<IBIII',0x14020007,1,12,len(B),100 if sse else 83)+ss('')*3+p('<H',len(ty))+b''.join(p('<I',len(t))+t.encode() for t in ty)+b''.join(p('<H',ty.index(b[0])) for b in B)+b''.join(p('<I',len(b[1])) for b in B)+p('<II',len(S),max(map(len,S)))+b''.join(p('<I',len(s))+s.encode() for s in S)+p('<I',0)+b''.join(b[1] for b in B)+p('<Ii',1,0)
    open(path,'wb').write(o); return len(o)
