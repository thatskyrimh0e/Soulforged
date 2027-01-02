# meshes + plugin: the home stands in Skyrim's own world, in the forest south of Dawnstar
import pickle,os,struct,math,numpy as np,sys,shutil
from nif import write,U; from solid import C; from place import PLACE,FSOLID,turn,PWZ; from solid2 import UC,UPLACE,UF; from works import WORK,STORE; import site_ as S, nav
M=pickle.load(open('meshes.pkl','rb')); FU=pickle.load(open('furn.pkl','rb')); UN=pickle.load(open('under.pkl','rb')); UN.update(pickle.load(open('yard.pkl','rb'))); SHELL=set(M); M={**M,**FU,**UN}; [M.pop(g) for g in('frontdoor','bath_water') if g in M]; SC=C; C={**C,**FSOLID,**UC,**UF}; C.pop('frontdoor',0); D='out/meshes/hearthhold/cabin/'; shutil.rmtree(D,True); os.makedirs(D); os.makedirs('chk',exist_ok=True); BN={}; WALL=S.WALL; ALLP=PLACE+WALL
assert not set(C)-set(M),set(C)-set(M); assert not (set(WORK)|set(STORE))-set(M)
for g,L in M.items():
    write(D+g+'.nif','HH_'+g,L,C.get(g),True,WORK[g][1] if g in WORK else ()); C.get(g) and write('chk/'+g+'.nif','HH_'+g,L,C[g],False); A=np.concatenate([x[1][:,:3] for x in L])*U; BN[g]=[math.floor(v) for v in A.min(0)]+[math.ceil(v) for v in A.max(0)]
p=struct.pack; cnt=0; ME=0x01000000; nid=[0x800]
sub=lambda t,d:t+p('<H',len(d))+d; z=lambda s:s.encode()+b'\0'
def fid(): nid[0]+=1; return ME|nid[0]-1
def rec(t,f,b,fl=0):
    global cnt; cnt+=1; return t+p('<IIIIHH',len(b),fl,f,0,44,0)+b
def grp(lab,ty,b):
    global cnt; cnt+=1; return b'GRUP'+p('<I4siHHI',len(b)+24,lab if isinstance(lab,bytes) else p('<I',lab),ty,0,0,0)+b
OX,OY,Z0,G=S.OX,S.OY,S.Z0,S.G; warm,cool,small,hide,d_in,d_out,hnav,fdoor,arrive,mark=[fid() for _ in range(10)]; SR=380; TAM,PCELL,FCELL,FLAND,FNAV=0x3C,0xD74,S.D['cell'][0],S.D['land'][0][0],S.D['nav'][0][0]
st={g:fid() for g in sorted(M)}; MOVE={'bath_steam'}; DOORS={'bookcase':'Bookcase','secret_door':'Hidden Door'}; head=lambda g,nm=None:sub(b'EDID',z('HHCabin_'+g))+sub(b'OBND',p('<6h',*BN[g]))+(sub(b'FULL',z(nm)) if nm else b'')+sub(b'MODL',z('hearthhold\\cabin\\'+g+'.nif'))
def cont(g): nm,it,(a,b)=STORE[g]; return rec(b'CONT',st[g],head(g,nm)+(sub(b'COCT',p('<I',len(it)))+b''.join(sub(b'CNTO',p('<Ii',*i)) for i in it) if it else b'')+sub(b'DATA',bytes(5))+sub(b'SNAM',p('<I',a))+sub(b'QNAM',p('<I',b)))
def furn(g):
    nm,mk,kw,(wt,sk),fl=WORK[g]; bed=mk[0][4]==2; n=len(mk); return rec(b'FURN',st[g],head(g,nm)+(sub(b'KSIZ',p('<I',len(kw)))+sub(b'KWDA',p('<%dI'%len(kw),*kw)) if kw else b'')+sub(b'PNAM',bytes(4))+sub(b'FNAM',p('<H',fl))+sub(b'KNAM',p('<I',0x13794))+sub(b'MNAM',p('<I',(0x88000000 if bed else 0x40000000)|(1<<n)-1))+sub(b'WBDT',bytes((wt,sk)))+b''.join(sub(b'FNPR',p('<HH',q[4],q[5])) for q in mk))
top=grp(b'DOOR',0,b''.join(rec(b'DOOR',st[g],head(g,DOORS[g])+sub(b'FNAM',bytes(1))) for g in sorted(DOORS))+rec(b'DOOR',fdoor,sub(b'EDID',z('HHCabinFrontDoor'))+sub(b'OBND',p('<6h',-47,-9,0,48,36,176))+sub(b'FULL',z('Front Door'))+sub(b'MODL',z('Architecture\\Farmhouse\\FarmhouseLDoor01.nif'))+sub(b'SNAM',p('<I',0x3C816))+sub(b'ANAM',p('<I',0x3C819))+sub(b'FNAM',bytes(1))))
top+=grp(b'CONT',0,b''.join(cont(g) for g in sorted(STORE)))+grp(b'FURN',0,b''.join(furn(g) for g in sorted(WORK)))+grp(b'STAT',0,b''.join(rec(b'STAT',st[g],head(g)+sub(b'DNAM',p('<fI',90,0))) for g in sorted(M) if g not in MOVE and g not in DOORS and g not in WORK and g not in STORE))
top+=grp(b'MSTT',0,b''.join(rec(b'MSTT',st[g],head(g)+sub(b'DATA',bytes(1))) for g in sorted(MOVE)))
lig=lambda f,n,rad,col,fade:rec(b'LIGH',f,sub(b'EDID',z(n))+sub(b'OBND',bytes(12))+sub(b'DATA',p('<iI4BI6fIf',-1,rad,*col,0,0,1.0,90.,1.,0,0,0,0)[:48].ljust(48,b'\0'))+sub(b'FNAM',p('<f',fade)))
top+=grp(b'LIGH',0,lig(warm,'HHCabinWarm',640,(255,176,104,0),1.35)+lig(cool,'HHCabinSoft',520,(255,196,140,0),1.0)+lig(small,'HHCabinSmall',SR,(255,178,108,0),1.3))
refs=[]; pers=b''
def ref(base,x,y,h,a=0,sc=0,face=None): refs.append(rec(b'REFR',fid(),sub(b'NAME',p('<I',base))+(sub(b'XSCL',p('<f',sc)) if sc else b'')+sub(b'DATA',p('<6f',OX+x*U,OY+y*U,Z0+h*U,0,0,(-a if face is None else face)%(2*math.pi)))))
for g in M: g in SHELL and ref(st[g],0,0,0)
for g,q,a in ALLP: g!='bookcase' and ref(st[g],*q,a)
for b_,x,y,h in((warm,-3.6,-2.05,1.5),(warm,0,-2.5,4.6),(warm,-1.3,4.0,2.2),(warm,3.2,5.75,.95),(cool,0,4.3,5.6),(warm,-8.2,10.1,2.0),(cool,-4.2,10.3,2.2),(warm,-12.2,10.3,2.3),(cool,0,-9,2.6),(warm,-4.9,-15.4,.7),(cool,3.3,-5.3,1.7),(warm,-11.2,.8,2.3),(small,-11.2,3.6,2.3),(warm,1.6,10.2,1.7),(cool,-12.6,-7.9,1.0),(cool,-12.6,-13.9,1.0),(cool,-8.9,-10.9,1.0),(small,12.5,10.3,3.7),(small,1.5,14.7,.9),(small,2.3,4.7,4.0),(cool,0,-18.9,2.6),(cool,14.8,-1.,2.4)): ref(b_,x,y,h)
# fires that burn, chimney smoke, real water, places to sit
FX=[(0x33DA4,-4.90,-2.05,.58,.70),(0x33DA4,3.25,6.44,.12,.42),(0x33DA4,-9.48,10.125,.20,.52),(0x33DA4,-4.9,-15.4,G+.10,.75),(0xB09E4,-6.44,-2.05,10.9,.9)]
for b_,x,y,h,s_ in FX: ref(b_,x,y,h,0,s_)
POND=S.POND; WAT=[(0xFD0CD,-12.2,10.5,-.07,.53),(0xFD0CB,POND[0],POND[1],G+PWZ,1.5)]
for b_,x,y,h,s_ in WAT: ref(b_,x,y,h,0,s_)
hp=math.pi/2; SITX=[(0xC4EFD,-13.42,10.5,-.60,hp),(0xC4EFD,-12.2,11.78,-.60,2*hp),(0xC4EFD,12.5-.95,11.3+.70,G+3.19,2*hp),(0xC4EFD,-2.75,-2.55,.04,3*hp),(0xC4EFD,-2.75,-1.55,.04,3*hp),(0x37DDA,1.75-1.65,7.45+1.42,.115,0)]
for b_,x,y,h,f_ in SITX: ref(b_,x,y,h,face=f_)
ref(fdoor,0,-7.05,0,0,1.16)
# trees: the ones in the way step aside, the ones on reshaped ground follow it, new ones close the gap
for (r,x,y,big,moved,inc) in S.GONE+[k for k in S.KEEP if k[4] and k[5]]:
    assert r[0]=='skyrim.esm'; go=(r,x,y,big,moved,inc) in S.GONE; q=list(r[3]); q[2]+=0 if go else S.ground(q[0],q[1])-S.orig(q[0],q[1]); assert int(r[2][2],16)<0x1000000
    base=int(r[2][2],16); base=base if base>=0x800 else 0x5C06E   # numbers this low are another mod's own trees standing in for Skyrim's
    refs.append(rec(b'REFR',int(r[1],16),sub(b'NAME',p('<I',base))+(sub(b'XSCL',p('<f',r[4])) if abs(r[4]-1)>1e-4 else b'')+sub(b'DATA',p('<6f',*q)),0x800 if go else 0))
for x,y,b_,s_,a in S.NEWT+S.BUSH: ref(b_,x,y,S.gm(x,y)+S.SINK[b_]*s_/U,a,round(s_,2))
# ground
def land():
    H=S.NEW; L=S.D['LAND']; out=b''; q=0; ch=H!=S.ORIG
    while q<len(L):
        t,n=L[q:q+4],struct.unpack_from('<H',L,q+4)[0]; d=L[q+6:q+6+n]; q+=6+n
        if t==b'VHGT':
            h=(H/8).round().astype(int); off,=struct.unpack_from('<f',d); base=h[0][0]; b=bytearray()
            for j in range(33):
                for i in range(33): v=h[j][i]-(h[j][i-1] if i else h[j-1][0] if j else base); assert -128<=v<128; b+=p('<b',v)
            d=p('<f',base)+bytes(b)+d[1093:]
        if t==b'VNML':
            b=bytearray(d)
            for j in range(1,32):
                for i in range(1,32):
                    if ch[j-1:j+2,i-1:i+2].any(): v=np.array((H[j,i-1]-H[j,i+1],H[j-1,i]-H[j+1,i],256.)); v/=np.linalg.norm(v); b[(j*33+i)*3:(j*33+i)*3+3]=p('<3b',*[round(c*127) for c in v])
            d=bytes(b)
        if t==b'VCLR':
            b=bytearray(d)
            for j in range(33):
                for i in range(33):
                    if ch[j,i]: b[(j*33+i)*3:(j*33+i)*3+3]=b'\xff\xff\xff'
            d=bytes(b)
        out+=sub(t,d)
    return rec(b'LAND',FLAND,out)
# walking maps
CC={**SC,**{'%s %d'%(g,i):[(m,turn(P,q,a)) for m,P in FSOLID[g]] for i,(g,q,a) in enumerate(ALLP) if g in FSOLID}}
NV,NT,NL,ext,cov,cover,fl,_,_=nav.outside(CC); bq,ba=[(q,a) for g,q,a in PLACE if g=='bookcase'][0]; dq,da=UPLACE[0][1:]; assert UPLACE[0][0]=='secret_door'
near=lambda V,T,x,y:nav.find(V,T,x,y); inside_=[t for t in range(len(NT)) if all(Z0-30<NV[i][2]<Z0+30 for i in NT[t])]; t1=[t for t in inside_ if nav.find(NV,[NT[t]],OX+(bq[0]-1.0)*U,OY+bq[1]*U)==0][0]
NAVX=nav.pack(NV,NT,p('<Ihh',TAM,S.CY,S.CX),NL,ext,cov,cover,[(t1,d_out)],fl); HV,HT=nav.hideout(); t2=nav.find(HV,HT,dq[0]*U,(dq[1]+.75)*U); assert t2 is not None; NAVH=nav.pack(HV,HT,p('<II',0,hide),doors=[(t2,d_in)])
pickle.dump((NV,NT,HV,HT,t1,t2),open('nav.pkl','wb')); print('walking maps',len(NT),len(HT),'islands',nav.pieces(NT)[:4],nav.pieces(HT)); assert len(NV)<32767
oi=bytes.fromhex('413b100000000000264a8f463b2ba447474b25c60000000004000000423b1000a38b0600373b1000403b10000000000000000000003ca0e9a53c00000014000400'); k=24+4+16+4; assert oi[k:k+5]==bytes(5); doorn=lambda r:p('<III',1,0xE48B73F3,r)
c_=np.array(HV).mean(0); navi=sub(b'NVER',p('<I',12))+sub(b'NVMI',oi[:k]+doorn(d_out)+oi[k+4:])+sub(b'NVMI',p('<II3ff',hnav,0,*c_,0)+p('<II',0,0)+doorn(d_in)+b'\0'+p('<III',0xA5E9A03C,0,hide)); top+=grp(b'NAVI',0,rec(b'NAVI',0x12FB4,navi))
# the hidden level
def door(f,base,pos,rz,to,at,look): return rec(b'REFR',f,sub(b'NAME',p('<I',base))+sub(b'XTEL',p('<I6fI',to,*at,0,0,look,0))+sub(b'DATA',p('<6f',*pos,0,0,rz)),0x400)
up=door(d_out,st['bookcase'],(OX+bq[0]*U,OY+bq[1]*U,Z0+bq[2]*U),-ba,d_in,(dq[0]*U,(dq[1]+.75)*U,dq[2]*U+2),0.); down_=door(d_in,st['secret_door'],[v*U for v in dq],-da,d_out,(OX+(bq[0]-1.05)*U,OY+bq[1]*U,Z0+bq[2]*U+2),4.712389)
def ur(base,q,a=0,sc=0,face=None): return rec(b'REFR',fid(),sub(b'NAME',p('<I',base))+(sub(b'XSCL',p('<f',sc)) if sc else b'')+sub(b'DATA',p('<6f',*[v*U for v in q],0,0,(-a if face is None else face)%(2*math.pi))))
UL=[(small,(0,-9.2,4.9)),(small,(0,-5.6,2.6)),(warm,(0,1.35,3.15)),(small,(0,-2.4,2.5)),(small,(0,4.9,2.5)),(small,(-7.9,3.1,2.1)),(small,(-7.9,-.6,2.1)),(small,(8.0,-.6,2.1)),(small,(9.65,3.2,1.5))]
for g in UC:   # Skyrim lights a mesh with only a few lamps at once
    lo,hi=np.array(BN[g][:3]),np.array(BN[g][3:]); k=sum(np.linalg.norm(np.clip(np.array(q)*U,lo,hi)-np.array(q)*U)<(SR if b_==small else 640) for b_,q in UL); assert k<=7
fq,fa=[(q,a) for g,q,a in UPLACE if g=='forge'][0]; cq,ca=[(q,a) for g,q,a in UPLACE if g=='cask_table'][0]; EXTRA=ur(0x33DA9,turn([(0,-.02,.80)],fq,fa)[0],0,.32)
for s_ in((.85,.1),(-.75,.5)): x,y,_=turn([(*s_,0)],cq,ca)[0]; EXTRA+=ur(0x37DE8,(x,y,.50-34/U),face=math.atan2(cq[0]-x,cq[1]-y))
body=rec(b'NAVM',hnav,sub(b'NVNM',NAVH))+b''.join(ur(st[g],(0,0,0)) for g in UC)+b''.join(ur(st[g],q,a) for g,q,a in UPLACE[1:])+b''.join(ur(b_,q) for b_,q in UL)+EXTRA
xcll=bytes((44,36,30,0,26,22,20,0,20,16,14,0))+p('<2f2i3f',0,6000,0,0,1.,6000,1.)+bytes((44,36,30,0))*6+bytes(4)+p('<f',1.)+bytes((20,16,14,0))+p('<3fI',1.,3000,4500,0); assert len(xcll)==92
n_=hide&0xFFFFFF; top+=grp(b'CELL',0,grp(n_%10,2,grp(n_//10%10,3,rec(b'CELL',hide,sub(b'EDID',z('HearthHoldHideout'))+sub(b'FULL',z('The Hideout'))+sub(b'DATA',p('<H',1))+sub(b'XCLL',xcll)+sub(b'LTMP',p('<I',0)))+grp(hide,6,grp(hide,8,down_)+grp(hide,9,body)))))
for i in range(400):   # the snow must stay below the bath floor
    a,q=i*2.39996,1.5*math.sqrt(i/400); assert S.gm(-12.2+q*math.cos(a),10.5+q*1.03*math.sin(a))<-1.2,'snow in the bath'
# map marker, known from the start; fast travel lands you just inside the gate, facing the door
ax,ay=0.,-15.2; pers=up+rec(b'REFR',arrive,sub(b'EDID',z('HHCabinArrive'))+sub(b'NAME',p('<I',0x34))+sub(b'DATA',p('<6f',OX+ax*U,OY+ay*U,S.P+4,0,0,0)),0x400)+rec(b'REFR',mark,sub(b'EDID',z('HHCabinMapMarker'))+sub(b'NAME',p('<I',0x10))+sub(b'XMRK',b'')+sub(b'FNAM',bytes([3]))+sub(b'FULL',z('Hearth & Hold'))+sub(b'TNAM',p('<H',2))+sub(b'XLKR',p('<II',0,arrive))+sub(b'DATA',p('<6f',OX,OY,Z0,0,0,0)),0x400)
# Skyrim's own world entry and its shared cell, unchanged, so the new things have somewhere to hang
hx=bytes.fromhex; w=rec(b'WRLD',TAM,sub(b'EDID',z('Tamriel'))+sub(b'FULL',z('Skyrim'))+sub(b'CNAM',hx('12080000'))+sub(b'NAM2',hx('18000000'))+sub(b'NAM3',hx('18000000'))+sub(b'NAM4',hx('00c05ac6'))+sub(b'DNAM',hx('00f0d2c600c05ac6'))+sub(b'MNAM',hx('0000000000000000e2ff0f002800d8ff0050434700409c4700004842'))+sub(b'ONAM',hx('0000803f000000000000000000000000'))+sub(b'NAMA',hx('0000803f'))+sub(b'DATA',b'\0')+sub(b'NAM0',hx('000064c800002cc8'))+sub(b'NAM9',hx('0000784800004c48'))+sub(b'ZNAM',hx('72ba0100'))+sub(b'TNAM',hx('446174615c54657874757265735c4c616e6473636170655c4d6f756e7461696e735c4d6f756e7461696e536c616230322e64647300'))+sub(b'UNAM',hx('446174615c54657874757265735c4c616e6473636170655c4d6f756e7461696e735c4d6f756e7461696e536c616230325f4e2e64647300')))
pc=rec(b'CELL',PCELL,sub(b'DATA',hx('0200'))+sub(b'XCLC',hx('000000000000000000170000'))+sub(b'LTMP',bytes(4))+sub(b'XCLW',hx('000000cf')),0x400)+grp(PCELL,6,grp(PCELL,8,pers))
fc=rec(b'CELL',FCELL,bytes.fromhex(S.D['cell'][2]))+grp(FCELL,6,grp(FCELL,9,land()+rec(b'NAVM',FNAV,sub(b'NVNM',NAVX))+b''.join(refs)))
top+=grp(b'WRLD',0,w+grp(TAM,1,pc+grp(p('<hh',S.CY>>5,S.CX>>5),4,grp(p('<hh',S.CY>>3,S.CX>>3),5,fc))))
hd=sub(b'HEDR',p('<fiI',1.7,cnt,nid[0]))+sub(b'CNAM',z('Nyx'))+sub(b'SNAM',z('Hearth & Hold: the cabin in the pines near Dawnstar.'))+sub(b'MAST',z('Skyrim.esm'))+sub(b'DATA',bytes(8))
open('out/HearthHoldCabin.esp','wb').write(b'TES4'+p('<IIIIHH',len(hd),0,0,0,44,0)+hd+top); print('plugin',len(top)//1024,'KB',cnt,'records, next id %X'%nid[0],'refs',len(refs))
# textures that Skyrim now provides are not shipped
from nif import VT
for m in VT:
    for e in('.dds','_n.dds'): f='out/textures/hearthhold/cabin/'+m+e; os.path.exists(f) and os.remove(f)
