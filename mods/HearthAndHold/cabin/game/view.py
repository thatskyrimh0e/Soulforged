# Look at the actual game meshes: one-sided faces, game textures, baked shading.
import bpy,sys,pickle,numpy as np,texture2ddecoder as td,struct
from mathutils import Vector as V
which=sys.argv[1]; M=pickle.load(open('meshes.pkl','rb')); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
TX='out/textures/hearthhold/cabin/'
def img(n,data):
    b=open(TX+n+'.dds','rb').read(); h,w=struct.unpack_from('<2I',b,12); a=np.frombuffer(td.decode_bc7(b[148:148+w*h],w,h),np.uint8).reshape(h,w,4)[...,[2,1,0,3]].astype(np.float32)/255; a=a[::2,::2].copy(); h//=2;w//=2
    if data: a[...,1]=1-a[...,1]
    a[...,3]=1; i=bpy.data.images.new(n,w,h); i.colorspace_settings.name='Non-Color' if data else 'sRGB'; i.pixels.foreach_set(a[::-1].ravel()); i.pack(); return i
mats={}
def mat(m):
    if m in mats: return mats[m]
    x=mats[m]=bpy.data.materials.new(m); x.use_nodes=True; n=x.node_tree.nodes; l=x.node_tree.links; n.clear(); N=n.new; out=N('ShaderNodeOutputMaterial'); tr=N('ShaderNodeBsdfTransparent')
    if m=='glass': l.new(tr.outputs[0],out.inputs[0]); return x
    b=N('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.6; t=N('ShaderNodeTexImage'); t.image=img(m,0); c=N('ShaderNodeVertexColor'); c.layer_name='c'; mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; l.new(t.outputs[0],mx.inputs[6]); l.new(c.outputs[0],mx.inputs[7]); l.new(mx.outputs[2],b.inputs['Base Color']); nt=N('ShaderNodeTexImage'); nt.image=img(m+'_n',1); nm=N('ShaderNodeNormalMap'); l.new(nt.outputs[0],nm.inputs['Color']); l.new(nm.outputs[0],b.inputs['Normal'])
    if m=='glow': b.inputs['Emission Color'].default_value=(1,.6,.3,1); b.inputs['Emission Strength'].default_value=4
    g=N('ShaderNodeNewGeometry'); ms=N('ShaderNodeMixShader'); l.new(g.outputs['Backfacing'],ms.inputs[0]); l.new(b.outputs[0],ms.inputs[1]); l.new(tr.outputs[0],ms.inputs[2]); l.new(ms.outputs[0],out.inputs[0]); return x
for g,L in M.items():
    for m,A,T,tu,tv in L:
        me=bpy.data.meshes.new(g+m); me.vertices.add(len(A)); me.vertices.foreach_set('co',A[:,:3].astype(np.float32).ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index',T.astype(np.int32).ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,T.size,3,dtype=np.int32)); me.update(); me.validate()
        if len(me.loops)!=T.size: print('!! blender dropped faces in',g,m,T.size-len(me.loops)); 
        ix=np.zeros(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',ix); uv=me.uv_layers.new(name='u'); q=A[ix][:,3:5].copy(); q[:,1]=1-q[:,1]; uv.data.foreach_set('uv',q.astype(np.float32).ravel()); c=me.color_attributes.new('c','FLOAT_COLOR','CORNER'); a=A[ix][:,8:9]; c.data.foreach_set('color',np.concatenate([a,a,a,a*0+1],1).astype(np.float32).ravel()); me.normals_split_custom_set_from_vertices(A[:,5:8].tolist()); me.materials.append(mat(m)); o=bpy.data.objects.new(g+m,me); sc.collection.objects.link(o)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.65,.8,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
gm=bpy.data.meshes.new('g'); gm.from_pydata([(-60,-60,-.02),(60,-60,-.02),(60,60,-.02),(-60,60,-.02)],[],[(0,1,2,3)]); go=bpy.data.objects.new('g',gm)
def light(p,e,c=(1,.68,.4)): l=bpy.data.lights.new('l','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=.2; o=bpy.data.objects.new('l',l); o.location=p; sc.collection.objects.link(o)
for p,e in(((11.5,-.6,2.2),90),((14.8,-.6,2.2),90),((18,-.6,2.2),90),((0,-3,4.2),260),((-3.2,0,1.4),90),((0,4.5,2.4),90),((0,3.5,5.4),120),((-5.9,10,2.4),110),((-11.6,10,2.4),110),((0,-9.2,2.4),60)): light(p,e)
VW={'t':((13.7,-10.3,1.5),(14.9,-1,1.4),19),'w':((1.5,-29,3.6),(4.6,-3,2.9),25),'p':((-10.6,8.3,1.9),(-12.4,10.9,-.6),16),'o':((-9,-23,3.4),(-1,0,3.6),24),'l':((2.6,-6.3,1.7),(-1.4,3,2.3),17),'f':((3.2,2.2,1.7),(-5,-2.2,2.2),18),'s':((-1.5,1.0,1.7),(3.9,1.8,1.8),18),'b':((2.6,6.0,4.8),(-1.2,-5,3.8),18),'r':((-3.2,8.0,1.75),(-9.5,11.2,1.5),17),'h':((-9.9,8.2,1.8),(-12.6,11,.8),17),'k':((3.4,-.2,1.7),(-2,7,1.3),18)}
sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.cycles.use_denoising=True; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.cycles.max_bounces=5; sc.cycles.transparent_max_bounces=32; sc.render.resolution_x,sc.render.resolution_y=640,480; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=.5
for k in which:
    p,t,L=VW[k]; c=bpy.data.cameras.new('c'); c.lens=L; c.clip_start=.05; o=bpy.data.objects.new('c',c); o.location=p; o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o; sc.render.filepath=__import__('os').path.abspath('v_%s.png')%k; bpy.ops.render.render(write_still=True)
