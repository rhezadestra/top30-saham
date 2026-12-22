import sys,time,json;T0=time.time()
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from office import *
import people as PP
SP=int(sys.argv[1]) if len(sys.argv)>1 else 64;RES=int(sys.argv[2]) if len(sys.argv)>2 else 2048
shell();rooms();probes();LI=lights();finish();sc=bpy.context.scene;VL=bpy.context.view_layer;log=lambda *a:print(round(time.time()-T0),*a,flush=True)
def join(L,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    VL.objects.active=L[0];PP.quiet(bpy.ops.object.join);o=VL.objects.active;o.name=name;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);return o
G={k:[o for o in OBJ if o['k']==k] for k in('lm','v','em','gl','scr')};log({k:len(v) for k,v in G.items()})
LM=join(G['lm'],'LM');VX=join(G['v'],'VX');EM=join(G['em'],'EM');GL=join(G['gl'],'GL')
for o in G['scr']:
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);VL.objects.active=o;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
# UV peta cahaya
bpy.ops.object.select_all(action='DESELECT');LM.select_set(True);VL.objects.active=LM;l=LM.data.uv_layers.new(name='LMUV');LM.data.uv_layers.active=l
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0016,area_weight=0,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT');log('uv',len(LM.data.polygons),len(VX.data.vertices))
img=bpy.data.images.new('LMI',RES,RES,float_buffer=True,alpha=False)
for m in LM.data.materials:
    n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=img;m.node_tree.nodes.active=n;n.select=True
w=bpy.data.worlds.new('w');sc.world=w;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
sc.render.engine='CYCLES';sc.cycles.use_denoising=False;sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=5;sc.cycles.sample_clamp_indirect=6;sc.render.bake.margin=6
ATT=VX.data.color_attributes.new(name='bk',type='FLOAT_COLOR',domain='POINT');VX.data.color_attributes.active_color=ATT
OUT={}
def bake(tag,pf):
    sc.cycles.samples=SP;bpy.ops.object.select_all(action='DESELECT');LM.select_set(True);VL.objects.active=LM;LM.data.uv_layers.active=LM.data.uv_layers['LMUV'];PP.quiet(bpy.ops.object.bake,type='DIFFUSE',pass_filter=pf,target='IMAGE_TEXTURES',margin=6)
    a=np.empty(RES*RES*4,'f');img.pixels.foreach_get(a);np.save(f'out2/lm_{tag}.npy',a.reshape(RES,RES,4)[::-1,:,:3].astype('f2'));log('lm',tag,float(a.mean()))
    sc.cycles.samples=SP*3;bpy.ops.object.select_all(action='DESELECT');VX.select_set(True);VL.objects.active=VX;PP.quiet(bpy.ops.object.bake,type='DIFFUSE',pass_filter=pf,target='VERTEX_COLORS')
    n=len(VX.data.vertices);c=np.empty(n*4,'f');VX.data.color_attributes['bk'].data.foreach_get('color',c);OUT[tag]=c.reshape(n,4)[:,:3].copy();log('vx',tag,float(OUT[tag].mean()))
bg.inputs[0].default_value=(.06,.12,.28,1);bg.inputs[1].default_value=.45;bake('n',{'DIRECT','INDIRECT'})
# siang: langit saja (lampu mati), lalu pantulan matahari
for o in LI: o.hide_render=True
EMK=[m for m in bpy.data.materials if m.name.startswith(('e_','SCR_','RACK'))];ES={}
for m in EMK:
    b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');ES[m.name]=b.inputs['Emission Strength'].default_value;b.inputs['Emission Strength'].default_value=0
bg.inputs[0].default_value=(.55,.75,1,1);bg.inputs[1].default_value=1;bake('d',{'DIRECT','INDIRECT'})
bg.inputs[1].default_value=0;l=bpy.data.lights.new('S','SUN');l.energy=4;l.angle=.01;so=bpy.data.objects.new('S',l);sc.collection.objects.link(so);sd=Vector((.62,-.52,.60)).normalized();so.rotation_euler=sd.to_track_quat('Z','Y').to_euler();bake('s',{'INDIRECT'})
for m in EMK: next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=ES[m.name]
VX.data.color_attributes.remove(VX.data.color_attributes['bk'])
for t in OUT:
    a=VX.data.attributes.new('_ir'+t,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',OUT[t].astype('f').ravel())
for m in LM.data.materials:
    nt=m.node_tree;[nt.nodes.remove(n) for n in list(nt.nodes) if n.type=='TEX_IMAGE' and n.image==img]
LM.data.uv_layers.active=LM.data.uv_layers['UVMap'];LM.data.uv_layers['UVMap'].active_render=True
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/mk/out2/office.blend',compress=False)
bpy.ops.object.select_all(action='DESELECT')
for o in [LM,VX,EM,GL]+G['scr']: o.select_set(True)
PP.quiet(bpy.ops.export_scene.gltf,filepath='/home/claude/mk/out2/office.glb',export_format='GLB',use_selection=True,export_attributes=True,export_image_format='JPEG',export_yup=True,export_apply=False);log('glb',os.path.getsize('/home/claude/mk/out2/office.glb')/1e6)
