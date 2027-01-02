# usage: oview.py out.png angle(0 front) zoom-centre-z height-of-view x w h samples
import bpy,sys,pickle,numpy as np,math
from mathutils import Vector as V
from body import T,L,TR,LR,NECK
out,ang,cz,hh,cx,w,h,smp=sys.argv[1],*map(float,sys.argv[2:9]); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; mats={}
def im(n,k,a,srgb): h_,w_=a.shape[:2]; i=bpy.data.images.new(n+k,w_,h_,alpha=True,float_buffer=True); i.colorspace_settings.name='Non-Color'; i.alpha_mode='CHANNEL_PACKED'; a=a if a.shape[2]==4 else np.dstack([a,np.ones((h_,w_),'f4')]); i.pixels.foreach_set(a[::-1].astype('f4').ravel()); i.update(); i.pack(); return i
def mat(m):
    if m in mats: return mats[m]
    x=mats[m]=bpy.data.materials.new(m); x.use_nodes=True; N=x.node_tree.nodes; l=x.node_tree.links; b=N['Principled BSDF']
    if m in('skin','dark','thread'): b.inputs['Base Color'].default_value={'skin':(.72,.70,.68,1),'dark':(.006,.005,.005,1),'thread':(.20,.15,.10,1)}[m]; b.inputs['Roughness'].default_value=.42 if m=='skin' else .8; return x
    z=np.load('tx/'+m+'.npz'); t=N.new('ShaderNodeTexImage'); t.image=im(m,'c',z['c'],1); c=N.new('ShaderNodeVertexColor'); c.layer_name='c'; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; l.new(t.outputs[0],mx.inputs[6]); l.new(c.outputs[0],mx.inputs[7]); l.new(mx.outputs[2],b.inputs['Base Color'])
    nt=N.new('ShaderNodeTexImage'); nt.image=im(m,'n',z['n'],0); nm=N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=.8; l.new(nt.outputs[0],nm.inputs[1]); l.new(nm.outputs[0],b.inputs['Normal']); r=N.new('ShaderNodeTexImage'); r.image=im(m,'r',z['r'],0); l.new(r.outputs[0],b.inputs['Roughness']); b.inputs['Metallic'].default_value=float(z['me'])
    if m[:3]=='rag' or m in('fdark','fbar'):
        g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.5; l.new(t.outputs[1],g.inputs[0]); tr=N.new('ShaderNodeBsdfTransparent'); ms=N.new('ShaderNodeMixShader'); l.new(g.outputs[0],ms.inputs[0]); l.new(tr.outputs[0],ms.inputs[1]); l.new(b.outputs[0],ms.inputs[2]); l.new(ms.outputs[0],N['Material Output'].inputs[0])
    return x
def mesh(n,m,vs,fs,uv,c,ang_=40):
    d=bpy.data.meshes.new(n); d.from_pydata([tuple(v) for v in vs],[],fs); d.uv_layers.new(name='UVMap').data.foreach_set('uv',[q for f in uv for p in f for q in (p[0],1-p[1])]); k=d.color_attributes.new('c','FLOAT_COLOR','POINT'); k.data.foreach_set('color',np.c_[c,c,c,np.ones(len(c))].astype('f4').ravel()); d.materials.append(mat(m)); d.shade_smooth(); d.set_sharp_from_angle(angle=math.radians(ang_)); o=bpy.data.objects.new(n,d); sc.collection.objects.link(o); return o
P,SK=pickle.load(open(sys.argv[9],'rb'))
for (g,m),(v,f,uv,c) in P.items(): g in sys.argv[10:] or mesh(g+m,m,v,[tuple(int(k) for k in q) for q in f],[[uv[k] for k in q] for q in f],c)
from body import HI
HV=[tuple(HI(s*(x*.5+.03),-j*math.pi/32,0)) for s in(1,-1) for x in range(16) for j in range(-6,39)]; HF=[(o+x*45+j,o+x*45+j+1,o+x*45+46+j,o+x*45+45+j)[::1 if o else -1] for o in(0,720) for x in range(15) for j in range(44)]+[(x and 0,0,0) for x in ()]+[(720+j,721+j,1+j,j) for j in range(44)]
if len(sys.argv)>10: HF=[f for f in HF if all(HV[k][2]>50 for k in f)]; mesh('hips','skin',HV,HF,[[(0,0)]*4]*len(HF),np.ones(len(HV)),60); SK=[(v,[f for f in F if min(v[k][2] for k in f)>(71.5 if n==0 else 0)]) for n,(v,F) in enumerate(SK)]
for i,(v,f) in enumerate(SK): mesh('skin%d'%i,'skin',v,f,[[(0,0)]*len(q) for q in f],np.ones(len(v)),60)
if len(sys.argv)<11: pass
NECK_=[NECK(109+i*.4,j*math.pi/32) for i in range(21) for j in range(64)]; mesh('neck','skin',NECK_,[(i*64+j,i*64+(j+1)%64,i*64+64+(j+1)%64,i*64+64+j) for i in range(20) for j in range(64)],[[(0,0)]*4]*1280,np.ones(len(NECK_)),60)
wd=sc.world=bpy.data.worlds.new('w'); wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.24,.22,.19,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.9
R=lambda p:(p[0]*math.cos(ang*math.pi/180)-p[1]*math.sin(ang*math.pi/180),p[0]*math.sin(ang*math.pi/180)+p[1]*math.cos(ang*math.pi/180),p[2])
def area(p,s,e,c=(1,.96,.9)): d=bpy.data.lights.new('a','AREA'); d.size=s; d.energy=e; d.color=c; o=bpy.data.objects.new('a',d); o.location=R(p); o.rotation_euler=(V((0,0,75))-o.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
area((90,150,160),70,420000); area((-130,110,90),80,200000,(.9,.95,1)); area((60,-120,150),60,260000); area((-100,-60,120),50,160000)
bp=bpy.data.meshes.new('bg'); bp.from_pydata([R((x,-90,z)) for x,z in((-400,-300),(400,-300),(400,500),(-400,500))],[],[(0,1,2,3)]); o=bpy.data.objects.new('bg',bp); sc.collection.objects.link(o); k=bpy.data.materials.new('bg'); k.use_nodes=True; k.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.27,.245,.205,1); k.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1; bp.materials.append(k)
cam=bpy.data.cameras.new('c'); cam.lens=85; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; dist=hh*85/24; cam.clip_end=2000; o=bpy.data.objects.new('c',cam); o.location=R((cx,dist,cz+hh*.05)); tgt=V(R((cx,0,cz))); o.rotation_euler=(tgt-o.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(smp); sc.cycles.use_denoising=True; sc.cycles.transparent_max_bounces=24; sc.cycles.max_bounces=5; sc.render.resolution_x=int(w); sc.render.resolution_y=int(h); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.12; sc.render.filepath=__import__('os').path.abspath(out); bpy.ops.render.render(write_still=True)
