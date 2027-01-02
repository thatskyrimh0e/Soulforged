# meshes + plugin
import pickle,os,struct,math,numpy as np,sys
from nif import write,U; from solid import C; from place import PLACE,FSOLID; from solid2 import UC,UPLACE,UF
M=pickle.load(open('meshes.pkl','rb')); FU=pickle.load(open('furn.pkl','rb')); UN=pickle.load(open('under.pkl','rb')); UN.update(pickle.load(open('yard.pkl','rb'))); SHELL=set(M); M={**M,**FU,**UN}; C={**C,**FSOLID,**UC,**UF}; D='out/meshes/hearthhold/cabin/'; os.makedirs(D,exist_ok=True); os.makedirs('chk',exist_ok=True); BN={}
assert not set(C)-set(M),set(C)-set(M)
for g,L in M.items():
    n=write(D+g+'.nif','HH_'+g,L,C.get(g)); C.get(g) and write('chk/'+g+'.nif','HH_'+g,L,C[g],False); A=np.concatenate([x[1][:,:3] for x in L])*U; BN[g]=[math.floor(v) for v in A.min(0)]+[math.ceil(v) for v in A.max(0)]; print(g,n//1024,'KB',len(C.get(g,[])),'solids')
p=struct.pack; cnt=0; ME=0x01000000; nid=[0x800]
sub=lambda t,d:t+p('<H',len(d))+d; z=lambda s:s.encode()+b'\0'
def fid(): nid[0]+=1; return ME|nid[0]-1
def rec(t,f,b,fl=0):
    global cnt; cnt+=1; return t+p('<IIIIHH',len(b),fl,f,0,44,0)+b
def grp(lab,ty,b):
    global cnt; cnt+=1; return b'GRUP'+p('<I4siHHI',len(b)+24,lab if isinstance(lab,bytes) else p('<I',lab),ty,0,0,0)+b
OX,OY=2048.,3500.; GZ=.45*U   # cabin origin; ground is this far under the floor
txst,ltex,warm,cool,world,pcell,small,hide,d_in,d_out=[fid() for _ in range(10)]; SR=380
top=grp(b'TXST',0,rec(b'TXST',txst,sub(b'EDID',z('HHCabinSnowTex'))+sub(b'OBND',bytes(12))+sub(b'TX00',z('hearthhold\\cabin\\snow.dds'))+sub(b'TX01',z('hearthhold\\cabin\\snow_n.dds'))+sub(b'DNAM',p('<H',0))))
top+=grp(b'LTEX',0,rec(b'LTEX',ltex,sub(b'EDID',z('HHCabinSnow'))+sub(b'TNAM',p('<I',txst))+sub(b'HNAM',bytes([30,30]))+sub(b'SNAM',bytes([30]))))
st={g:fid() for g in M}; MOVE={'bath_water','bath_steam'}; DOORS={'bookcase':'Bookcase','secret_door':'Hidden Door'}; top+=grp(b'DOOR',0,b''.join(rec(b'DOOR',st[g],sub(b'EDID',z('HHCabin_'+g))+sub(b'OBND',p('<6h',*BN[g]))+sub(b'FULL',z(DOORS[g]))+sub(b'MODL',z('hearthhold\\cabin\\'+g+'.nif'))+sub(b'FNAM',bytes(1))) for g in sorted(DOORS))); top+=grp(b'STAT',0,b''.join(rec(b'STAT',st[g],sub(b'EDID',z('HHCabin_'+g))+sub(b'OBND',p('<6h',*BN[g]))+sub(b'MODL',z('hearthhold\\cabin\\'+g+'.nif'))+sub(b'DNAM',p('<fI',90,0))) for g in M if g not in MOVE and g not in DOORS))
top+=grp(b'MSTT',0,b''.join(rec(b'MSTT',st[g],sub(b'EDID',z('HHCabin_'+g))+sub(b'OBND',p('<6h',*BN[g]))+sub(b'MODL',z('hearthhold\\cabin\\'+g+'.nif'))+sub(b'DATA',bytes(1))) for g in sorted(MOVE)))
lig=lambda f,n,rad,col,fade:rec(b'LIGH',f,sub(b'EDID',z(n))+sub(b'OBND',bytes(12))+sub(b'DATA',p('<iI4BI6fIf',-1,rad,*col,0,0,1.0,90.,1.,0,0,0,0)[:48].ljust(48,b'\0'))+sub(b'FNAM',p('<f',fade)))
top+=grp(b'LIGH',0,lig(warm,'HHCabinWarm',640,(255,176,104,0),1.35)+lig(cool,'HHCabinSoft',520,(255,196,140,0),1.0)+lig(small,'HHCabinSmall',SR,(255,178,108,0),1.3))
R=2; cells={}
def ref(base,x,y,zz,rz=0,extra=b''): cells.setdefault((math.floor(x/4096),math.floor(y/4096)),[]).append(rec(b'REFR',fid(),sub(b'NAME',p('<I',base))+extra+sub(b'DATA',p('<6f',x,y,zz,0,0,rz))))
for g in M: g in SHELL and ref(st[g],OX,OY,0)
for g,q,a in PLACE: g!='bookcase' and ref(st[g],OX+q[0]*U,OY+q[1]*U,q[2]*U,-a)
for b_,x,y,h in((warm,-3.6,-2.05,1.5),(warm,0,-2.5,4.6),(warm,-1.3,4.0,2.2),(warm,3.2,5.75,.95),(cool,0,4.3,5.6),(warm,-8.2,10.1,2.0),(cool,-4.2,10.3,2.2),(warm,-12.2,10.3,2.3),(cool,0,-9,2.6),(warm,-4.9,-15.4,.7),(cool,3.3,-5.3,1.7),(warm,-11.2,.8,2.3),(small,-11.2,3.6,2.3),(warm,1.6,10.2,1.7),(cool,-13.6,-7.6,1.0),(cool,-13.6,-13.6,1.0),(cool,-9.6,-10.6,1.0),(small,12.5,12.2,3.7),(small,-4.5,19.9,.9),(small,2.3,4.7,4.0)): ref(b_,OX+x*U,OY+y*U,h*U)
ref(0x32,OX,OY-14.5*U,-GZ+4)   # where "coc" drops you: on the snow facing the door
def height(x,y):   # flat by the house, rolling snow further off
    if abs((x-OX)/U+12.435)<.8 and abs((y-OY)/U-10.47)<.8: return -4*U   # hollow under the sunken bath
    d=max(0,math.hypot(x-OX,y-OY)-2300); return -GZ+min(1,d/5000)**2*(700+260*math.sin(x/1300+1)*math.cos(y/1700)+150*math.sin(y/800+x/2100))
def land(cx,cy):
    q=[[round(height(cx*4096+i*128,cy*4096+j*128)/8) for i in range(33)] for j in range(33)]; off=q[0][0]; b=bytearray(); nb=bytearray()
    for j in range(33):
        for i in range(33):
            d=q[j][i]-(q[j][i-1] if i else (q[j-1][0] if j else off)); assert -128<=d<128; b+=p('<b',d)
            X,Y=cx*4096+i*128,cy*4096+j*128; n=np.array((height(X-128,Y)-height(X+128,Y),height(X,Y-128)-height(X,Y+128),256.)); n/=np.linalg.norm(n); nb+=p('<3b',*[round(v*127) for v in n])
    return rec(b'LAND',fid(),sub(b'DATA',p('<I',5))+sub(b'VNML',bytes(nb))+sub(b'VHGT',p('<f',off)+bytes(b)+bytes(3))+b''.join(sub(b'BTXT',p('<IBBh',ltex,k,0,-1)) for k in range(4)))
blk={}
# the hidden level: an indoor cell; the bookcase upstairs and the plank door down there lead to each other
bq,ba=[(q,a) for g,q,a in PLACE if g=='bookcase'][0]; dq,da=UPLACE[0][1:]; assert UPLACE[0][0]=='secret_door'
def door(f,base,pos,rz,to,at,look): return rec(b'REFR',f,sub(b'NAME',p('<I',base))+sub(b'XTEL',p('<I6fI',to,*at,0,0,look,0))+sub(b'DATA',p('<6f',*pos,0,0,rz)),0x400)
up=door(d_out,st['bookcase'],(OX+bq[0]*U,OY+bq[1]*U,bq[2]*U),-ba,d_in,(dq[0]*U,(dq[1]+.75)*U,dq[2]*U+2),0.); down_=door(d_in,st['secret_door'],[v*U for v in dq],-da,d_out,(OX+(bq[0]-1.05)*U,OY+bq[1]*U,bq[2]*U+2),4.712389)
ur=lambda base,q,a=0:rec(b'REFR',fid(),sub(b'NAME',p('<I',base))+sub(b'DATA',p('<6f',*[v*U for v in q],0,0,-a)))
UL=[(small,(0,-9.2,4.9)),(small,(0,-5.6,2.6)),(warm,(0,1.35,3.15)),(small,(0,-2.4,2.5)),(small,(0,4.9,2.5)),(small,(-7.9,3.1,2.1)),(small,(-7.9,-.6,2.1)),(small,(8.0,-.6,2.1)),(small,(9.65,3.2,1.5))]
for g in UC:   # Skyrim lights a mesh with only a few lamps at once
    lo,hi=np.array(BN[g][:3]),np.array(BN[g][3:]); k=sum(np.linalg.norm(np.clip(np.array(q)*U,lo,hi)-np.array(q)*U)<(SR if b_==small else 640) for b_,q in UL); print('lamps on',g,k); assert k<=7
body=b''.join(ur(st[g],(0,0,0)) for g in UC)+b''.join(ur(st[g],q,a) for g,q,a in UPLACE[1:])+b''.join(ur(b_,q) for b_,q in UL)
xcll=bytes((44,36,30,0,26,22,20,0,20,16,14,0))+p('<2f2i3f',0,6000,0,0,1.,6000,1.)+bytes((44,36,30,0))*6+bytes(4)+p('<f',1.)+bytes((20,16,14,0))+p('<3fI',1.,3000,4500,0); assert len(xcll)==92
n_=hide&0xFFFFFF; top+=grp(b'CELL',0,grp(n_%10,2,grp(n_//10%10,3,rec(b'CELL',hide,sub(b'EDID',z('HearthHoldHideout'))+sub(b'FULL',z('The Hideout'))+sub(b'DATA',p('<H',1))+sub(b'XCLL',xcll)+sub(b'LTMP',p('<I',0)))+grp(hide,6,grp(hide,8,down_)+grp(hide,9,body)))))
for i in range(400):   # the snow must stay below the bath floor, and level outside the walls
    a,q=i*2.39996,1.5*math.sqrt(i/400); X,Y=OX+(-12.2+q*math.cos(a))*U,OY+(10.5+q*1.03*math.sin(a))*U; i0,j0=X//128,Y//128; u,v=X/128-i0,Y/128-j0; h=[[height((i0+m)*128,(j0+n)*128) for m in(0,1)] for n in(0,1)]
    w1=h[0][0]+u*(h[0][1]-h[0][0])+v*(h[1][1]-h[0][1]) if u>v else h[0][0]+v*(h[1][0]-h[0][0])+u*(h[1][1]-h[1][0]); w2=h[0][0]+u*(h[0][1]-h[0][0])+v*(h[1][0]-h[0][0]) if u+v<1 else h[1][1]+(1-u)*(h[1][0]-h[1][1])+(1-v)*(h[0][1]-h[1][1]); assert max(w1,w2)<-1.25*U,(X,Y,w1/U,w2/U)
print('snow stays under the bath floor')
for cx in range(-R,R+1):
    for cy in range(-R,R+1):
        c=fid(); nm='HearthHoldCabin' if (cx,cy)==(0,0) else 'HearthHoldSnow%d%d'%(cx+R,cy+R)
        body=land(cx,cy)+b''.join(cells.pop((cx,cy),[])); blk.setdefault((cy>>5,cx>>5),{}).setdefault((cy>>3,cx>>3),[]).append(rec(b'CELL',c,sub(b'EDID',z(nm))+sub(b'DATA',p('<H',0))+sub(b'XCLC',p('<iiI',cx,cy,0))+sub(b'LTMP',p('<I',0))+sub(b'XCLW',p('<I',0x7F7FFFFF)))+grp(c,6,grp(c,9,body)))
assert not cells
ex=b''.join(grp(p('<hh',*k),4,b''.join(grp(p('<hh',*s),5,b''.join(v)) for s,v in sorted(d.items()))) for k,d in sorted(blk.items()))
# map marker: shown on Skyrim's own map (like Fort Dawnguard), known from the start, lands you on the snow facing the door
MAPX,MAPY,MAPZ=30720.,96256.,-11200.; arrive,mark=fid(),fid()   # a stand-in spot south of Dawnstar until the real one is picked
mk=rec(b'REFR',arrive,sub(b'EDID',z('HHCabinArrive'))+sub(b'NAME',p('<I',0x34))+sub(b'DATA',p('<6f',OX,OY-14.5*U,-GZ+4,0,0,0)),0x400)+rec(b'REFR',mark,sub(b'EDID',z('HHCabinMapMarker'))+sub(b'NAME',p('<I',0x10))+sub(b'XMRK',b'')+sub(b'FNAM',bytes([3]))+sub(b'FULL',z('Hearth & Hold'))+sub(b'TNAM',p('<H',2))+sub(b'XLKR',p('<II',0,arrive))+sub(b'DATA',p('<6f',OX,OY,0,0,0,0)),0x400)
pers=rec(b'CELL',pcell,sub(b'DATA',p('<H',0))+sub(b'XCLC',p('<iiI',0,0,0))+sub(b'LTMP',p('<I',0))+sub(b'XCLW',p('<I',0x7F7FFFFF)),0x400)+grp(pcell,6,grp(pcell,8,up+mk))
e=(R+1)*4096.; lo=-R*4096.
w=rec(b'WRLD',world,sub(b'EDID',z('HearthHoldWorld'))+sub(b'FULL',z('Hearth & Hold'))+sub(b'WNAM',p('<I',0x3C))+sub(b'PNAM',p('<H',0x14))+sub(b'NAM2',p('<I',0x18))+sub(b'NAM3',p('<I',0x18))+sub(b'NAM4',p('<f',-14000))+sub(b'DNAM',p('<ff',-2048,-14000))+sub(b'ONAM',p('<4f',1,MAPX-OX,MAPY-OY,MAPZ))+sub(b'NAMA',p('<f',1))+sub(b'DATA',bytes([1]))+sub(b'NAM0',p('<ff',lo,lo))+sub(b'NAM9',p('<ff',e,e)))
top+=grp(b'WRLD',0,w+grp(world,1,pers+ex))
hd=sub(b'HEDR',p('<fiI',1.7,cnt,nid[0]))+sub(b'CNAM',z('Nyx'))+sub(b'SNAM',z('Hearth & Hold: test build of the cabin and hideout.'))+sub(b'MAST',z('Skyrim.esm'))+sub(b'DATA',bytes(8))
open('out/HearthHoldCabin.esp','wb').write(b'TES4'+p('<IIIIHH',len(hd),0,0,0,44,0)+hd+top); print('plugin',len(top)//1024,'KB',cnt,'records, next id %X'%nid[0])
