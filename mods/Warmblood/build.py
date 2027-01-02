# blender -b --factory-startup -Y <horse.blend> -P build.py -- <folder for textures> <new.blend> [--draft]
import bpy,sys,os,math,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True; sys.path[:0]=[HERE,os.path.join(HERE,'..','HorseButtonBraids')]
import shape; from mathutils import Vector as V
AR=sys.argv[sys.argv.index('--')+1:]; OUT,NEW=AR[:2]; DR='--draft' in AR; assert not os.path.exists(NEW),'already there'; os.makedirs(OUT,exist_ok=True); sc=bpy.context.scene; B=bpy.data.objects['Body']; E=bpy.data.objects['Eye']; arm=bpy.data.objects['Scene Root:ARMATURE']
for n in('Braids_Traditional','Braids_Hunter','Braids_rosette_OLD','Forelock','ButtonBraids','ButtonForelock'):
    if n in bpy.data.objects: bpy.data.objects[n].hide_render=bpy.data.objects[n].hide_viewport=True
def P(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3).astype(float)
def put(o,p): o.data.vertices.foreach_set('co',np.asarray(p,np.float32).ravel()); o.data.update()
import bmesh
for o in(B,E):
    if o.data.shape_keys: o.shape_key_clear()
bm=bmesh.new(); bm.from_mesh(B.data); n0=len(bm.verts); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.004); 
def gaps(): return [e for e in bm.edges if e.is_boundary and all(v.co.z>12 and v.co.y<88 for v in e.verts)]   # open seams on the trunk, neck and legs (the mouth, eyes and soles are meant to be open)
g0=len(gaps())
for d in(.05,.2,.6,1.2):   # sew the two halves together, closest pairs first
    vs=list({v for e in gaps() for v in e.verts})
    if vs: bmesh.ops.remove_doubles(bm,verts=vs,dist=d)
if gaps():
    L=bm.loops.layers.uv.active; r=bmesh.ops.holes_fill(bm,edges=gaps(),sides=40); fs=r['faces']
    for f in fs:
        for l in f.loops:
            near=[k for k in l.vert.link_loops if k.face not in fs]
            if near: l[L].uv=near[0][L].uv
    bmesh.ops.triangulate(bm,faces=fs)
print('open seam edges',g0,'->',len(gaps())); print('joined',n0,'->',len(bm.verts)); bm.to_mesh(B.data); bm.free()
p=P(B); w=shape.Warp(p); q=p.copy(); off=.18; put(B,w(p-[off,0,0])); put(E,w(P(E)-[off,0,0]))
with bpy.context.temp_override(object=B,active_object=B,selected_objects=[B]):
    m=B.modifiers.new('Smooth','SUBSURF'); m.levels=m.render_levels=1; m.boundary_smooth='PRESERVE_CORNERS'; bpy.ops.object.modifier_move_to_index(modifier='Smooth',index=0); bpy.ops.object.modifier_apply(modifier='Smooth')
B.data.polygons.foreach_set('use_smooth',[True]*len(B.data.polygons)); print('body now',len(B.data.vertices),'points',sum(len(f.vertices)-2 for f in B.data.polygons),'triangles')

# iron the chest smooth: every point eases toward its neighbours, strongest at the front, fading out into neck, shoulder and legs
me=B.data; p=P(B); ed=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2); dg=np.bincount(ed.ravel(),minlength=len(p))[:,None]; SM=shape.sm
k=(SM(36,50,p[:,1])*SM(66,76,p[:,2])*SM(122,104,p[:,2])*(p[:,1]<88))[:,None]; q0=p.copy()
for i in range(70): A=np.zeros_like(p); np.add.at(A,ed[:,0],p[ed[:,1]]); np.add.at(A,ed[:,1],p[ed[:,0]]); p=p+(A/dg-p)*k*(.55 if i%2==0 else -.50)   # in, then almost all the way back out, so it does not shrink
put(B,p); print('chest smoothed, largest move',round(float(np.linalg.norm(p-q0,axis=1).max()),2))
# spread each neck bone's pull more gently along the crest, so the braids fan out instead of bunching
me=B.data; p=P(B); nvx=len(p); gs=[g for g in B.vertex_groups if g.name.startswith('Horse') and ('Neck' in g.name or 'Spine' in g.name or 'Mane' in g.name or 'Scull' in g.name or 'Scapula' in g.name)]; ix={g.index:k for k,g in enumerate(gs)}; M=np.zeros((nvx,len(gs)))
for v in me.vertices:
    for a in v.groups:
        if a.group in ix: M[v.index,ix[a.group]]=a.weight
ed=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2); dg=np.bincount(ed.ravel(),minlength=nvx)[:,None]; k=(shape.sm(26,42,p[:,1])*shape.sm(93,84,p[:,1])*shape.sm(104,124,p[:,2]+.25*(50-p[:,1])))[:,None]; M0=M.copy()
for _ in range(60): A=np.zeros_like(M); np.add.at(A,ed[:,0],M[ed[:,1]]); np.add.at(A,ed[:,1],M[ed[:,0]]); M=M*(1-.6*k)+.6*k*A/dg
M*=M0.sum(1,keepdims=True)/np.maximum(M.sum(1,keepdims=True),1e-9); ch=np.nonzero(np.abs(M-M0).max(1)>1e-4)[0]
for i in ch.tolist():
    for g in gs: g.remove([i])
    for j in np.nonzero(M[i]>.004)[0]: gs[j].add([i],float(M[i,j]),'REPLACE')
print('neck softened at',len(ch),'points')
import bmesh; bm=bmesh.new(); bm.from_mesh(B.data); bm.verts.ensure_lookup_table(); seen=set()   # seat the separate soles up inside the hoof edge
for v0 in bm.verts:
    if v0.index in seen: continue
    st=[v0]; seen.add(v0.index); g=[]
    while st:
        v=st.pop(); g.append(v)
        for e in v.link_edges:
            o=e.other_vert(v)
            if o.index not in seen: seen.add(o.index); st.append(o)
    if max(v.co.z for v in g)<2.2 and len(g)<200:
        c=sum((v.co for v in g),V())/len(g)
        for v in g: v.co=c+(v.co-c)*.90; v.co.z+=.55
bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(B.data); bm.free(); me=B.data; me.update()
import coat,tail,braids,put as pt; p=P(B); nv=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('normal',nv); nv=nv.reshape(-1,3); F=np.empty(len(me.polygons)*3,np.int32); me.polygons.foreach_get('vertices',F); F=F.reshape(-1,3); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,3,2)
W,H=(2048,1024) if DR else (4096,2048); im={n.name:n.image for n in B.material_slots[0].material.node_tree.nodes if n.type=='TEX_IMAGE'}
def get(i): j=i.copy(); j.scale(W,H); a=np.empty(W*H*4,np.float32); j.pixels.foreach_get(a); bpy.data.images.remove(j); return a.reshape(H,W,4)[...,:3]
od=get(im['Diffuse_Texture']); od=np.where(od<=.04045,od/12.92,((od+.055)/1.055)**2.4); col,nn,spec,ok=coat.paint(p,nv,F,uv,od,get(im['Normal_Texture']),W,H); print('coat painted, covers',round(float(ok.mean()),3))
def image(name,a,srgb,alpha=None):
    h,w=a.shape[:2]; o=np.ones((h,w,4),np.float32); v=np.clip(a,0,1).astype(np.float32); o[...,:3]=np.where(v<=.0031308,v*12.92,1.055*v**(1/2.4)-.055) if srgb else v
    if alpha is not None: o[...,3]=alpha
    i=bpy.data.images.new(name,w,h,alpha=alpha is not None); i.colorspace_settings.name='sRGB' if srgb else 'Non-Color'; i.alpha_mode='CHANNEL_PACKED'; i.pixels.foreach_set(o.ravel()); i.filepath_raw=OUT+'/'+name+'.png'; i.file_format='PNG'; i.save(); i.pack(); return i
def mat(name,c,n=None,rough=.5,spec=.3,alpha=False,shade=None,tint=None,ns=1.,flip=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; t=N.new('ShaderNodeTexImage'); t.image=c; o=t.outputs['Color']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    if shade or tint:
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs['Factor'].default_value=1; L.new(o,x.inputs[6]); o=x.outputs[2]
        if shade: a=N.new('ShaderNodeVertexColor'); a.layer_name='Shade'; L.new(a.outputs['Color'],x.inputs[7])
        else: x.inputs[7].default_value=(*tint,1)
    L.new(o,b.inputs['Base Color'])
    if alpha: L.new(t.outputs['Alpha'],b.inputs['Alpha'])
    if n:
        t2=N.new('ShaderNodeTexImage'); t2.image=n; k=N.new('ShaderNodeNormalMap'); k.inputs['Strength'].default_value=ns; o=t2.outputs['Color']
        if flip: c2=N.new('ShaderNodeRGBCurve'); q=c2.mapping.curves[1]; q.points[0].location=(0,1); q.points[1].location=(1,0); c2.mapping.update(); L.new(o,c2.inputs['Color']); o=c2.outputs['Color']
        L.new(o,k.inputs['Color']); L.new(k.outputs['Normal'],b.inputs['Normal'])
    return m
def setmat(o,ms): o.data.materials.clear(); [o.data.materials.append(m) for m in ms]
cm=image('Warmblood_Bay',col,True); nm=image('Warmblood_Bay_n',nn,False,spec); setmat(B,[mat('Warmblood.Coat',cm,nm,.50,.32,flip=True,ns=.9)])
ei=next(n.image for n in E.material_slots[0].material.node_tree.nodes if n.type=='TEX_IMAGE' and 'Diffuse' in n.name); setmat(E,[mat('Warmblood.Eye',ei,None,.04,.9,tint=(.42,.27,.17))])
coll=bpy.data.collections.new('Warmblood Hair'); sc.collection.children.link(coll)
def bind(o,W_):
    G={}
    for v,ws in enumerate(W_):
        ws=sorted(ws,key=lambda t:-t[1])[:4]; t=sum(x for _,x in ws)
        for n,x in ws:
            if x/t>.004: G.setdefault(n,[]).append((v,x/t))
    for n,Q in G.items(): g=o.vertex_groups.new(name=n); [g.add([v],x,'REPLACE') for v,x in Q]
    o.parent=B.parent; o.matrix_parent_inverse=B.parent.matrix_world.inverted(); m=o.modifiers.new('Armature','ARMATURE'); m.object=arm
hc,ha,_=tail.hair(); g=tail.make(); o=pt.add('Warmblood Tail',g,[mat('Warmblood.Tail',image('Warmblood_Tail',hc,True,ha),None,.42,.25,alpha=True,shade=True)],coll); bind(o,g['w']); print('tail triangles',sum(len(f)-2 for f in g['f']))
from mathutils.bvhtree import BVHTree; from mathutils.interpolate import poly_3d_calc
Pv=[V(a) for a in p]; T=BVHTree.FromPolygons(Pv,F.tolist()); gn={x.index:x.name for x in B.vertex_groups}; GW=[{gn[a.group]:a.weight for a in v.groups if a.weight>0 and gn[a.group].startswith('Horse')} for v in me.vertices]
def hit(x,y): return T.ray_cast(V((x,y,400)),V((0,0,-1)))[0].z
def S(x,y): z=max(np.mean([hit(x+a,y+b) for a in(-.3,0,.3) for b in(-.5,0,.5)]),hit(x,y)); d=.8; return np.array((x,y,z)),braids.un(np.array((-(hit(x+d,y)-hit(x-d,y))/(2*d),-(hit(x,y+d)-hit(x,y-d))/(2*d),1.)))
def Wt(q):
    q,_,i,_=T.find_nearest(V(q)); o={}
    for a,c in zip(F[i],poly_3d_calc([Pv[a] for a in F[i]],q)):
        for n,x in GW[a].items(): o[n]=o.get(n,0)+x*c
    return o
hm=pt.material(OUT,braids.hair); tot=0
for name,feet,seed in(('Warmblood Braids',braids.spacing(34,90,S,12,2.0,1.6),4),('Warmblood Forelock',[(99.2,1.55,3.4,2.6,.0)],9)):
    g=braids.make(S,feet,seed,lite=True); g['c']=g['c']*.62; o=pt.add(name,g,hm,coll); FW=[Wt(i[0]) for i in g['info']]; ws=[]
    for v,(i,k) in enumerate(g['w']): a=Wt(g['v'][v]) if k<.999 else {}; ws.append([(n,(1-k)*a.get(n,0)+k*FW[i].get(n,0)) for n in set(a)|set(FW[i])])
    bind(o,ws); tot+=sum(len(f)-2 for f in g['f'])
print('braid triangles',tot); bpy.data.objects['Tail'].hide_render=bpy.data.objects['Tail'].hide_viewport=True
for i in bpy.data.images:
    if i.name.startswith('ButtonBraid') and not i.packed_file: i.pack()
bm=bmesh.new(); bm.from_mesh(me); op=[e for e in bm.edges if e.is_boundary and all(v.co.z>12 and v.co.y<88 for v in e.verts)]; print('open edges left on the finished body',len(op),[tuple(round(x,1) for x in e.verts[0].co) for e in op[:6]]); bm.free()
bad=sum(1 for v in me.vertices if not v.groups); print('points without a bone',bad)
bpy.ops.wm.save_as_mainfile(filepath=NEW,copy=True,compress=True); print('saved',NEW,os.path.getsize(NEW))
