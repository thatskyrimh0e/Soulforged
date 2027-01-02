# blender -b --factory-startup -Y <horse.blend> -P build.py -- <folder for pictures> [--save new.blend]
import bpy,sys,os,math,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True; sys.path[:0]=[HERE,os.path.join(HERE,'..','HorseButtonBraids')]
import shape; from mathutils import Vector as V
AR=sys.argv[sys.argv.index('--')+1:]; OUT=AR[0]; os.makedirs(OUT,exist_ok=True); sc=bpy.context.scene; B=bpy.data.objects['Body']; E=bpy.data.objects['Eye']; arm=bpy.data.objects['Scene Root:ARMATURE']
for n in('Braids_Traditional','Braids_Hunter','Braids_rosette_OLD','Forelock','ButtonBraids','ButtonForelock'):
    if n in bpy.data.objects: bpy.data.objects[n].hide_render=bpy.data.objects[n].hide_viewport=True
def P(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3).astype(float)
def put(o,p): o.data.vertices.foreach_set('co',np.asarray(p,np.float32).ravel()); o.data.update()
import bmesh
for o in(B,E):
    if o.data.shape_keys: o.shape_key_clear()
bm=bmesh.new(); bm.from_mesh(B.data); n0=len(bm.verts); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.004); print('joined',n0,'->',len(bm.verts)); bm.to_mesh(B.data); bm.free()
p=P(B); w=shape.Warp(p); q=p.copy(); off=.18; put(B,w(p-[off,0,0])); put(E,w(P(E)-[off,0,0]))
with bpy.context.temp_override(object=B,active_object=B,selected_objects=[B]):
    m=B.modifiers.new('Smooth','SUBSURF'); m.levels=m.render_levels=1; m.boundary_smooth='PRESERVE_CORNERS'; bpy.ops.object.modifier_move_to_index(modifier='Smooth',index=0); bpy.ops.object.modifier_apply(modifier='Smooth')
B.data.polygons.foreach_set('use_smooth',[True]*len(B.data.polygons)); print('body now',len(B.data.vertices),'points',sum(len(f.vertices)-2 for f in B.data.polygons),'triangles')
s=sc.display.shading; sc.render.engine='BLENDER_WORKBENCH'; s.light='STUDIO'; s.color_type='SINGLE'; s.show_cavity=True; s.show_object_outline=False; sc.render.image_settings.file_format='PNG'; sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'
cm=bpy.data.cameras.new('c'); cm.type='ORTHO'; cm.clip_end=1e5; k=bpy.data.objects.new('c',cm); sc.collection.objects.link(k); sc.camera=k
def shot(n,t,off,size,res): cm.ortho_scale=size; t=V(t); off=V(off); k.location=t+off; k.rotation_euler=(-off).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x,sc.render.resolution_y=res; sc.render.filepath=OUT+'/'+n+'.png'; bpy.ops.render.render(write_still=True)
bpy.data.objects['Tail'].hide_render=True
shot('s_side',(0,27,85),(-900,0,0),214,(1200,980))
shape.stance(arm); bpy.context.view_layer.update(); shot('s_stance',(0,10,93),(-900,330,40),200,(1200,960)); shot('s_front',(0,10,93),(-250,900,60),200,(900,960)); shot('s_back',(0,-20,80),(-350,-900,60),170,(900,960)); shot('s_head',(0,82,160),(-900,500,0),66,(900,900))
