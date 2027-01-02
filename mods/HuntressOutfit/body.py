# The wearer's own outline (built body), as rings. T(z,a) torso, L(z,a,side) leg, FT(y,a,side) foot, HI(x,phi) hips front-to-back. +y front, +x wearer's right. WT=1 full weight, 0 light.
import numpy as np,math,os,pickle,lzma,base64,struct,json
WT=os.environ.get('WT','1'); HERE='/tmp/claude-0/s/503229826603/scratchpad/outfit/'; Z=pickle.load(open(HERE+'nyx.pkl','rb')); R=Z['R'+WT].copy(); an=np.arange(64)*math.pi/32
if not os.path.exists(HERE+'hips.pkl'):
    b=None
    def w(o):
        global b
        if isinstance(o,str):
            for l in o.split('\n'):
                if l.startswith('HIPS {Wp48S'): b=l[5:].strip()
        elif isinstance(o,dict): [w(v) for v in o.values()]
        elif isinstance(o,list): [w(v) for v in o]
    for l in open('/root/.claude/projects/-home-user-Soulforged/21fafe53-b571-5af3-86a4-6f59aae60bbd.jsonl'):
        if 'HIPS {Wp48S' in l: w(json.loads(l))
    d=lzma.decompress(base64.b85decode(b)); f=np.array(struct.unpack_from('<%dh'%(2*17*64),d)).reshape(2,17,64)/200; pickle.dump(dict(H1=f[0],H0=f[1],W=np.frombuffer(d[2*2*17*64:],np.uint8).reshape(17,16,4,2)),open(HERE+'hips.pkl','wb'))
Hp=pickle.load(open(HERE+'hips.pkl','rb')); HN='NPC Pelvis [Pelv];NPC Spine [Spn0];NPC R Thigh [RThg];NPC L Thigh [LThg];NPC R Butt;NPC R Pussy02;NPC R RearThigh;NPC R FrontThigh;NPC Spine1 [Spn1]'.split(';')
def fill(r):   # bridge gaps in a ring
    g=np.where(r>0)[0]
    return r if len(g) in(0,64) else np.interp(np.arange(64),np.r_[g-64,g,g+64],np.r_[r[g],r[g],r[g]])
def taut(r):   # string pulled tight around it
    c=np.cos(an[:,None]-an[None]); h=(r[None]*c).max(1); return np.where(c>.05,h[:,None]/np.maximum(c,.05),1e9).min(0)
LC=R[50:120,:2].copy(); LR=np.array([fill(r) for r in R[50:120,2:]]); TC=R[:50,:2].copy(); TR=np.array([fill(r) for r in R[:50,2:]])
def outline(P,c):   # furthest reach of a point cloud, as a ring
    q=P-c; h=np.array([(q@np.array((math.cos(a),math.sin(a)))).max() for a in an]); C=np.cos(an[:,None]-an[None]); return np.where(C>.05,h[:,None]/np.maximum(C,.05),1e9).min(0)
for k in range(7):   # below the hips the two thighs make the outline
    z=64+k; i=z-6; ok=R[50+i,2:]>0; P=LC[i]+np.c_[R[50+i,2:]*np.cos(an),R[50+i,2:]*np.sin(an)][ok]; P=np.r_[P,P*[-1,1]]; TC[k]=(0,TC[7][1]); TR[k]=outline(P,TC[k])
for k in range(46,50): z=R[k,2:]==0; TR[k][z]=np.minimum(TR[k],TR[45])[z]
def sm(A,s0,s1):
    from scipy.ndimage import gaussian_filter1d as g
    return g(g(A,s0,axis=0,mode='nearest'),s1,axis=1,mode='wrap')
for k in(5,6,7): f=(k-4)/4; LR[k]=LR[4]*(1-f)+LR[8]*f; LC[k]=LC[4]*(1-f)+LC[8]*f   # body and foot meet here and the measurement has a hole: bridge it
TR=sm(TR,.7,.6); LR=sm(LR,.7,.6); TC[:,1]=sm(TC,1,.01)[:,1]; LC=sm(LC,1,.01); TH=np.array([taut(r) for r in TR]); LH=np.array([taut(r) for r in LR]); HX=np.arange(17)*.5+.03; HQ=np.array([fill(r) for r in Hp['H'+WT]]); HR=sm(np.maximum(HQ,sm(HQ,.8,.8)),.45,.45)
fk=[k for k in range(120,180) if (R[k,2:]>0).sum()>30]; FY=np.array([(k-140)/2+.01 for k in fk]); FC=sm(R[fk,:2],1,.01); FR=sm(np.array([outline(np.c_[fill(R[k,2:])*np.cos(an),fill(R[k,2:])*np.sin(an)],np.zeros(2)) for k in fk]),1.0,1.0)
def samp(R,C,z0,z,a,dz=1):
    f=min(max((z-z0)/dz,0),len(R)-1.001); i=int(f); f-=i; t=(a/(math.pi/32))%64; j=int(t); u=t-j; j1=(j+1)%64
    return (R[i][j]*(1-u)+R[i][j1]*u)*(1-f)+(R[i+1][j]*(1-u)+R[i+1][j1]*u)*f,C[i]*(1-f)+C[i+1]*f
def T(z,a,taut=0): r,c=samp(TH if taut else TR,TC,64,z,a); return np.array((c[0]+r*math.cos(a),c[1]+r*math.sin(a),z))
def L(z,a,side=1,taut=0):
    a=a if side>0 else math.pi-a; r,c=samp(LH if taut else LR,LC,6,z,a); return np.array(((c[0]+r*math.cos(a))*side,c[1]+r*math.sin(a),z))
def FT(y,a,side=1,off=0):   # foot slice; a=-90 is up
    a=a if side>0 else math.pi-a; r,c=samp(FR,FC,FY[0],y,-a,.5); r+=off; return np.array(((c[0]+r*math.cos(a))*side,y,c[1]-r*math.sin(a)))
def HI(x,ph,off=0):   # ph: 0 front, -90 below, -180 back
    f=min(max((abs(x)-.03)/.5,0),15.999); i=int(f); f-=i; t=(ph/(math.pi/32))%64; j=int(t); u=t-j; j1=(j+1)%64; r=(HR[i][j]*(1-u)+HR[i][j1]*u)*(1-f)+(HR[i+1][j]*(1-u)+HR[i+1][j1]*u)*f+off; return np.array((x,-3+r*math.cos(ph),72+r*math.sin(ph)))
def nrm(f,z,a,h=.35):
    da=.05; u=f(z,a+da)-f(z,a-da); v=f(z+h,a)-f(z-h,a); n=np.cross(u,v); return n/(np.linalg.norm(n)+1e-9)
NKT={int(k):v for k,v in json.load(open(HERE+'neck.json')).items()}
NKR=np.array([np.interp(np.arange(64)*360/64,np.arange(25)*15,np.r_[r,r[0]]) for r in(np.array([float(v) for v in NKT[z].split()]) for z in sorted(NKT))]); NKR=sm(NKR,.6,1.6); NKC=np.array([(0,-1.8)]*len(NKR))
def NECK(z,a): r,c=samp(NKR,NKC,109,z,a); return np.array((r*math.cos(a),-1.8+r*math.sin(a),z))   # measured from the wearer's own head and body
