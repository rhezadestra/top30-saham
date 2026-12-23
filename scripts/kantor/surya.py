# Panggang ulang HANYA pantulan matahari ('s') dari office.blend: dua matahari (pagi dari kanan, sore dari kiri), lalu ekspor ulang glb.
import bpy,time,math,numpy as np,os,sys;sys.path.insert(0,'/home/claude/mk');import people as PP
from mathutils import Vector
T0=time.time();log=lambda *a:print(round(time.time()-T0),*a,flush=True)
bpy.ops.wm.open_mainfile(filepath='/home/claude/mk/out2/office.blend');sc=bpy.context.scene;VL=bpy.context.view_layer;O=bpy.data.objects;LM,VX,EM,GL=O['LM'],O['VX'],O['EM'],O['GL'];RES=2048;SP=96
print([o.name for o in O if o.type=='LIGHT'][:20],sc.world.name)
for o in O:
    if o.type=='LIGHT': o.hide_render=True
bg=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[1].default_value=0
ES={}
for m in bpy.data.materials:
    if m.name.startswith(('e_','SCR_','RACK')) and m.node_tree:
        b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if b: ES[m.name]=b.inputs['Emission Strength'].default_value;b.inputs['Emission Strength'].default_value=0
for d in((.70,-.36,.62),(-.70,-.36,.56)):
    l=bpy.data.lights.new('S','SUN');l.energy=2.6;l.angle=.01;so=O.new('S2',l);sc.collection.objects.link(so);so.rotation_euler=Vector(d).normalized().to_track_quat('Z','Y').to_euler()
img=bpy.data.images.new('LMI',RES,RES,float_buffer=True,alpha=False);LM.data.uv_layers.active=LM.data.uv_layers['LMUV'];TN=[]
for m in LM.data.materials:
    n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=img;m.node_tree.nodes.active=n;n.select=True;TN.append((m,n))
sc.render.engine='CYCLES';sc.cycles.use_denoising=False;sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=5;sc.cycles.sample_clamp_indirect=6
ATT=VX.data.color_attributes.new(name='bk',type='FLOAT_COLOR',domain='POINT');VX.data.color_attributes.active_color=ATT
pf={'INDIRECT'};sc.cycles.samples=SP;bpy.ops.object.select_all(action='DESELECT');LM.select_set(True);VL.objects.active=LM;PP.quiet(bpy.ops.object.bake,type='DIFFUSE',pass_filter=pf,target='IMAGE_TEXTURES',margin=6)
a=np.empty(RES*RES*4,'f');img.pixels.foreach_get(a);np.save('out2/lm_s.npy',a.reshape(RES,RES,4)[::-1,:,:3].astype('f2'));log('lm s',float(a.mean()))
sc.cycles.samples=SP*3;bpy.ops.object.select_all(action='DESELECT');VX.select_set(True);VL.objects.active=VX;PP.quiet(bpy.ops.object.bake,type='DIFFUSE',pass_filter=pf,target='VERTEX_COLORS')
n=len(VX.data.vertices);c=np.empty(n*4,'f');VX.data.color_attributes['bk'].data.foreach_get('color',c);c=c.reshape(n,4)[:,:3].copy();log('vx s',float(c.mean()))
VX.data.color_attributes.remove(VX.data.color_attributes['bk']);VX.data.attributes['_irs'].data.foreach_set('vector',c.astype('f').ravel())
for m,n in TN: m.node_tree.nodes.remove(n)
for k,v in ES.items(): next(x for x in bpy.data.materials[k].node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=v
LM.data.uv_layers.active=LM.data.uv_layers['UVMap'];LM.data.uv_layers['UVMap'].active_render=True
bpy.ops.object.select_all(action='DESELECT')
for o in [LM,VX,EM,GL]+[o for o in O if o.type=='MESH' and any(m and m.name.startswith(('SCR_','RACK')) for m in o.data.materials) and o not in(LM,VX,EM,GL)]: o.select_set(True)
print(len(bpy.context.selected_objects));PP.quiet(bpy.ops.export_scene.gltf,filepath='/home/claude/mk/out2/office.glb',export_format='GLB',use_selection=True,export_attributes=True,export_image_format='JPEG',export_yup=True,export_apply=False);log('glb',os.path.getsize('out2/office.glb')/1e6)
