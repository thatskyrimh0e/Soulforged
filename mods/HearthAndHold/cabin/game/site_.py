# Where the home stands: cell (4,20) of Skyrim's own world, in the pines south of Dawnstar. Levels the ground, digs the pond, picks which trees go and where new ones grow.
import pickle,math,random,numpy as np
from shapely.geometry import Polygon,Point,box as sbox
from place import PLACE,PX,PY,er,bowl,PWZ,SHORE
U=87.5; CX,CY=4,20; BX,BY=CX*4096,CY*4096; LX,LY=1920.,1836.; OX,OY=BX+LX,BY+LY; G=-.45
D=pickle.load(open('../land/land.pkl','rb')); HH=D['H']; ORIG=HH[CX,CY]
YARD=[(-19.3,-18.3),(21.4,-18.3),(21.4,17.0),(-15.9,17.0),(-15.9,-3.2),(-19.3,-5.2)]   # the wall runs here
Y_=Polygon(YARD); FLAT=Y_.buffer(.7)
WALL=[('gate_left',(-1.6,-18.3,G),2.4),('gate_right',(1.6,-18.3,G),-2.4)]+[(g,(s*2.08,-18.3,G+z),0) for s in(-1,1) for g,z in(('gate_pillar',0),('gate_lantern',2.4))]
for (x0,y0),(x1,y1) in [((-19.3,-18.3),(-2.5,-18.3)),((2.5,-18.3),(21.4,-18.3))]+list(zip(YARD[1:],YARD[2:]+YARD[:1])):
    L_=math.hypot(x1-x0,y1-y0); k_=math.ceil(L_/3.4); WALL+=[('yard_wall',(x0+(x1-x0)*(i+.5)/k_,y0+(y1-y0)*(i+.5)/k_,G),math.atan2(y1-y0,x1-x0)) for i in range(k_)]
P=round(float(np.median([ORIG[j,i] for j in range(33) for i in range(33) if FLAT.contains(Point((i*128-LX)/U,(j*128-LY)/U))]))/8)*8-48; Z0=P-G*U   # ground and floor height in the world
POND=[q for g,q,a in PLACE if g=='frozen_pond'][0]
def smooth(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def _h(i,j):
    x,y=(i*128-LX)/U,(j*128-LY)/U
    if abs(x+12.435)<.8 and abs(y-10.47)<.8: return Z0-4*U   # hollow under the sunken bath
    d=FLAT.distance(Point(x,y))*U
    if d>0:
        e=min(i,32-i,j,32-j)*128; t=min(1,d/min(820,d+e)) if d+e else 1; return P*(1-t)+ORIG[j,i]*t
    px,py=x-POND[0],y-POND[1]; a=math.atan2(py,px); r=math.hypot(px,py); rim=math.hypot(PX*er(a)*math.cos(math.atan2(py/PY,px/PX)),PY*er(a)*math.sin(math.atan2(py/PY,px/PX)))
    if r<rim*1.05+1.55:   # stay under the stony bowl everywhere this corner can reach
        lo=0
        for dx in np.linspace(-1.47,1.47,9):
            for dy in np.linspace(-1.47,1.47,9):
                qx,qy=px+dx,py+dy; k=math.atan2(qy/PY,qx/PX); q=math.hypot(qx/PX,qy/PY)/er(k)
                if q<1.05: lo=min(lo,bowl(q))
        if lo<0: return P+(lo-.35)*U
    return P
NEW=np.array([[round(_h(i,j)/8)*8 if 0<i<32 and 0<j<32 else ORIG[j,i] for i in range(33)] for j in range(33)],float)
def ground(wx,wy):   # height of the finished ground, world units in and out; Skyrim cuts each square along alternating diagonals, so take the higher of the two
    i,j=(wx-BX)/128,(wy-BY)/128
    if not(0<=i<=32 and 0<=j<=32):
        k=(math.floor(wx/4096),math.floor(wy/4096)); H=HH.get(k); i,j=(wx-k[0]*4096)/128,(wy-k[1]*4096)/128
        if H is None: return None
    else: H=NEW
    a,b=min(31,int(i)),min(31,int(j)); u,v=i-a,j-b; h=H[b:b+2,a:a+2]
    w1=h[0,0]+u*(h[0,1]-h[0,0])+v*(h[1,1]-h[0,1]) if u>v else h[0,0]+v*(h[1,0]-h[0,0])+u*(h[1,1]-h[1,0]); w2=h[0,0]+u*(h[0,1]-h[0,0])+v*(h[1,0]-h[0,0]) if u+v<1 else h[1,1]+(1-u)*(h[1,0]-h[1,1])+(1-v)*(h[0,1]-h[1,1]); return max(w1,w2)
gm=lambda x,y:(ground(OX+x*U,OY+y*U)-Z0)/U   # same, in cabin metres measured from the floor
# trees: how deep Skyrim sinks each kind, which ones stand in the way, where new ones go
def orig(wx,wy):
    k=(math.floor(wx/4096),math.floor(wy/4096)); H=HH.get(k)
    if H is None: return None
    i,j=(wx-k[0]*4096)/128,(wy-k[1]*4096)/128; a,b=min(31,int(i)),min(31,int(j)); u,v=i-a,j-b; return (H[b,a]*(1-u)+H[b,a+1]*u)*(1-v)+(H[b+1,a]*(1-u)+H[b+1,a+1]*u)*v
SINK={}
for r in D['refs']:
    if r[2][0]=='TREE' and orig(*r[3][:2]) is not None: SINK.setdefault(int(r[2][2],16),[]).append((r[3][2]-orig(*r[3][:2]))/r[4])
SINK={k:float(np.median(v)) for k,v in SINK.items()}
SINK.setdefault(0x5C072,-86.)
GONE=[]; KEEP=[]
for r in D['refs']:
    x,y=(r[3][0]-OX)/U,(r[3][1]-OY)/U; inc=math.floor(r[3][0]/4096)==CX and math.floor(r[3][1]/4096)==CY; big=r[2][1].startswith('TreePine') and 'Shrub' not in r[2][1]
    if r[2][0] in('TREE','STAT') and r[2][1]!='XMarker':
        d=Y_.distance(Point(x,y)); moved=abs((ground(*r[3][:2]) or 0)-(orig(*r[3][:2]) or 0))>20
        (GONE if d<(1.6 if big else .8) or r[2][1]=='RockCliff03Snow' and d<6 else KEEP).append((r,x,y,big,moved,inc))
rnd=random.Random(41); NEWT=[]; kinds=[0x5C072,0x5C071,0x5C070,0x5C06F,0x5C06E]   # Skyrim's own snowy pines, so tree mods dress them
solidb=[Polygon([(-7.6,-12.6),(6.9,-12.6),(6.9,11.5),(-1.6,11.5),(-1.6,13.5),(-14.9,13.5),(-14.9,-1.6),(-7.6,-1.6)]),sbox(7,-10,21,3.8),sbox(10,3.5,15,13.8),sbox(-9,-18.3,9,-10),Point(POND[0],POND[1]).buffer(5.6),Point(-4.9,-15.4).buffer(4),sbox(-1.3,13,3.7,17)]
def okay(x,y,gap,away=3.9):
    wx,wy=OX+x*U,OY+y*U
    if not(BX+60<wx<BX+4036 and BY+60<wy<BY+4036) or abs(Y_.exterior.distance(Point(x,y)))<1.5 or min(s.distance(Point(x,y)) for s in solidb)<away or abs(x)<3.2 and y<-16: return False
    return all(math.hypot(x-t[0],y-t[1])>gap for t in NEWT) and all(math.hypot(x-k[1],y-k[2])>(gap if k[3] else 1.) for k in KEEP)
for tries in range(6000):
    if len(NEWT)>=34: break
    x,y=rnd.uniform(-22,25),rnd.uniform(-21,26)
    if okay(x,y,3.6): NEWT.append((x,y,rnd.choice(kinds),rnd.uniform(.72,1.12),rnd.uniform(0,6.28)))
BUSH=[]
for tries in range(900):
    if len(BUSH)>=22: break
    x,y=rnd.uniform(-22,25),rnd.uniform(-21,26)
    if okay(x,y,1.5,2.): BUSH.append((x,y,rnd.choice([0x9DAA2,0x9DAA1,0xABD65]),rnd.uniform(.8,1.1),rnd.uniform(0,6.28)))
if __name__=='__main__':
    print('ground',P,'floor',Z0,'spot',OX,OY); A=abs(NEW-ORIG); print('most moved',A.max(),'edges kept',max(A[0].max(),A[32].max(),A[:,0].max(),A[:,32].max())); sl=max(abs(np.diff(NEW,axis=a)[m]).max() for a,m in((0,slice(None)),)); print('steepest step per 128',sl)
    print(((NEW[::-2,::2]-P)/10).round().astype(int)); print('gone',[(k[0][2][1],round(k[1],1),round(k[2],1),k[5]) for k in GONE]); print('kept but ground moved',[(k[0][2][1],round(k[1]),round(k[2])) for k in KEEP if k[4]]); print('new trees',len(NEWT),'inside wall',sum(Y_.contains(Point(t[0],t[1])) for t in NEWT),'bushes',len(BUSH)); print({hex(k):round(v) for k,v in SINK.items()})
