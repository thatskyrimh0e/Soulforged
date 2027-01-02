import sys,time,glob; time.clock=time.perf_counter; sys.path.append('../pf')
import setuptools
from pyffi.formats.nif import NifFormat as N
from solid import C; from place import FSOLID; from solid2 import UC,UF; C={**C,**FSOLID,**UC,**UF}
import numpy as np
for f in sorted(glob.glob('chk/*.nif')):
    d=N.Data(); s=open(f,'rb'); d.read(s); g=f[4:-4]; r=d.roots[0]; b=r.collision_object.body; L=b.shape.sub_shapes; v=np.array([(q.x,q.y,q.z) for h in L for q in h.vertices])*69.99125/87.5; w=np.array([q for m,P in C[g] for q in P]); print(g,type(b).__name__,len(L)==len(C[g]),'size ok',np.abs(v.min(0)-w.min(0)).max()<.01 and np.abs(v.max(0)-w.max(0)).max()<.01,'layer',b.havok_col_filter.layer,'motion',b.motion_system,'mass',b.mass,'left over',len(s.read()))
