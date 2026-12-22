import bpy,sys,os,glob,math,subprocess
from mathutils import Matrix,Vector
R='/home/claude/microsoft/microsoft-rocketbox/Assets/';AN=R+'Animations/all_animations_max_motextr_static/'
W=[('news','Professions/Business_Female_02','f_gestic_presentation_left_01'),('research','Professions/Business_Male_05','m_gestic_presentation_right_01'),('macro','Professions/Business_Male_06','m_gestic_presentation_left_01'),('psych','Professions/Medical_Female_02','f_sit_chair_idle_relaxed_01'),('ownership','Professions/Business_Male_02','m_sit_table_idle_neutral_01'),('orch','Professions/Business_Male_03','m_gestic_talk_relaxed_01'),('mom','Adults/Female_Adult_05','f_sit_chair_idle_neutral_01'),('baby','Children/Female_Child_01','f_idle_neutral_02')]
def quiet(fn,*a,**k):
    s=os.dup(1);e=os.dup(2);n=os.open('/dev/null',os.O_WRONLY);os.dup2(n,1);os.dup2(n,2)
    try: return fn(*a,**k)
    finally: os.dup2(s,1);os.dup2(e,2)
def imp(f):
    b=set(bpy.data.objects);quiet(bpy.ops.wm.fbx_import,filepath=f);return [o for o in bpy.data.objects if o not in b]
def mats(ms,d,TX=1024):
    T={os.path.basename(f)[:-4]:f for f in glob.glob(d+'/Textures/*.tga')}
    for m in ms.data.materials:
        p=m.name.split('.')[0];g=lambda s:next((T[k] for k in T if k==p+s),None);col=g('_color') or next((T[k] for k in T if k.startswith(p) and 'color' in k),None)
        m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');b=nt.nodes.new('ShaderNodeBsdfPrincipled');nt.links.new(b.outputs[0],o.inputs[0])
        def im(f,cs):
            q='/home/claude/mk/tx/'+os.path.basename(f)[:-4]+'.png'
            if not os.path.exists(q):
                from PIL import Image;os.makedirs('/home/claude/mk/tx',exist_ok=True);i=Image.open(f);i=i.resize((min(TX,i.width),min(TX,i.height)),Image.LANCZOS);i.save(q)
            n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(q,check_existing=True);n.image.colorspace_settings.name=cs;return n
        c=im(col,'sRGB');nt.links.new(c.outputs[0],b.inputs['Base Color'])
        if 'opacity' in col: nt.links.new(c.outputs[1],b.inputs['Alpha'])
        n=g('_normal')
        if n: i=im(n,'Non-Color');k=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(i.outputs[0],k.inputs['Color']);nt.links.new(k.outputs[0],b.inputs['Normal'])
        b.inputs['Roughness'].default_value=.62 if 'body' in p else .5
def person(k,av,an,fr):
    d=R+'Avatars/'+av;O=imp(d+'/Export/'+os.path.basename(av)+'.fbx');arm=next(o for o in O if o.type=='ARMATURE');ms=[o for o in O if o.type=='MESH'];ms.sort(key=lambda o:-len(o.data.vertices));mesh=ms[0]
    for o in ms[1:]: bpy.data.objects.remove(o)
    A=imp(AN+an+'.max.fbx');aa=next(o for o in A if o.type=='ARMATURE');fr0,fr1=aa.animation_data.action.frame_range;bpy.context.scene.frame_set(int(fr0+(fr1-fr0)*fr));bpy.context.view_layer.update()
    if arm.animation_data: arm.animation_data_clear()
    for pb in arm.pose.bones: pb.matrix_basis.identity()
    G={};XF=arm.matrix_world.inverted()@aa.matrix_world
    for b in arm.data.bones:
        q=aa.pose.bones.get(b.name) or aa.pose.bones.get('Bip01'+b.name[5:]);par=b.parent
        rest=(par.matrix_local.inverted()@b.matrix_local) if par else b.matrix_local.copy();base=(G[par.name] if par else Matrix())@rest;M=base
        if q:
            rot=(XF@q.matrix).to_quaternion();loc=base.to_translation()
            if b.name.endswith('Pelvis') or not par:
                loc=(XF@q.matrix).to_translation()
                if b.name[:5]!='Bip01' or 'Child' in av: sc_=b.matrix_local.to_translation().z/max(1e-3,aa.data.bones['Bip01 Pelvis' if b.name.endswith('Pelvis') else 'Bip01'].matrix_local.to_translation().z);loc=loc*sc_ if .4<sc_<1 else loc
            M=Matrix.LocRotScale(loc,rot,None)
        G[b.name]=M
    PV=next((arm.matrix_world@G[b.name]).to_translation() for b in arm.data.bones if b.name.endswith('Pelvis'))
    for b in arm.data.bones:
        par=b.parent;L=(G[par.name].inverted()@G[b.name]) if par else G[b.name];rest=(par.matrix_local.inverted()@b.matrix_local) if par else b.matrix_local;arm.pose.bones[b.name].matrix_basis=rest.inverted()@L
    bpy.context.view_layer.update();mats(mesh,d)
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(mesh.evaluated_get(dg),depsgraph=dg);me.transform(mesh.matrix_world);me.transform(Matrix.Translation((-PV.x,-PV.y,0))) if ('sit' in an) else None;mn=min(v.co.z for v in me.vertices);me.transform(Matrix.Translation((0,0,-mn)));n=bpy.data.objects.new('P_'+k,me);bpy.context.collection.objects.link(n)
    for o in O+A:
        try: bpy.data.objects.remove(o)
        except Exception: pass
    zs=[v.co.z for v in me.vertices];print(k,'pelvis',[round(x,2) for x in PV],len(me.vertices),round(min(zs),2),round(max(zs),2));return n
FR={'news':.3,'research':.35,'macro':.4,'psych':.3,'ownership':.4,'orch':.35,'mom':.5,'baby':.5}
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;P=[]
    mode=sys.argv[1] if len(sys.argv)>1 else 'line'
    if mode=='line':
        for i,(k,a,n) in enumerate(W): o=person(k,a,n,FR[k]);o.location.x=i*1.25
        cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);co.location=(4.4,-9,1.9);co.rotation_euler=(math.radians(84),0,0);cam.lens=32;sc.camera=co
        w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,.85,1);l=bpy.data.lights.new('s','SUN');l.energy=3;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.7,.3,.2);sc.collection.objects.link(lo)
        sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.render.resolution_x=1800;sc.render.resolution_y=520;sc.render.filepath='/home/claude/mk/out/line.png';quiet(bpy.ops.render.render,write_still=True)
