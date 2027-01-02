# Fits button braids to the warmblood. Opens the original, adds them, ties them to the neck bones, saves ONLY to a new file.
# blender -b --factory-startup -Y <horse.blend> -P fit.py -- <new.blend> <folder for pictures>
import bpy,sys,os,math,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.dont_write_bytecode=True; import braids,put
from mathutils import Vector as V, Matrix; from mathutils.bvhtree import BVHTree; from mathutils.interpolate import poly_3d_calc
NEW,OUT=sys.argv[sys.argv.index('--')+1:][:2]; assert not os.path.exists(NEW),'new file already there'; assert os.path.abspath(NEW)!=os.path.abspath(bpy.data.filepath); os.makedirs(OUT,exist_ok=True)
sc=bpy.context.scene; B=bpy.data.objects['Body']; arm=next(m.object for m in B.modifiers if m.type=='ARMATURE'); dg=bpy.context.evaluated_depsgraph_get()
def tree(): e=B.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); P=[e.matrix_world@v.co for v in m.vertices]; return P,[tuple(p.vertices) for p in m.polygons]
P,F=tree(); T=BVHTree.FromPolygons(P,F); un=braids.un
def hit(x,y): h=T.ray_cast(V((x,y,400)),V((0,0,-1))); return h[0].z
def S(x,y): z=np.mean([hit(x+a,y+b) for a in(-.3,0,.3) for b in(-.5,0,.5)]); z=max(z,hit(x,y)); d=.8; n=un(np.array((-(hit(x+d,y)-hit(x-d,y))/(2*d),-(hit(x,y+d)-hit(x,y-d))/(2*d),1.))); return np.array((x,y,z)),n
gn={g.index:g.name for g in B.vertex_groups}; GW=[{gn[g.group]:g.weight for g in v.groups if g.weight>0} for v in B.data.vertices]
def W(p):
    q,_,i,_=T.find_nearest(V(p)); f=F[i]; k=poly_3d_calc([P[a] for a in f],q); o={}
    for a,c in zip(f,k):
        for g,w in GW[a].items(): o[g]=o.get(g,0)+w*c
    return o
mats=put.material(OUT,braids.hair); coll=bpy.data.collections.new('Button Braids'); sc.collection.children.link(coll); made=[]
for name,feet,seed in(('ButtonBraids',braids.spacing(33,90,S,12,2.0,1.6),4),('ButtonForelock',[(99.2,1.55,3.4,2.6,.0)],9)):
    g=braids.make(S,feet,seed); o=put.add(name,g,mats,coll); FW=[W(i[0]) for i in g['info']]; mx=0
    groups={}
    for v,(i,k) in enumerate(g['w']):
        a=W(g['v'][v]) if k<.999 else {}; w={n:(1-k)*a.get(n,0)+k*FW[i].get(n,0) for n in set(a)|set(FW[i])}; w=dict(sorted(w.items(),key=lambda t:-t[1])[:4]); t=sum(w.values()); assert t>.5
        for n,x in w.items(): groups.setdefault(n,[]).append((v,x/t))
    for n,L in groups.items():
        G=o.vertex_groups.new(name=n); [G.add([v],x,'REPLACE') for v,x in L]
    o.parent=B.parent; o.matrix_parent_inverse=B.parent.matrix_world.inverted() if B.parent else Matrix(); m=o.modifiers.new('Armature','ARMATURE'); m.object=arm; made.append((o,g)); print(name,'points',len(g['v']),'triangles',sum(len(f)-2 for f in g['f']),'bones',sorted(groups))
for n in('Braids_Traditional','Braids_Hunter','Braids_rosette_OLD','Forelock'): bpy.data.objects[n].hide_viewport=True; bpy.data.objects[n].hide_render=True
for i in bpy.data.images:
    if i.name.startswith('ButtonBraid'): i.pack()
bpy.ops.wm.save_as_mainfile(filepath=NEW,copy=True,compress=True); print('saved',NEW,os.path.getsize(NEW))
# ---- pictures only, from here nothing is saved
def bend(n,a): b=arm.pose.bones[n]; b.rotation_mode='QUATERNION'; w=arm.matrix_world.to_3x3()@b.bone.matrix_local.to_3x3(); ax=(w.inverted()@V((1,0,0))).normalized(); b.rotation_quaternion=Matrix.Rotation(a,3,ax).to_quaternion()
def gap(tag):
    bpy.context.view_layer.update(); P2,F2=tree(); T2=BVHTree.FromPolygons(P2,F2); r=[]
    for o,g in made:
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); c=e.to_mesh().vertices; r+=[T2.find_nearest(e.matrix_world@c[v].co)[3] for v,(i,k) in enumerate(g['w']) if k==0]
    print(tag,'mane edge to skin: most %.2f typical %.2f'%(max(r),np.median(r)))
gap('standing'); sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.cycles.use_denoising=True; sc.cycles.device='CPU'; sc.render.threads_mode='FIXED'; sc.render.threads=10; sc.render.film_transparent=False; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.resolution_percentage=100
for o in sc.objects:
    if o.type=='LIGHT': o.hide_render=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.66,1); l=bpy.data.lights.new('s','SUN'); l.energy=4; l.angle=.15; q=bpy.data.objects.new('s',l); q.rotation_euler=(math.radians(20),math.radians(48),0); sc.collection.objects.link(q)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.clip_end=1e4; k=bpy.data.objects.new('c',c); sc.collection.objects.link(k); sc.camera=k
def shot(n,t,off,size,res): c.ortho_scale=size; t=V(t); off=V(off); k.location=t+off; k.rotation_euler=(-off).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x,sc.render.resolution_y=res; sc.render.filepath=OUT+'/'+n+'.png'; bpy.ops.render.render(write_still=True)
for n in('HorseNeck2','HorseNeck3','HorseNeck4'): bend(n,math.radians(-14))
gap('neck bent one way'); AL='--angle' in sys.argv
if AL: shot('bentA',(0,72,128),(300,0,40),120,(700,560))
for n in('HorseNeck2','HorseNeck3','HorseNeck4'): bend(n,math.radians(14))
gap('neck bent the other way')
if AL: shot('bentB',(0,72,128),(300,0,40),120,(700,560))
for n in('HorseNeck2','HorseNeck3','HorseNeck4'): bend(n,0)
bpy.context.view_layer.update(); shot('neck',(0,66,140),(300,0,40),88,(1000,585)); shot('close',(0,60,148),(300,-30,80),24,(800,470))
