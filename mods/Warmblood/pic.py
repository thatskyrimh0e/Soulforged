# blender -b --factory-startup -Y <warmblood.blend> -P pic.py -- <folder> <shot> [rest]   pictures only, never saves the .blend
import bpy,sys,os,math; HERE=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True; sys.path.insert(0,HERE); import shape; from mathutils import Vector as V
def gpu():   # the graphics card is many times quicker; fall back to the processor
    pf=bpy.context.preferences.addons['cycles'].preferences
    for k in('OPTIX','CUDA'):
        try: pf.compute_device_type=k; pf.get_devices(); d=[x for x in pf.devices if x.type==k]
        except Exception: continue
        if d:
            for x in pf.devices: x.use=x.type==k
            sc.cycles.device='GPU'; print('using',d[0].name,k); return
    sc.cycles.device='CPU'; print('using processor')
AR=sys.argv[sys.argv.index('--')+1:]; O,NS=AR[:2]; os.makedirs(O,exist_ok=True); sc=bpy.context.scene; arm=bpy.data.objects['Scene Root:ARMATURE']
tx=[a[4:] for a in AR if a.startswith('tex=')]
for i in bpy.data.images:
    b=os.path.basename(i.filepath.replace('\\','/')).lower()
    if tx and b in('horse_bay.dds','horse_n.dds'): i.filepath=tx[0]+'/'+b; i.reload()
if 'rest' not in AR: shape.stance(arm)
for o in sc.objects:
    if o.type=='LIGHT': o.hide_render=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree; g=n.nodes.new('ShaderNodeTexGradient'); m=n.nodes.new('ShaderNodeMapping'); c=n.nodes.new('ShaderNodeTexCoord'); r=n.nodes.new('ShaderNodeValToRGB'); m.inputs['Rotation'].default_value=(0,math.radians(90),0); n.links.new(c.outputs['Generated'],m.inputs[0]); n.links.new(m.outputs[0],g.inputs[0]); n.links.new(g.outputs[0],r.inputs[0]); e=r.color_ramp.elements; e[0].color=(.78,.84,.92,1); e[1].color=(.62,.70,.82,1); n.links.new(r.outputs[0],n.nodes['Background'].inputs[0]); n.nodes['Background'].inputs[1].default_value=.75
l=bpy.data.lights.new('s','SUN'); l.energy=3.0; l.angle=.35; l.color=(1,.95,.88); q=bpy.data.objects.new('s',l); q.rotation_euler=(V((.75,-.35,-1))).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(q)
me=bpy.data.meshes.new('g'); me.from_pydata([(-3000,-3000,-.3),(3000,-3000,-.3),(3000,3000,-.3),(-3000,3000,-.3)],[],[(0,1,2,3)]); gm=bpy.data.materials.new('g'); gm.use_nodes=True; gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.34,.29,.24,1); gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1; me.materials.append(gm); sc.collection.objects.link(bpy.data.objects.new('g',me))
sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=True; gpu(); sc.cycles.transparent_max_bounces=24; sc.render.threads_mode='FIXED'; sc.render.threads=7; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.resolution_percentage=100
S={'chest':((0,40,92),(-150,420,15),190,(800,800)),'front':((0,20,84),(-60,620,30),100,(800,960)),'whole':((0,-2,84),(-620,265,40),100,(1200,960)),'head':((0,92,143),(-330,250,10),215,(850,900)),'back':((0,-20,76),(-330,-560,60),90,(800,900)),'legs':((0,-5,26),(-420,150,20),105,(1200,560)),'side':((0,10,84),(-700,0,10),105,(1250,960)),'hair':((-15,15,105),(-200,40,30),160,(1000,700)),'face':((-7,92,149),(-200,110,8),330,(800,900))}
cd=bpy.data.cameras.new('c'); cd.clip_end=1e5; k=bpy.data.objects.new('c',cd); sc.collection.objects.link(k); sc.camera=k; 
for N in NS.split(','):
    t,off,lens,res=S[N]; cd.lens=lens; k.location=V(t)+V(off); k.rotation_euler=(-V(off)).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x,sc.render.resolution_y=res; sc.render.filepath=O+'/'+N+'.png'; bpy.ops.render.render(write_still=True)
