# Bends the finished outfit: pose.py stand|walk|sit out.pkl
import numpy as np,math,sys,pickle; from chk import load,G; import build as bd
D=math.radians; which,out=sys.argv[1:3]
def rot(ax,a): x,y,z=np.array(ax)/np.linalg.norm(ax); c,s=math.cos(a),math.sin(a); return np.array([[c+x*x*(1-c),x*y*(1-c)-z*s,x*z*(1-c)+y*s],[y*x*(1-c)+z*s,c+y*y*(1-c),y*z*(1-c)-x*s],[z*x*(1-c)-y*s,z*y*(1-c)+x*s,c+z*z*(1-c)]])
TH={'stand':((0,0),(0,0)),'walk':((32,18),(-22,32)),'sit':((84,88),(80,86))}[which]   # thigh forward, knee back: right, left
sk=bd.SKEL; mv={}   # bone -> (turn, shift)
def turn(R,c): return R,c-R@c
def mul(a,b): return a[0]@b[0],a[0]@b[1]+a[1]
I=(np.eye(3),np.zeros(3))
for s,(t,k) in zip('RL',TH):
    hip,kn,an=[sk['NPC %s %s'%(s,n%s)][0] for n in('Thigh [%sThg]','Calf [%sClf]','Foot [%sft ]')]; A=turn(rot((1,0,0),D(t)),hip); B=mul(A,turn(rot((1,0,0),-D(k)),kn)); F=mul(B,turn(rot((1,0,0),D(8 if which=='walk' else 0)),an))
    for n in sk:
        if (' %s '%s) in n or n[:2]==s+' ':
            if 'Thigh' in n: mv[n]=A
            if 'Calf' in n: mv[n]=B
            if 'Foot' in n or 'Toe' in n: mv[n]=F
            if 'Butt' in n: q=turn(rot((1,0,0),D(t*.35)),hip); mv[n]=q
# crude cloth: each chain is a string of beads hanging by gravity and pushed out of the legs
caps=[]
for s in 'RL':
    hip,kn,an=[sk['NPC %s %s'%(s,n%s)][0] for n in('Thigh [%sThg]','Calf [%sClf]','Foot [%sft ]')]; A,B=mv['NPC %s Thigh [%sThg]'%(s,s)],mv['NPC %s Calf [%sClf]'%(s,s)]; f=lambda M,p:M[0]@p+M[1]; off=np.array((.6 if s=='R' else -.6,-.6,-4)); caps+=[(f(A,hip+off),f(A,kn),8.0,5.1),(f(B,kn),f(B,an),5.0,3.4)]
caps.append((np.array((-6.,-3.5,71)),np.array((6.,-3.5,71)),8.6,8.6)); seat=which=='sit'
ch=[['HO Skirt%02d_%d'%(c,k) for k in range(4)] for c in range(16)]+[['HO Feather%d_%d'%(i,k) for k in(0,1)] for i in range(6)]+[['HO Fang_0','HO Fang_1']]
X={n:bd.CUST[n][1].copy() for c in ch for n in c}; V={n:np.zeros(3) for n in X}; L0={(c[i],c[i+1]):np.linalg.norm(X[c[i]]-X[c[i+1]]) for c in ch for i in range(len(c)-1)}; SD={('HO Skirt%02d_%d'%(c,k),'HO Skirt%02d_%d'%((c+1)%16,k)):0 for k in(1,2,3) for c in range(16)}; SD={k:np.linalg.norm(X[k[0]]-X[k[1]]) for k in SD}
for it in range(500):
    for n in X:
        if n.endswith('_0'): continue
        V[n]=V[n]*.90+np.array((0,0,-.045)); X[n]=X[n]+V[n]
    O={n:x.copy() for n,x in X.items()}
    for _ in range(6):
        for (a,b),l in L0.items():
            d=X[b]-X[a]; q=np.linalg.norm(d); e=d*(1-l/q)
            if a.endswith('_0'): X[b]=X[b]-e
            else: X[a]=X[a]+e/2; X[b]=X[b]-e/2
        for (a,b),l in SD.items():
            d=X[b]-X[a]; q=np.linalg.norm(d); m=1.2+.9*int(a[-1]); g=max(0,q-l-m)+min(0,q-l+m); X[a]=X[a]+d/q*g/2; X[b]=X[b]-d/q*g/2
        for n in X:
            if n.endswith('_0'): continue
            for p0,p1,r0,r1 in caps:
                d=p1-p0; u=min(1,max(0,(X[n]-p0)@d/(d@d))); c=p0+d*u; w=X[n]-c; r=r0+(r1-r0)*u+.9; q=np.linalg.norm(w)
                if q<r: X[n]=c+w/q*r
            if seat and X[n][2]<61: X[n][2]=61
    for n in X: V[n]=V[n]+(X[n]-O[n])*.9
for c in ch:
    mv[c[0]]=I
    for a,b in zip(c,c[1:]):
        d0=bd.CUST[b][1]-bd.CUST[a][1]; d1=X[b]-X[a]; d0=d0/np.linalg.norm(d0); d1=d1/np.linalg.norm(d1); ax=np.cross(d0,d1); s=np.linalg.norm(ax); an=math.atan2(s,d0@d1); an=min(an,.25) if 'Feather' in b else an; R=np.eye(3) if s<1e-6 else rot(ax,an); X[b]=X[a]+R@(bd.CUST[b][1]-bd.CUST[a][1]); mv[b]=(R,X[b]-R@bd.CUST[b][1])
P={}
for g in G:
    for x in load('pkg/meshes/huntersoutfit/%s_1.nif'%g)[0]:
        if x['hid']: continue
        q=x['Q']; W=q['w'].astype('f8'); M=np.array([mv.get(b,I)[0] for b in x['bones']]); S=np.array([mv.get(b,I)[1] for b in x['bones']]); pos=np.einsum('vk,vkij,vj->vi',W,M[q['i']],q['p'])+np.einsum('vk,vki->vi',W,S[q['i']]); P[(g,x['nm'][3:])]=(pos,x['F'],q['uv'].astype(float),(q['c'][:,0]/255.)**2.2)
import body as b
def loft(f,zs,k,side=0):
    V=np.array([f(z,i*math.pi/24) for z in zs for i in range(48)]); W=bd.near(k,V,5,side)[0]; pos=np.array([sum(w*(mv.get(n,I)[0]@v+mv.get(n,I)[1]) for n,w in q.items())/sum(q.values()) for v,q in zip(V,W)]); n=48; return pos,[(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for i in range(len(zs)-1) for j in range(n)]
SK=[loft(lambda z,a:b.T(z,a),np.arange(68,112.1,.5),'torso')]+[loft(lambda z,a:b.L(z,a,s),np.arange(8,67,1.),'leg',s) for s in(1,-1)]; pickle.dump((P,SK),open(out,'wb')); print(which,'done; lowest skirt bone',round(min(x[2] for n,x in X.items() if 'Skirt' in n),1))
