# python -I export.py <numpy folder> <exporter's hkx folder> <skeleton.hkx> <out folder> : writes the movement file, reads it back and checks it
import sys,types,importlib,json,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True; sys.path[:0]=[HERE,sys.argv[1]]
import numpy as np, gait, walk
pk=types.ModuleType('hk'); pk.__path__=[sys.argv[2]]; sys.modules['hk']=pk; S=importlib.import_module('hk.anim_skyrim'); A=importlib.import_module('hk.anim_fo4'); O=sys.argv[4]; os.makedirs(O,exist_ok=True)
s=S.load_skyrim_skeleton(sys.argv[3]); sk={'bones':s.bones,'parents':s.parents,'t':[list(r.translation[:3]) for r in s.reference_pose],'q':[list(r.rotation) for r in s.reference_pose]}
R=gait.Rig(sk); G=walk.Walk(sk); Q,T,I=gait.bake(G,R,walk.FR); N=walk.FR; n=len(s.bones)
a=A.AnimationData(duration=(N-1)/30,num_frames=N,num_tracks=n,frame_duration=1/30,bone_names=list(s.bones),original_skeleton_name=s.bones[0],rot_quant=2)
a.tracks=[A.TrackData([T[f,k].tolist() for f in range(N)],[Q[f,k].tolist() for f in range(N)],[[1.,1.,1.]]*N) for k in range(n)]; a.annotations=[A.Annotation(round(t*walk.T,4),x) for t,x in sorted(G.sounds)]
p=O+'/'+G.name+'.hkx'; S.write_skyrim_animation(p,a,ptr_size=8); b=S.load_skyrim_animation(p); q=np.array([[t.rotations[min(f,len(t.rotations)-1)] for t in b.tracks] for f in range(N)]); t=np.array([[t.translations[min(f,len(t.translations)-1)][:3] for t in b.tracks] for f in range(N)])
bad=np.degrees(2*np.arccos(np.clip(abs((q*Q).sum(-1))/np.linalg.norm(q,axis=-1),0,1))).max(); M=[]; X=[]
for f in range(N):
    W=[];P=[]
    for k,pa in enumerate(R.p): m=gait.q2m(q[f,k]); W.append(m if pa<0 else W[pa]@m); P.append(t[f,k] if pa<0 else P[pa]+W[pa]@t[f,k])
    X.append(P); M.append({b:np.c_[W[k]@R.B[k].T,P[k]-W[k]@R.B[k].T@R.b[k]].round(6).tolist() for k,b in enumerate(R.n)})
er=max(abs(np.array(X[f])-np.array(I[f][0])).max() for f in range(N)); json.dump({'frames':M,'speed':walk.V,'seconds':walk.T},open(O+'/'+G.name+'.json','w'))
print(p,os.path.getsize(p),'bytes; read back:',round(b.duration,4),'s',b.num_frames,'frames',b.num_tracks,'joints, turn error',round(float(bad),3),'deg, joint error',round(float(er),3),[(round(x.time,3),x.text) for x in b.annotations],b.original_skeleton_name)
