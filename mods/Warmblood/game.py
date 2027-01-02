# Turns the finished horse into the files Skyrim loads. blender -b --factory-startup -Y <warmblood.blend> -P game.py -- <original horse .blend> <out folder> <blender addons folder>
import bpy,sys,os,numpy as np; sys.dont_write_bytecode=True; ORI,OUT,ADD=sys.argv[sys.argv.index('--')+1:][:3]; sys.path.insert(0,ADD); import addon_utils; addon_utils.enable('io_scene_nifly'); os.makedirs(OUT,exist_ok=True)
D=bpy.data; arm=D.objects['Scene Root:ARMATURE']; root=D.objects['Scene Root:ROOT']; sc=bpy.context.scene
for b in arm.pose.bones: b.matrix_basis.identity()
with D.libraries.load(ORI) as (a,b): b.materials=[m for m in a.materials if m in('Body.Mat','Eye.Mat','Tail.Mat')]
M={m.name.split('.0')[0]:m for m in b.materials}; old=D.objects['Tail']; keys={k:old[k] for k in old.keys()}; old.name='OldTail'
def tidy(o,name,mat,part):
    o.name=name; o.data.name=name; o.hide_viewport=o.hide_render=False; o.data.materials.clear(); o.data.materials.append(mat)
    for k,v in keys.items():
        if k!='pynNodeName': o[k]=v
    o['pynNodeName']=name; o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
    for g in [g for g in o.vertex_groups if g.name.startswith('SBP')]: o.vertex_groups.remove(g)
    o.vertex_groups.new(name=part).add(list(range(len(o.data.vertices))),1.,'REPLACE')
# the solid patch of the game's hair picture, for anything that must not have holes
hi=next(n.image for n in M['Tail.Mat'].node_tree.nodes if n.type=='TEX_IMAGE' and 'Diffuse' in n.name); W,H=hi.size; a=np.empty(W*H*4,np.float32); hi.pixels.foreach_get(a); al=(a.reshape(H,W,4)[...,3]>.62).astype(float); I=np.pad(al,((1,0),(1,0))).cumsum(0).cumsum(1); w,h=18,110; s=(I[h:,w:]-I[:-h,w:]-I[h:,:-w]+I[:-h,:-w])/(w*h); y,x=np.unravel_index(s.argmax(),s.shape); SOL=((x+1)/W,(y+1)/H,(w-2)/W,(h-2)/H); print('solid hair patch',[round(v,3) for v in SOL],'filled',round(float(s.max()),3))
tri=lambda t: np.abs((np.asarray(t)%2)-1)
def uvs(o): u=np.empty(len(o.data.loops)*2,np.float32); o.data.uv_layers[0].data.foreach_get('uv',u); return u.reshape(-1,2)
def setuv(o,u): o.data.uv_layers[0].data.foreach_set('uv',u.astype(np.float32).ravel())
T=D.objects['Warmblood Tail']; u=uvs(T); nl=len(u); lp=np.array([p.loop_total for p in T.data.polygons]); core=8*11*4    # the dark heart was made first
k=np.floor(u[core:,0]*6).clip(0,5).astype(int); f=u[core:,0]*6-k; win=np.array([(.006,.108),(.108,.215),(.25,.345),(.345,.452),(.03,.14),(.29,.40)]); z=u.copy(); z[core:,0]=win[k,0]+(win[k,1]-win[k,0])*f; z[core:,1]=.965-.80*(1-u[core:,1]); z[:core,0]=SOL[0]+SOL[2]*tri(u[:core,0]*9); z[:core,1]=SOL[1]+SOL[3]*tri(u[:core,1]*9); setuv(T,z); tidy(T,'Tail',M['Tail.Mat'],'SBP_30_HEAD')
B=D.objects['Body']; E=D.objects['Eye']; tidy(B,'Body',M['Body.Mat'],'SBP_30_HEAD'); tidy(E,'Eye',M['Eye.Mat'],'SBP_30_HEAD')
# warmbloods have clean legs, but the game's coat list counts a feathering piece, so keep an unseen speck of one inside the body
me=D.meshes.new('Feathering'); me.from_pydata([(0,0,100),(.01,0,100),(0,.01,100)],[],[(0,1,2)]); q=me.uv_layers.new(name='UVMap'); F=D.objects.new('Feathering',me); sc.collection.objects.link(F); F.parent=root; m=F.modifiers.new('Armature','ARMATURE'); m.object=arm; tidy(F,'Feathering',M['Tail.Mat'],'SBP_30_HEAD'); F.vertex_groups.new(name='HorseSpine2').add([0,1,2],1.,'REPLACE')
# braids: knots are solid, the combed hair under them is see-through at the edges
BR,FO=D.objects['Warmblood Braids'],D.objects['Warmblood Forelock']
for o in(BR,FO):
    u=uvs(o); fan=np.repeat([p.material_index==2 for p in o.data.polygons],[p.loop_total for p in o.data.polygons]); z=u.copy(); z[:,0]=np.where(fan,.028+.072*tri(u[:,0]*2.4),SOL[0]+SOL[2]*tri(u[:,0]*4/.75)); z[:,1]=np.where(fan,.985-.16*np.minimum(u[:,1],.35)/.35-.18*np.maximum(u[:,1]-.35,0),SOL[1]+SOL[3]*tri(u[:,1]*1.6)); 
    ft=np.repeat([np.mean([u[l,1] for l in p.loop_indices]) for p in o.data.polygons],[p.loop_total for p in o.data.polygons]); so=fan&(ft>.2)   # only the outermost fringe is see-through; the combed hair above it is solid
    z[so,0]=SOL[0]+SOL[2]*tri(u[so,0]*9); z[so,1]=SOL[1]+SOL[3]*np.clip(u[so,1],0,1); ff=fan&~so; z[ff,1]=.985-.22*np.clip(u[ff,1]/.2,0,1); setuv(o,z)
with bpy.context.temp_override(object=BR,active_object=BR,selected_objects=[BR,FO],selected_editable_objects=[BR,FO]): bpy.ops.object.join()
tidy(BR,'Mane',M['Tail.Mat'],'SBP_60_MOD_MISC2')
for o in(B,E,F,T,BR):
    if o in(T,BR):   # soft shading between the strands, so the weave shows
        c=o.data.color_attributes['Shade']; a=np.empty(len(c.data)*4,np.float32); c.data.foreach_get('color',a); a=a.reshape(-1,4); a[:,:3]=np.clip(a[:,:3]/np.percentile(a[:,0],97),.18,1); a[:,3]=1; c.data.foreach_set('color',a.ravel())
    else:
        for c in list(o.data.color_attributes): o.data.color_attributes.remove(c)
    print(o.name,len(o.data.vertices),'points',sum(len(p.vertices)-2 for p in o.data.polygons),'triangles')
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/game.blend',copy=True,compress=True)
op=bpy.ops.export_scene.pynifly; P={p.identifier:p for p in op.get_rna_type().properties}; mine=[B,E,F,T,BR]
def out(name,objs):
    for o in sc.objects: o.select_set(False)
    for o in mine: o.hide_viewport=o not in objs   # the exporter takes every visible piece
    for o in objs: o.hide_viewport=False; o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; kw={'filepath':OUT+'/'+name}
    if 'target_game' in P: kw['target_game']='SKYRIMSE'
    for q in('chargen_ext','export_animations','write_bodytri','write_tris','export_modifiers','export_pose','preserve_hierarchy'):
        if q in P and P[q].type=='BOOLEAN': kw[q]=False
    print(name,op(**kw),os.path.getsize(OUT+'/'+name) if os.path.exists(OUT+'/'+name) else 'MISSING')
arm.hide_viewport=False; arm.hide_set(False); out('horse.nif',[B,E,F,T]); out('horsemane.nif',[BR])
