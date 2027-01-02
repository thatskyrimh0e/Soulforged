# Turns the shapes into Blender objects.
import bpy,numpy as np,os
def image(name,arr,path,srgb,alpha=None):
    n=arr.shape[0]; a=np.ones((n,n,4),np.float32); v=arr.astype(np.float32); a[...,:3]=np.where(v<=.0031308,v*12.92,1.055*np.clip(v,0,1)**(1/2.4)-.055) if srgb else v
    a[...,3]=1 if alpha is None else alpha
    im=bpy.data.images.new(name,n,n,alpha=alpha is not None); im.colorspace_settings.name='sRGB' if srgb else 'Non-Color'; im.pixels.foreach_set(a.ravel()); im.filepath_raw=path; im.file_format='PNG'; im.save(); return im
def material(d,hair):
    col,nr,al=hair(); c=image('ButtonBraid_Hair',col,d+'/ButtonBraid_Hair.png',True); n=image('ButtonBraid_Hair_n',nr,d+'/ButtonBraid_Hair_n.png',False); e=image('ButtonBraid_Mane',col,d+'/ButtonBraid_Mane.png',True,al); out=[]
    for nm in('ButtonBraid.Hair','ButtonBraid.Thread','ButtonBraid.ManeHair'):
        m=bpy.data.materials.new(nm); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=(.65 if 'Mane' in nm else .46) if 'Hair' in nm else .8; b.inputs['Base Color'].default_value=(.035,.018,.010,1)
        if 'Hair' in nm:
            t=N.new('ShaderNodeTexImage'); t.image=e if 'Mane' in nm else c; vc=N.new('ShaderNodeVertexColor'); vc.layer_name='Shade'; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1; L.new(t.outputs['Color'],mx.inputs[6]); L.new(vc.outputs['Color'],mx.inputs[7]); L.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value=.10 if 'Mane' in nm else .20; 'Mane' in nm and L.new(t.outputs['Alpha'],b.inputs['Alpha']); t2=N.new('ShaderNodeTexImage'); t2.image=n; nm_=N.new('ShaderNodeNormalMap'); nm_.inputs['Strength'].default_value=.9; L.new(t2.outputs['Color'],nm_.inputs['Color']); L.new(nm_.outputs['Normal'],b.inputs['Normal'])
        out.append(m)
    return out
def add(name,g,mats,coll):
    me=bpy.data.meshes.new(name); me.from_pydata(g['v'].tolist(),[],g['f']); uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',np.array([c for f in g['uv'] for c in f],np.float32).ravel()); ca=me.color_attributes.new('Shade','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.c_[g['c'],g['c'],g['c'],np.ones(len(g['c']))].astype(np.float32).ravel()); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index',g['m']); me.polygons.foreach_set('use_smooth',[True]*len(g['f'])); me.update(); o=bpy.data.objects.new(name,me); coll.objects.link(o); return o
