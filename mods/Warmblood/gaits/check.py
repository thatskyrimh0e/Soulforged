# python check.py <skeleton.json> <picture folder> : does it loop, do planted hooves stay put, are the joints believable? Draws a stick horse too.
import sys,json,numpy as np; sys.dont_write_bytecode=True
import gait,walk
sk=json.load(open(sys.argv[1])); R=gait.Rig(sk); G=walk.Walk(sk); Q,T,I=gait.bake(G,R,walk.FR); dt=1/30
# independent check: rebuild every joint from the finished file values alone
def fk(q,t):
    W=[];P=[]
    for k,p in enumerate(R.p): m=gait.q2m(q[k]); W.append(m if p<0 else W[p]@m); P.append(t[k] if p<0 else P[p]+W[p]@t[k])
    return np.array(P),W
F=[fk(Q[f],T[f]) for f in range(len(Q))]; X=np.array([f[0] for f in F]); print('rebuild error',round(float(max(abs(X[f]-np.array(I[f][0])).max() for f in range(len(X)))),5),' loop gap',round(float(abs(X[0]-X[-1]).max()),5))
for L,bs in gait.LEG.items():
    k=R.i[bs[-1]]; b=walk.DUTY[L[1]]; o=walk.TOE[L[1]]; w=[]
    for f in range(len(X)-1):
        u=(f/(len(X)-1)-walk.ON[L])%1
        if u<b*.98: w.append((u,X[f,k]+F[f][1][k]@R.B[k].T@o+np.array([0,walk.V*walk.T*u,0])))
    w=np.array([x[1] for x in sorted(w,key=lambda x:x[0])]); fl=np.array([S['flex'][L] for _,_,S in I]); print(L,'toe slide while planted (side,along,up)',np.ptp(w,0).round(2),'leg too short by',round(max(S['short'][L] for _,_,S in I),2),'miss',round(max(S['miss_'+L] for _,_,S in I),2),'joint range',fl.min(0).round(),fl.max(0).round())
w=np.degrees(2*np.arccos(np.clip(abs((Q[1:]*Q[:-1]).sum(-1)),0,1)))/dt; a=abs(np.diff(w,axis=0)).max(0)/dt; o=np.argsort(-a)[:6]; print('sharpest changes',[(R.n[k],int(w[:,k].max()),'deg/s') for k in o])
h=R.i['HorseScull']; c=R.i['Horse_COM']; r=R.i['HorseRibcage']; print('up-down travel: head',np.ptp(X[:,h,2]).round(1),'croup',np.ptp(X[:,c,2]).round(1),'withers',np.ptp(X[:,r,2]).round(1),'head height',X[:,h,2].mean().round(1))
if len(sys.argv)>2:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fg,ax=plt.subplots(3,4,figsize=(20,13)); N=[R.i[b] for b in('HorseTail4','HorseTail3','HorseTail2','HorseTail1','Horse_COM','HorseSpine2','HorseSpine3','HorseSpine4','HorseRibcage','HorseNeck2','HorseNeck3','HorseNeck4','HorseScull','HorseFrontLip')]
    for j,A in enumerate(ax.flat):
        f=round(j*33/12); 
        for L,col in(('LF','tab:red'),('LH','tab:orange'),('RF','tab:blue'),('RH','tab:cyan')):
            K=[R.p[R.i[gait.LEG[L][0]]]]+[R.i[b] for b in gait.LEG[L]]; k=K[-1]; E=[X[f,k]+F[f][1][k]@R.B[k].T@np.array(v) for v in(walk.TOE[L[1]],walk.TOE[L[1]]-np.array([0,13,0]))]; p=np.array([X[f,q] for q in K]+E+[X[f,k]]); A.plot(p[:,1],p[:,2],'-o',c=col,lw=3,ms=4)
        A.plot(X[f,N,1],X[f,N,2],'k-o',lw=3,ms=3); A.axhline(0,c='gray'); A.set_xlim(-135,150); A.set_ylim(-5,185); A.set_aspect('equal'); A.axis('off'); A.set_title('%.2f s'%(f/30))
    plt.tight_layout(); plt.savefig(sys.argv[2]+'/walk.png',dpi=60)
