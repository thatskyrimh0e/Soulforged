# is the boot leather outside the real leg everywhere, and how close does it sit?
import pickle,math,numpy as np; from body import L
P=pickle.load(open('outfit.pkl','rb')); v=P[('boots','blk')][0][0]; v=v[(v[:,2]>11.6)&(v[:,2]<50)]; d=[]
for z in np.arange(12,50,1.5):
    a=np.linspace(0,2*math.pi,240,endpoint=False); s=np.array([L(z,t,1) for t in a]); c=s.mean(0); w=v[abs(v[:,2]-z)<.3]
    for q in w: i=np.argmin(((s[:,:2]-q[:2])**2).sum(1)); o=np.linalg.norm(s[i,:2]-q[:2])*np.sign(np.linalg.norm(q[:2]-c[:2])-np.linalg.norm(s[i,:2]-c[:2])); d.append((o,z))
d=np.array(d); print('gap leather to skin: least %.2f at height %.0f, typical %.2f, most %.2f at height %.0f'%(d[:,0].min(),d[d[:,0].argmin(),1],np.median(d[:,0]),d[:,0].max(),d[d[:,0].argmax(),1]))
