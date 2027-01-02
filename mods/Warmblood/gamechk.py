# Compares the new horse files with the ones the game uses now. blender -b --factory-startup -P gamechk.py -- <new folder> <old folder> <blender addons folder>
import sys,numpy as np; sys.dont_write_bytecode=True; N,O,A=sys.argv[sys.argv.index('--')+1:][:3]; sys.path.insert(0,A); import addon_utils; addon_utils.enable('io_scene_nifly'); from io_scene_nifly.pyn import pynifly as P
bad=[]; old={}
def xf(t): return np.array([*t.translation,*[c for r in t.rotation for c in r],t.scale])
for f in('horse.nif','horsemane.nif'):
    o=P.NifFile(O+'/'+f); n=P.NifFile(N+'/'+f); print('==',f,n.game,'root',n.rootName if hasattr(n,'rootName') else '','shapes',[s.name for s in n.shapes],'was',[s.name for s in o.shapes]); ref={}
    for s in o.shapes:
        for b in s.bone_names: ref[b]=xf(s.get_shape_skin_to_bone(b))
    if f=='horsemane.nif': [ref.setdefault(k,v) for k,v in old.items()]
    old=dict(ref); on={k:xf(v.transform) for k,v in o.nodes.items()}
    for s in n.shapes:
        w=np.zeros(len(s.verts)); mx=np.zeros(len(s.verts),int)
        for b,l in s.bone_weights.items():
            for i,x in l: w[i]+=x; mx[i]+=1
        d=[(b,float(np.abs(xf(s.get_shape_skin_to_bone(b))-ref[b]).max())) for b in s.bone_names if b in ref]; miss=[b for b in s.bone_names if b not in ref]; p=s.shader.properties; v=np.array(s.verts); nn=np.array(s.normals); alp=(s.alpha_property.properties.flags,s.alpha_property.properties.threshold) if s.has_alpha_property else None
        print('  ',s.name,s.blockname,len(v),'v',len(s.tris),'t',len(s.bone_names),'bones; weights',w.min().round(3),w.max().round(3),'most per point',mx.max(),'; bone placement off by',round(max([x for _,x in d] or [0]),4),'new bones',miss,'; parts',[q.id for q in s.partitions],'; flags',hex(p.Shader_Flags_1),hex(p.Shader_Flags_2),'type',p.Shader_Type,'gloss',p.Glossiness,'spec',p.Spec_Str,[round(c,2) for c in p.Spec_Color],'alpha',alp,'; box',v.min(0).round(1).tolist(),v.max(0).round(1).tolist(),'; normals',np.linalg.norm(nn,axis=1).min().round(2) if len(nn) else None,'colours',(np.array(s.colors).min(0).round(2).tolist(),np.array(s.colors).max(0).round(2).tolist()) if s.colors else None,'\n      ',{k:x for k,x in s.textures.items() if x})
        if w.min()<.98 or w.max()>1.02 or mx.max()>4: bad.append((f,s.name,'weights'))
        if d and max(x for _,x in d)>.02: bad.append((f,s.name,'bones moved',[q for q in d if q[1]>.02][:4]))
        if bool(s.colors)!=bool(p.Shader_Flags_2&0x20): bad.append((f,s.name,'colour switch'))
        if miss: bad.append((f,s.name,'unknown bones',miss))
        if len(v)>65000 or len(s.tris)>65000: bad.append((f,s.name,'too big'))
    if f=='horse.nif' and [s.name for s in n.shapes]!=[s.name for s in o.shapes]: bad.append((f,'order'))
print('ALL GOOD' if not bad else 'PROBLEMS %s'%bad)
