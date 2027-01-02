# Look at the actual game meshes: one-sided faces, game textures, baked shading.
import bpy,sys,pickle,numpy as np,texture2ddecoder as td,struct
from mathutils import Vector as V
which=sys.argv[1]; ST=which[0]=='1'; which=which.lstrip('1'); FU=pickle.load(open('furn.pkl','rb')); from place import PLACE; M={} if ST else pickle.load(open('meshes.pkl','rb')); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
TX='out/textures/hearthhold/cabin/'
def img(n,data,keep=False):
    b=open(TX+n+'.dds','rb').read(); h,w=struct.unpack_from('<2I',b,12); a=np.frombuffer(td.decode_bc7(b[148:148+w*h],w,h),np.uint8).reshape(h,w,4)[...,[2,1,0,3]].astype(np.float32)/255; a=a[::2,::2].copy(); h//=2;w//=2
    if data: a[...,1]=1-a[...,1]
    a[...,3]=1 if not keep else a[...,3]; i=bpy.data.images.new(n,w,h,alpha=True); i.alpha_mode='CHANNEL_PACKED'; i.colorspace_settings.name='Non-Color' if data else 'sRGB'; i.pixels.foreach_set(a[::-1].ravel()); i.update(); i.pack(); return i
mats={}; IM={}
def mat(m):
    if m in mats: return mats[m]
    x=mats[m]=bpy.data.materials.new(m); x.use_nodes=True; n=x.node_tree.nodes; l=x.node_tree.links; full=m; m,_,lay=m.partition('#'); n.clear(); N=n.new; out=N('ShaderNodeOutputMaterial'); tr=N('ShaderNodeBsdfTransparent')
    if m=='glass': l.new(tr.outputs[0],out.inputs[0]); return x
    if m=='steam':
        t=N('ShaderNodeTexImage'); t.image=img(m,0,True); c=N('ShaderNodeVertexColor'); c.layer_name='c'; mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(t.outputs[1],mu.inputs[0]); l.new(c.outputs[1],mu.inputs[1]); em=N('ShaderNodeBsdfDiffuse'); em.inputs[0].default_value=(.9,.93,.95,1); ms=N('ShaderNodeMixShader'); lw=N('ShaderNodeLayerWeight'); mr=N('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=.20; mr.inputs[2].default_value=.88; mr.inputs[3].default_value=1; mr.inputs[4].default_value=0; lw.inputs[0].default_value=.5; l.new(lw.outputs[1],mr.inputs[0]); m3=N('ShaderNodeMath'); m3.operation='MULTIPLY'; l.new(mu.outputs[0],m3.inputs[0]); l.new(mr.outputs[0],m3.inputs[1]); l.new(m3.outputs[0],ms.inputs[0]); l.new(tr.outputs[0],ms.inputs[1]); e2=N('ShaderNodeEmission'); e2.inputs[0].default_value=(.8,.86,.9,1); e2.inputs[1].default_value=.22; ad=N('ShaderNodeAddShader'); l.new(em.outputs[0],ad.inputs[0]); l.new(e2.outputs[0],ad.inputs[1]); l.new(ad.outputs[0],ms.inputs[2]); l.new(ms.outputs[0],out.inputs[0]); return x
    b=N('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.6; t=N('ShaderNodeTexImage'); t.image=IM.get(m) or IM.setdefault(m,img(m,0,bool(lay))); c=N('ShaderNodeVertexColor'); c.layer_name='c'; mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; l.new(t.outputs[0],mx.inputs[6]); l.new(c.outputs[0],mx.inputs[7]); l.new(mx.outputs[2],b.inputs['Base Color']); nt=N('ShaderNodeTexImage'); nt.image=IM.get(m+'_n') or IM.setdefault(m+'_n',img(m+'_n',1)); nm=N('ShaderNodeNormalMap'); l.new(nt.outputs[0],nm.inputs['Color']); l.new(nm.outputs[0],b.inputs['Normal'])
    if m=='silver': b.inputs['Metallic'].default_value=.85; b.inputs['Roughness'].default_value=.33
    if m=='glow': b.inputs['Emission Color'].default_value=(1,.6,.3,1); b.inputs['Emission Strength'].default_value=4
    g=N('ShaderNodeNewGeometry'); ms=N('ShaderNodeMixShader'); l.new(g.outputs['Backfacing'],ms.inputs[0]); l.new(b.outputs[0],ms.inputs[1]); l.new((b if lay else tr).outputs[0],ms.inputs[2]); 
    if lay and int(lay):
        gt=N('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.5; l.new(t.outputs[1],gt.inputs[0]); m2=N('ShaderNodeMixShader'); l.new(gt.outputs[0],m2.inputs[0]); l.new(tr.outputs[0],m2.inputs[1]); l.new(ms.outputs[0],m2.inputs[2]); ms=m2
    if m=='water': b.inputs['Roughness'].default_value=.08; m2=N('ShaderNodeMixShader'); l.new(c.outputs[1],m2.inputs[0]); l.new(tr.outputs[0],m2.inputs[1]); l.new(ms.outputs[0],m2.inputs[2]); ms=m2
    l.new(ms.outputs[0],out.inputs[0]); return x
import math
ALL=[(g,L,(0,0,0),0) for g,L in M.items()]
if ST and which[0] in 'xy': ALL+=[(g,FU[g],p,0) for g,p in(('gate_left',(-1.6,0,0)),('gate_right',(1.6,0,0)),('gate_pillar',(-2.08,0,0)),('gate_pillar',(2.08,0,0)),('gate_lantern',(-2.08,0,2.4)),('gate_lantern',(2.08,0,2.4)),('yard_wall',(-4.3,0,0)),('yard_wall',(4.3,0,0)))]
elif ST and which[0] in 'hi': ALL+=[('loftbed',FU['loftbed'],(0,0,0),0)]
elif ST: ALL+=[(g,FU[g],p,a) for g,p,a in(('couch',(0,0,0),0),('stumptable',(-.2,-1.9,0),0),('rug_round',(-.2,-1.9,0),0),('bunkbed',(3.6,0,0),0),('rug_hearth',(3.5,-1.9,0),0))]
else: ALL+=[(g,FU[g],p,a) for g,p,a in PLACE]
for g,L,pos,rot in ALL:
    for m,A,T,tu,tv in L:
        me=bpy.data.meshes.new(g+m); me.vertices.add(len(A)); me.vertices.foreach_set('co',A[:,:3].astype(np.float32).ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index',T.astype(np.int32).ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,T.size,3,dtype=np.int32)); me.update(); me.validate()
        if len(me.loops)!=T.size: print('!! blender dropped faces in',g,m,T.size-len(me.loops)); 
        ix=np.zeros(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',ix); uv=me.uv_layers.new(name='u'); q=A[ix][:,3:5].copy(); q[:,1]=1-q[:,1]; uv.data.foreach_set('uv',q.astype(np.float32).ravel()); c=me.color_attributes.new('c','FLOAT_COLOR','CORNER'); a=A[ix][:,8:9]; c.data.foreach_set('color',np.concatenate([a,a,a,A[ix][:,9:10] if A.shape[1]>9 else a*0+1],1).astype(np.float32).ravel()); me.normals_split_custom_set_from_vertices(A[:,5:8].tolist()); me.materials.append(mat(m)); o=bpy.data.objects.new(g+m,me); o.location=pos; o.rotation_euler=(0,0,rot); sc.collection.objects.link(o)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.65,.8,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
gm=bpy.data.meshes.new('g'); gm.from_pydata([(-60,-60,-.02),(60,-60,-.02),(60,60,-.02),(-60,60,-.02)],[],[(0,1,2,3)]); go=bpy.data.objects.new('g',gm)
def light(p,e,c=(1,.68,.4)): l=bpy.data.lights.new('l','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=.2; o=bpy.data.objects.new('l',l); o.location=p; sc.collection.objects.link(o)
gm2=ST and light((-2.5,-3,2.6),170,(1,.8,.6)) or ST and light((3,-3.4,2.8),190,(1,.8,.6))
if ST: sc.collection.objects.link(go); go.location.z=.02; gm.materials.append(mat('snow' if which[0] in 'xy' else 'floor')); uvl=gm.uv_layers.new(name='u'); [setattr(uvl.data[i],'uv',(gm.vertices[l.vertex_index].co.x/1.8,gm.vertices[l.vertex_index].co.y/.9)) for i,l in enumerate(gm.loops)]; ca=gm.color_attributes.new('c','FLOAT_COLOR','CORNER'); [setattr(d,'color',(1,1,1,1)) for d in ca.data]
for p,e in() if ST else (((11.5,-.6,2.2),90),((14.8,-.6,2.2),90),((18,-.6,2.2),90),((0,-3,4.2),260),((-3.2,0,1.4),90),((0,4.5,2.4),90),((0,3.5,5.4),120),((-5.9,10,2.4),110),((-11.6,10,2.4),110),((0,-9.2,2.4),60)): light(p,e)
VW={'P':((-10.35,7.95,1.85),(-12.3,10.75,.35),19),'Q':((-12.5,8.2,1.35),(-10.6,11.8,.35),26),'F':((1.3,-2.9,1.7),(-4.7,-2.05,2.75),26),'K':((.55,-5.7,1.72),(-.76,-6.28,1.45),40),'q':((16.9,-5.0,1.0),(17.75,-3.2,.42),30),'u':((13.6,-6.2,1.5),(12.5,-4.4,.5),30),'x':((.9,-5.2,1.65),(0,0,1.25),27),'y':((-1.3,-2.0,1.45),(-.75,0,1.2),30),'h':((1.5,-1.9,1.6),(-.1,.25,.5),24),'i':((1.2,-.6,1.35),(-.15,.35,.55),30),'D':((1.9,-3.2,1.75),(-.5,-7,1.35),22),'N':((-2.6,2.9,4.75),(.35,5.5,3.65),18),'c':((.5,-3.9,1.55),(-.1,-.7,.45),26),'d':((1.9,-3.1,1.9),(3.6,.1,1.05),24),'e':((-1.5,-3.6,.9),(-.1,-1.8,.25),34),'g':((2.8,.9,1.5),(1.1,-.1,.7),30),'L':((1.9,-6.3,1.75),(-1.2,-.5,1.3),19),'B':((2.1,5.6,4.5),(-.7,1.3,3.3),19),'R':((-3.0,8.1,1.75),(-8.6,11.9,1.0),18),'t':((13.7,-10.3,1.5),(14.9,-1,1.4),19),'w':((1.5,-29,3.6),(4.6,-3,2.9),25),'p':((-10.6,8.3,1.9),(-12.4,10.9,-.6),16),'o':((-9,-23,3.4),(-1,0,3.6),24),'l':((2.6,-6.3,1.7),(-1.4,3,2.3),17),'f':((3.2,2.2,1.7),(-5,-2.2,2.2),18),'s':((-1.5,1.0,1.7),(3.9,1.8,1.8),18),'b':((2.6,6.0,4.8),(-1.2,-5,3.8),18),'r':((-3.2,8.0,1.75),(-9.5,11.2,1.5),17),'j':((-9.9,8.2,1.8),(-12.6,11,.8),17),'k':((3.4,-.2,1.7),(-2,7,1.3),18)}
sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.cycles.use_denoising=True; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.cycles.max_bounces=5; sc.cycles.transparent_max_bounces=64; sc.render.resolution_x,sc.render.resolution_y=640,480; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=.5
for k in which:
    p,t,L=VW[k]; c=bpy.data.cameras.new('c'); c.lens=L; c.clip_start=.05; o=bpy.data.objects.new('c',c); o.location=p; o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o; sc.render.filepath=__import__('os').path.abspath('v_%s.png')%k; bpy.ops.render.render(write_still=True)
