# Memanggang pohon foto (Poly Haven, CC0) menjadi atlas pandangan setengah bola: cahaya matahari dan cahaya langit terpisah.
import bpy,sys,os,time,math,numpy as np
from mathutils import Vector,Matrix
R='/home/claude/dunia/repo/'
SUN=Vector((-.70,-.24,.62)).normalized()  # Blender: x kanan, y ke belakang (z dunia = -y), z atas
def quiet(f,*a,**k):
    o=os.dup(1);n=os.open('/dev/null',os.O_WRONLY);os.dup2(n,1)
    try:return f(*a,**k)
    finally:os.dup2(o,1);os.close(o);os.close(n)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.use_denoising=False;c.max_bounces=6;c.diffuse_bounces=3;c.transmission_bounces=4;c.transparent_max_bounces=24;c.sample_clamp_indirect=4;c.use_adaptive_sampling=False;c.pixel_filter_type='BLACKMAN_HARRIS';s.render.use_persistent_data=True;s.render.film_transparent=True;s.view_settings.view_transform='Raw';s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='16'
    w=bpy.data.worlds.new('W');s.world=w;w.use_nodes=True;return s
def load(f,rot=0,sc=1):
    quiet(bpy.ops.import_scene.gltf,filepath=R+f);O=[o for o in bpy.data.objects if o.type=='MESH']
    for o in O:
        o.matrix_world=Matrix.Rotation(rot,4,'Z')@Matrix.Scale(sc,4)@o.matrix_world
    return O
def leafy(m,tr=.38,tint=(1,1,1),gain=1.):
    # daun: pantulan + tembus cahaya; alfa tetap dari tekstur
    nt=m.node_tree;P=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not P:return
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');bc=P.inputs['Base Color'];src=bc.links[0].from_socket if bc.links else None;al=P.inputs['Alpha'].links[0].from_socket if P.inputs['Alpha'].links else None;nm=P.inputs['Normal'].links[0].from_socket if P.inputs['Normal'].links else None
    N=nt.nodes.new;L=nt.links.new;mx=N('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1
    if src:L(src,mx.inputs[6])
    mx.inputs[7].default_value=(tint[0]*gain,tint[1]*gain,tint[2]*gain,1);col=mx.outputs[2]
    d=N('ShaderNodeBsdfDiffuse');t=N('ShaderNodeBsdfTranslucent');g=N('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.45;L(col,d.inputs[0]);tc=N('ShaderNodeMix');tc.data_type='RGBA';tc.blend_type='MULTIPLY';tc.inputs[0].default_value=1;L(col,tc.inputs[6]);tc.inputs[7].default_value=(1.25,1.35,.55,1);L(tc.outputs[2],t.inputs[0])
    if nm:L(nm,d.inputs['Normal'])
    a=N('ShaderNodeMixShader');a.inputs[0].default_value=tr;L(d.outputs[0],a.inputs[1]);L(t.outputs[0],a.inputs[2]);b=N('ShaderNodeMixShader');b.inputs[0].default_value=.035;L(a.outputs[0],b.inputs[1]);L(g.outputs[0],b.inputs[2]);last=b
    if al:
        x=N('ShaderNodeBsdfTransparent');c=N('ShaderNodeMixShader');th=N('ShaderNodeMath');th.operation='GREATER_THAN';th.inputs[1].default_value=.35;L(al,th.inputs[0]);L(th.outputs[0],c.inputs[0]);L(x.outputs[0],c.inputs[1]);L(b.outputs[0],c.inputs[2]);last=c
    L(last.outputs[0],out.inputs['Surface'])
def light(s,mode):
    for o in [o for o in bpy.data.objects if o.type=='LIGHT']:bpy.data.objects.remove(o)
    b=s.world.node_tree.nodes['Background'];nt=s.world.node_tree
    for l in list(b.inputs[0].links):nt.links.remove(l)
    if mode in('sun','both'):
        l=bpy.data.lights.new('S','SUN');l.energy=math.pi if mode=='sun' else 4.2;l.angle=.0093*2;l.color=(1,1,1) if mode=='sun' else (1,.92,.8);o=bpy.data.objects.new('S',l);s.collection.objects.link(o);o.rotation_euler=SUN.to_track_quat('Z','Y').to_euler()
    if mode=='sun':b.inputs[0].default_value=(0,0,0,1);b.inputs[1].default_value=0
    else:
        # langit putih di atas, pantulan tanah redup kehijauan di bawah
        tc=nt.nodes.new('ShaderNodeTexCoord');se=nt.nodes.new('ShaderNodeSeparateXYZ');rp=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(tc.outputs['Generated'],se.inputs[0]);mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1;mr.inputs[2].default_value=1;nt.links.new(se.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],rp.inputs[0]);e=rp.color_ramp.elements;e[0].position=.42;e[0].color=(.10,.13,.06,1);e[1].position=.56;e[1].color=(1,1,1,1) if mode=='sky' else (.62,.78,1,1);nt.links.new(rp.outputs[0],b.inputs[0]);b.inputs[1].default_value=1
def cam(s,c,rad,d):
    k=bpy.data.objects.get('K')
    if not k:
        q=bpy.data.cameras.new('K');q.type='ORTHO';k=bpy.data.objects.new('K',q);s.collection.objects.link(k);s.camera=k
    k.data.ortho_scale=2*rad;k.data.clip_end=200;d=Vector(d).normalized();k.location=c+d*(rad*4)
    # sumbu atas konsisten dengan yang dipakai shader: turunan arah pandang terhadap sumbu tegak dunia
    up=Vector((0,0,1)) if abs(d.z)<.9999 else Vector((0,1,0));r=up.cross(d).normalized();u=d.cross(r).normalized();k.matrix_world=Matrix.Translation(k.location)@Matrix((r,u,d)).transposed().to_4x4();return r,u,d
def shot(s,n,spp):
    s.render.resolution_x=s.render.resolution_y=n;s.cycles.samples=spp;p='/tmp/_s%d.exr'%os.getpid();s.render.filepath=p;quiet(bpy.ops.render.render,write_still=True);im=bpy.data.images.load(p,check_existing=False);a=np.empty(n*n*4,'f4');im.pixels.foreach_get(a);bpy.data.images.remove(im);return a.reshape(n,n,4)[::-1]
def srgb(x):x=np.clip(x,0,None);return np.where(x<.0031308,x*12.92,1.055*np.power(x,1/2.4)-.055)
