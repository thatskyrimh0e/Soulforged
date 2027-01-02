# Reads the finished files from scratch and tests them; then bends the wearer. usage: chk.py [pose out.pkl]
import numpy as np,struct,math,sys,pickle,re,os,xml.etree.ElementTree as ET
U=struct.unpack_from; G={'choker':45,'top':56,'skirt':49,'panties':52,'thigh':53,'boots':37}; bad=[]; ok=lambda c,m:c or bad.append(m)
def read(path):
    d=open(path,'rb').read(); o=d.index(b'\n')+1; nb,bs=U('<II',d,o+9); ok(bs==100,'version'); o+=17
    for _ in range(3): o+=1+d[o]
    nt=U('<H',d,o)[0]; o+=2; T=[]
    for _ in range(nt): n=U('<I',d,o)[0]; T.append(d[o+4:o+4+n].decode()); o+=4+n
    ti=U('<%dH'%nb,d,o); o+=2*nb; sz=U('<%dI'%nb,d,o); o+=4*nb; ns=U('<I',d,o)[0]; o+=8; S=[]
    for _ in range(ns): n=U('<I',d,o)[0]; S.append(d[o+4:o+4+n].decode()); o+=4+n
    o+=4; B=[]
    for i in range(nb): B.append((T[ti[i]],d[o:o+sz[i]])); o+=sz[i]
    ok(o+8==len(d),'length '+path); return B,S
def av(b,S):
    k=U('<I',b,4)[0]; q=8+4*k; t=U('<13f',b,q+8); return S[U('<i',b,0)[0]],U('<%di'%k,b,8),np.array(t[:3]),np.array(t[3:12]).reshape(3,3),q+8+52+4
def load(path):
    B,S=read(path); nodes={}; out=[]
    def walk(i,t,r,par):
        ty,b=B[i]
        if ty=='NiNode':
            nm,ex,lt,lr,q=av(b,S); w,wr=t+r@lt,r@lr; nodes[i]=(nm,w,wr,par); n=U('<I',b,q)[0]; [walk(c,w,wr,nm) for c in U('<%di'%n,b,q+4)]; ok(q+4+4*n+4==len(b),'node size '+nm)
        elif ty=='BSTriShape': shp.append(i)
    shp=[]; walk(0,np.zeros(3),np.eye(3),None); hdt=[S[U('<i',b,4)[0]] for t,b in B if t=='NiStringExtraData']
    for i in shp:
        b=B[i][1]; nm,_,_,_,q=av(b,S); sk,sh,al=U('<3i',b,q+16); s=B[sk][1]; da,pa,ro,n=U('<4i',s,0); bi=U('<%di'%n,s,16); slot=U('<H',s,16+4*n+6)[0]; P=B[pa][1]; _,dz,vs,desc=U('<IIIQ',P,0); nv=dz//vs; col=vs==44; dt=[('p','<3f4'),('bx','<f4'),('uv','<2f2'),('n','u1',3),('by','u1'),('t','u1',3),('bz','u1')]+([('c','u1',4)] if col else [])+[('w','<f2',4),('i','u1',4)]; Q=np.frombuffer(P,np.dtype(dt),nv,20); k=20+dz; a,tc,bc,sc,wv=U('<5H',P,k); ok(a==nv and bc==n and wv==4,'partition '+nm); k+=10; ok(list(U('<%dH'%n,P,k))==list(range(n)),'palette'); k+=2*n+1+2*nv+1; W=np.frombuffer(P,'<f4',nv*4,k).reshape(-1,4); k+=16*nv+1; F=np.frombuffer(P,'<u2',tc*3,k).reshape(-1,3); k+=6*tc+1; I=np.frombuffer(P,'u1',4*nv,k).reshape(-1,4); k+=4*nv+2+8+6*tc; ok(k==len(P),'partition size '+nm)
        ok(np.allclose(W.sum(1),1,atol=.004),'weights '+nm); ok((I==Q['i']).all() and F.max()<nv and np.isfinite(Q['p']).all(),'index '+nm); X=B[da][1]; k=57; bind=[]; ok(X[56]==1,'skin')
        for j in range(n): t=np.array(U('<13f',X,k)); bind.append((t[:9].reshape(3,3),t[9:12])); k+=70+6*U('<H',X,k+68)[0]
        ok(k==len(X),'skin data size '+nm); pos=np.zeros((nv,3))
        for j in range(n):
            nn,w,wr,_=nodes[bi[j]]; q=(Q['p']@bind[j][0].T+bind[j][1])@wr.T+w; pos+=q*(Q['w'].astype('f8')*(Q['i']==j)).sum(1)[:,None]
        e=abs(pos-Q['p']).max(); ok(e<.02,'rest pose %s off by %.3f'%(nm,e)); tx=''
        if sh>=0: y=B[sh][1]; z_=B[U('<i',y,4+12+8+16)[0]][1]; r=[]; kk=4; [(r.append(z_[kk+4:kk+4+U('<I',z_,kk)[0]].decode()),) and None for _ in ()]; 
        if sh>=0:
            for _ in range(9): l=U('<I',z_,kk)[0]; r.append(z_[kk+4:kk+4+l].decode()); kk+=4+l
            [ok(os.path.exists('pkg/'+t.replace('\\','/')) ,'missing picture '+t) for t in r if t and 'cubemaps' not in t]; tx=r[0]
        out.append(dict(nm=nm,Q=Q,F=F,bones=[nodes[x][0] for x in bi],bind=bind,slot=slot,hid=sh<0,tx=tx))
    return out,{v[0]:v[1:] for v in nodes.values()},hdt
if __name__=='__main__':
    for g,sl in G.items():
        a,na,h=load('pkg/meshes/huntersoutfit/%s_1.nif'%g); b,nb,_=load('pkg/meshes/huntersoutfit/%s_0.nif'%g); ok([(x['nm'],len(x['Q']),x['F'].tobytes(),x['bones']) for x in a]==[(x['nm'],len(x['Q']),x['F'].tobytes(),x['bones']) for x in b],'the two weights differ in '+g); ok(all(x['slot']==sl for x in a),'slot '+g); mv=max(np.linalg.norm(x['Q']['p']-y['Q']['p'],axis=1).max() for x,y in zip(a,b)); ok(mv<3.2,'weight step %s %.1f'%(g,mv))
        for f in h:
            r=ET.parse('pkg/'+f.replace('\\','/')).getroot(); bn=[e.get('name') for e in r.iter('bone')]; ok(len(bn)==len(set(bn)),'twice'); mine=[n for n in na if n.startswith('HO ')]; ok(set(mine)<=set(bn),'bones missing in '+f); ok(all(x in bn for e in r.iter('generic-constraint') for x in(e.get('bodyA'),e.get('bodyB'))),'joint to nowhere'); sh=[e.get('name') for t in('per-triangle-shape','per-vertex-shape') for e in r.iter(t)]; ok(set(sh)=={x['nm'] for x in a if x['hid']},'feelers'); [ok(b in bn,'not told about '+b) for x in a if x['hid'] for b in x['bones']]
            print(g,'physics: joints',len(list(r.iter('generic-constraint'))),'swinging bones',len([m for m in mine if not m.endswith('_0')]),'feelers',sh)
        print(g,'ok so far' if not bad else bad[-3:],'weight slider moves it up to %.2f'%mv)
    d=open('pkg/HuntressOutfit.esp','rb').read(); i=24+U('<I',d,4)[0]; n=0; ids=set(); md=[]
    while i<len(d):
        e=i+U('<I',d,i+4)[0]; n+=1; j=i+24
        while j<e:
            s=U('<I',d,j+4)[0]; ids.add(U('<I',d,j+12)[0]); n+=1; b=d[j+24:j+24+s]; k=0
            while k<s: l=U('<H',b,k+4)[0]; md+=[b[k+6:k+6+l-1].decode()] if b[k:k+4] in(b'MOD2',b'MOD3') and b[k+6:k+6+5]==b'hunte' else []; k+=6+l
            ok(k==s,'record'); j+=24+s
        ok(j==e,'group'); i=e
    ok(U('<I',d,24+6+4)[0]==n,'count'); ok(len(ids)==n-3,'ids'); [ok(os.path.exists('pkg/meshes/'+m.replace('\\','/')),'missing '+m) for m in md]; 
    for w in(0,1):
        B,S=read('pkg/meshes/huntersoutfit/boots_%d.nif'%w); h=[(t,i,struct.unpack_from('<f',B[i][1],4)[0]) for t,b in B if t in('NiNode','BSTriShape') for i in av(b,S)[1] if B[i][0]=='NiFloatExtraData']; low=min(x['Q']['p'][:,2].min() for x in load('pkg/meshes/huntersoutfit/boots_%d.nif'%w)[0]); ok(len(h)==1 and h[0][0]=='BSTriShape' and abs(h[0][2]+low)<.12,'heel height %s lowest %.2f'%(h,low)); print('heel lifts',h[0][2],'lowest point',round(float(low),2))
    print('ALL GOOD' if not bad else bad)
