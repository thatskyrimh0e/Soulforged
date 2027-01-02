# meshes + plugin
import pickle,os,struct,math,numpy as np,sys
from nif import write,U; from solid import C; from place import PLACE,FSOLID
M=pickle.load(open('meshes.pkl','rb')); FU=pickle.load(open('furn.pkl','rb')); M={**M,**FU}; C={**C,**FSOLID}; D='out/meshes/hearthhold/cabin/'; os.makedirs(D,exist_ok=True); os.makedirs('chk',exist_ok=True); BN={}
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
txst,ltex,warm,cool,world,pcell=[fid() for _ in range(6)]
top=grp(b'TXST',0,rec(b'TXST',txst,sub(b'EDID',z('HHCabinSnowTex'))+sub(b'OBND',bytes(12))+sub(b'TX00',z('hearthhold\\cabin\\snow.dds'))+sub(b'TX01',z('hearthhold\\cabin\\snow_n.dds'))+sub(b'DNAM',p('<H',0))))
top+=grp(b'LTEX',0,rec(b'LTEX',ltex,sub(b'EDID',z('HHCabinSnow'))+sub(b'TNAM',p('<I',txst))+sub(b'HNAM',bytes([30,30]))+sub(b'SNAM',bytes([30]))))
st={g:fid() for g in M}; MOVE={'bath_water','bath_steam'}; top+=grp(b'STAT',0,b''.join(rec(b'STAT',st[g],sub(b'EDID',z('HHCabin_'+g))+sub(b'OBND',p('<6h',*BN[g]))+sub(b'MODL',z('hearthhold\\cabin\\'+g+'.nif'))+sub(b'DNAM',p('<fI',90,0))) for g in M if g not in MOVE))
top+=grp(b'MSTT',0,b''.join(rec(b'MSTT',st[g],sub(b'EDID',z('HHCabin_'+g))+sub(b'OBND',p('<6h',*BN[g]))+sub(b'MODL',z('hearthhold\\cabin\\'+g+'.nif'))+sub(b'DATA',bytes(1))) for g in sorted(MOVE)))
lig=lambda f,n,rad,col,fade:rec(b'LIGH',f,sub(b'EDID',z(n))+sub(b'OBND',bytes(12))+sub(b'DATA',p('<iI4BI6fIf',-1,rad,*col,0,0,1.0,90.,1.,0,0,0,0)[:48].ljust(48,b'\0'))+sub(b'FNAM',p('<f',fade)))
top+=grp(b'LIGH',0,lig(warm,'HHCabinWarm',640,(255,176,104,0),1.35)+lig(cool,'HHCabinSoft',520,(255,196,140,0),1.0))
R=2; cells={}
def ref(base,x,y,zz,rz=0,extra=b''): cells.setdefault((math.floor(x/4096),math.floor(y/4096)),[]).append(rec(b'REFR',fid(),sub(b'NAME',p('<I',base))+extra+sub(b'DATA',p('<6f',x,y,zz,0,0,rz))))
for g in M: g in FU or ref(st[g],OX,OY,0)
for g,q,a in PLACE: ref(st[g],OX+q[0]*U,OY+q[1]*U,q[2]*U,-a)
for b_,x,y,h in((warm,-3.6,-2.05,1.5),(warm,0,-2.5,4.6),(warm,-1.3,4.0,2.2),(warm,3.2,5.75,.95),(cool,0,4.3,5.6),(warm,-8.2,10.1,2.0),(cool,-4.2,10.3,2.2),(warm,-12.2,10.3,2.3),(cool,0,-9,2.6),(warm,-4.9,-15.4,.7),(cool,3.3,-5.3,1.7)): ref(b_,OX+x*U,OY+y*U,h*U)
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
pers=rec(b'CELL',pcell,sub(b'DATA',p('<H',0))+sub(b'XCLC',p('<iiI',0,0,0))+sub(b'LTMP',p('<I',0))+sub(b'XCLW',p('<I',0x7F7FFFFF)),0x400)
e=(R+1)*4096.; lo=-R*4096.
w=rec(b'WRLD',world,sub(b'EDID',z('HearthHoldWorld'))+sub(b'FULL',z('Hearth & Hold'))+sub(b'WNAM',p('<I',0x3C))+sub(b'PNAM',p('<H',0x10))+sub(b'NAM2',p('<I',0x18))+sub(b'NAM3',p('<I',0x18))+sub(b'NAM4',p('<f',-14000))+sub(b'DNAM',p('<ff',-2048,-14000))+sub(b'MNAM',p('<ii4h3f',0,0,-R,R,R,-R,50000,80000,50))+sub(b'ONAM',p('<4f',1,0,0,0))+sub(b'NAMA',p('<f',1))+sub(b'DATA',bytes([1]))+sub(b'NAM0',p('<ff',lo,lo))+sub(b'NAM9',p('<ff',e,e)))
top+=grp(b'WRLD',0,w+grp(world,1,pers+ex))
hd=sub(b'HEDR',p('<fiI',1.7,cnt,nid[0]))+sub(b'CNAM',z('Nyx'))+sub(b'SNAM',z('Hearth & Hold: test build of the cabin, empty.'))+sub(b'MAST',z('Skyrim.esm'))+sub(b'DATA',bytes(8))
open('out/HearthHoldCabin.esp','wb').write(b'TES4'+p('<IIIIHH',len(hd),0,0,0,44,0)+hd+top); print('plugin',len(top)//1024,'KB',cnt,'records, next id %X'%nid[0])
