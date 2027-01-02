import json,base64,lzma,struct,numpy as np,pickle
T='/root/.claude/projects/-home-user-Soulforged/21fafe53-b571-5af3-86a4-6f59aae60bbd.jsonl'; L={}
def w(o):
    if isinstance(o,str):
        for l in o.split('\n'):
            l=l.strip()
            if l.startswith('PART {Wp48S'): L[len(l)-5]=l[5:]
    elif isinstance(o,dict): [w(v) for v in o.values()]
    elif isinstance(o,list): [w(v) for v in o]
for l in open(T):
    if 'PART {Wp48S' in l: w(json.loads(l))
d=lambda n:lzma.decompress(base64.b85decode(L[n]))
f=np.array(struct.unpack('<%dh'%(2*180*66),d(20505))).reshape(2,180,66).astype(float); R1=f[0].copy()
for i in range(180):
    if i not in(0,50,120): R1[i]+=R1[i-1]
R1=((R1+32768)%65536)-32768; R0=((f[1]+R1+32768)%65536)-32768; R0/=200;R1/=200
b=np.frombuffer(d(13925),np.uint8).reshape(8,-1).T.reshape(180,32,4,2)
q=d(2080); i=q.index(b'\0'); N=q[:i].decode().split('\n'); B={n:struct.unpack_from('<13f',q,i+1+52*k) for k,n in enumerate(N)}
pickle.dump(dict(R1=R1,R0=R0,W=b,names=N,bind=B),open('nyx.pkl','wb'))
if __name__=='__main__':
    print(R1.shape,len(N)); print(N)
    O=np.load('body.npz'); 
    for k,z in((0,64),(8,72),(16,80),(24,88),(31,95),(36,100),(44,108)): print('torso',z,'old front/side/back',O['TR'][k][[16,0,48]].round(1)+[O['TC'][k][1],0,-O['TC'][k][1]],'new',R1[k][[18,2,50]].round(1)+[R1[k][1],0,-R1[k][1]],'light',R0[k][[18,2,50]].round(1))
    for z in(30,40,50,60,70): print('leg',z,'old',O['LC'][z-30].round(1),O['LR'][z-30][[16,0,48,32]].round(1),'new',R1[50+z-6][:2].round(1),R1[50+z-6][2:][[16,0,48,32]].round(1),'light',R0[50+z-6][:2].round(1),R0[50+z-6][2:][[16,0,48,32]].round(1))
    for z in range(6,30,4): print('calf',z,R1[50+z-6][:2].round(1),R1[50+z-6][2:][[16,0,48,32]].round(1))
    for k in range(120,180,4): print('foot y',(k-140)/2,'centre x,z',R1[k][:2].round(1),'right/up/left/down',R1[k][2:][[0,16,32,48]].round(1))
    D=abs(R0-R1); i=np.argwhere(D>1.5); print('big 0/1 gaps',len(i),i[:12].tolist()); print('zeros',[(int(a),int((R1[a][2:]==0).sum())) for a in range(180) if (R1[a][2:]==0).any()])
