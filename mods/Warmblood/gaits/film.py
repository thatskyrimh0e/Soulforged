# blender -b --factory-startup -Y <game.blend> -P film.py -- <movement.json> <out folder> <shots> [step=1] [tex=folder] : moves the real horse with the finished file and films it. Never saves the .blend
import bpy,sys,os,json,math; from mathutils import Matrix as Mx, Vector as V
AR=sys.argv[sys.argv.index('--')+1:]; D=json.load(open(AR[0])); O=AR[1]; os.makedirs(O,exist_ok=True); st=([int(a[5:]) for a in AR if a.startswith('step=')] or [1])[0]; tx=[a[4:] for a in AR if a.startswith('tex=')]
sc=bpy.context.scene; arm=bpy.data.objects['Scene Root:ARMATURE']; F=D['frames']; W=arm.matrix_world.copy(); Wi=W.inverted(); miss=[b.name for b in arm.pose.bones if b.name not in F[0]]; print('bones without movement',miss)
for i in bpy.data.images:
    b=os.path.basename(i.filepath.replace('\\','/')).lower()
    if tx and b in('horse_bay.dds','horse_n.dds'): i.filepath=tx[0]+'/'+b; i.reload()
for o in sc.objects:
    if o.type=='LIGHT': o.hide_render=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.72,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.2; q=bpy.data.objects.new('s',l); q.rotation_euler=V((.75,-.35,-1)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(q)
def mat(n,c): m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value=(*c,1); b.inputs['Roughness'].default_value=1; return m
def quads(n,Q,m): me=bpy.data.meshes.new(n); me.from_pydata([p for q in Q for p in q],[],[tuple(range(4*i,4*i+4)) for i in range(len(Q))]); me.materials.append(m); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
quads('ground',[((-3000,-3000,-.3),(3000,-3000,-.3),(3000,3000,-.3),(-3000,3000,-.3))],mat('ground',(.33,.28,.22))); sd=D['speed']*D['seconds']; gp=sd/4; bars=quads('bars',[((-400,y*gp-1.2,-.2),(400,y*gp-1.2,-.2),(400,y*gp+1.2,-.2),(-400,y*gp+1.2,-.2)) for y in range(-60,60)],mat('bars',(.16,.13,.1)))
E=[e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]; sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in E or not E else 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples=12; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.resolution_percentage=100
cd=bpy.data.cameras.new('c'); cd.clip_end=1e5; k=bpy.data.objects.new('c',cd); sc.collection.objects.link(k); sc.camera=k
S={'side':((0,-12,82),(-700,0,25),88,(880,620)),'angle':((0,-4,80),(-480,480,80),86,(800,700)),'behind':((0,-10,80),(-190,-640,60),86,(640,700))}
B=bpy.data.objects.get('Body'); parts=[B]
for f in range(0,len(F)-1,st):
    for b in arm.pose.bones:
        if b.name in F[f]: m=F[f][b.name]; b.rotation_mode='QUATERNION'; b.matrix=Wi@Mx([*m,(0,0,0,1)])@W@b.bone.matrix_local
    bars.location.y=-sd*f/(len(F)-1); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); ob=B.evaluated_get(dg); me=ob.to_mesh(); z=[(ob.matrix_world@v.co) for v in me.vertices]; lo=[min((p.z for p in z if (p.x<0)==(s<0) and (p.y>8)==fr),default=9) for fr in(False,True) for s in(-1,1)]; print('frame',f,'lowest sole LH RH LF RF',[round(x,1) for x in lo]); ob.to_mesh_clear()
    for s in AR[2].split(','): t,off,ln,res=S[s]; cd.lens=ln; k.location=V(t)+V(off); k.rotation_euler=(-V(off)).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x,sc.render.resolution_y=res; sc.render.filepath='%s/%s_%02d.png'%(O,s,f); bpy.ops.render.render(write_still=True)
