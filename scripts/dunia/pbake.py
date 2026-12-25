# python3 pbake.py lapis...  -> out/ph_<n>.npz  (sun rgb+a, sky rgb, z) untuk 8x8 pandangan setengah bola
from tropis import *
F=160;NV=8;RAD=.64;CZ=.5
def dalam():
    m=bpy.data.materials.new('dalam');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new;L=nt.links.new;o=N('ShaderNodeOutputMaterial');e=N('ShaderNodeEmission');g=N('ShaderNodeNewGeometry');q=N('ShaderNodeVectorMath');q.operation='SUBTRACT';q.inputs[1].default_value=(0,0,CZ);L(g.outputs['Position'],q.inputs[0]);v=N('ShaderNodeVectorMath');v.operation='DOT_PRODUCT';L(q.outputs[0],v.inputs[0]);k=N('ShaderNodeMath');k.operation='MULTIPLY_ADD';k.inputs[1].default_value=.5/RAD;k.inputs[2].default_value=.5;L(v.outputs['Value'],k.inputs[0]);L(k.outputs[0],e.inputs[0]);L(e.outputs[0],o.inputs[0]);return m,v
def ambil(f,rot,tinggi,lf,kw):
    def go():
        O=load(f)
        for m in bpy.data.materials:
            if lf in m.name:leafy(m,**kw)
        pts=[o.matrix_world@Vector(c) for o in O for c in o.bound_box];lo=Vector([min(b[i] for b in pts) for i in range(3)]);hi=Vector([max(b[i] for b in pts) for i in range(3)]);k=tinggi/(hi.z-lo.z);c=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));M=Matrix.Rotation(rot,4,'Z')@Matrix.Scale(k,4)@Matrix.Translation(-c)
        for o in O:o.matrix_world=M@o.matrix_world
    return go
S={0:lambda:pohon(1,nl=230,ls=.0125,col=(.066,.112,.022)),
   1:lambda:pohon(5,a=.40,b=.36,hb=.30,nc=36,rc=(.24,.36),nl=210,ls=.0125,col=(.048,.090,.021)),
   2:lambda:pohon(9,a=.47,b=.22,hb=.52,nc=28,rc=(.24,.34),nl=230,ls=.0125,col=(.092,.135,.024),flat=.1),
   3:lambda:pohon(14,a=.36,b=.30,hb=.44,nc=20,rc=(.30,.42),nl=230,ls=.0125,col=(.120,.140,.026),sparse=.12),
   4:lambda:pohon(23,a=.33,b=.24,hb=.60,nc=18,rc=(.28,.42),nl=230,ls=.0120,col=(.074,.098,.028),sparse=.2,dc=.22,wood=(.30,.26,.21)),
   5:ambil('polyhaven-models-nature-3/jacaranda_tree/1k/jacaranda_tree_1k.gltf',.6,.92,'leaves',dict(tr=.45,tint=(1.05,1.0,.8),gain=1.35)),
   6:lambda:kelapa(3,h=.78,L=.32,bend=.13),7:lambda:kelapa(8,h=.70,bend=.22,L=.34,nf=25)}
def arah(i,j):
    u=i/(NV-1)*2-1;v=j/(NV-1)*2-1;x=(u+v)/2;y=(u-v)/2;z=1-abs(x)-abs(y);l=math.sqrt(x*x+y*y+z*z);return x/l,y/l,z/l   # x,y mendatar (dunia x,z), z tegak
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):
        t=time.time();s=reset();s.cycles.max_bounces=8;s.cycles.diffuse_bounces=4;s.cycles.transmission_bounces=6;S[n]();R0={};dm,dv=dalam();vl=s.view_layers[0]
        for mode,spp in(('sun',56),('sky',40),('z',5)):
            light(s,'sun' if mode=='z' else mode);vl.material_override=dm if mode=='z' else None
            for j in range(NV):
                for i in range(NV):
                    x,zw,y=arah(i,j);d=(x,-zw,y);cam(s,Vector((0,0,CZ)),RAD,d);dv.inputs[1].default_value=d   # dunia three: (x,y,z) -> blender (x,-z,y)
                    a=shot(s,F,spp).astype('f2')
                    if mode=='z':q=a[...,3:].astype('f4');a=np.where(q[...,0]>.05,a[...,0]/np.maximum(q[...,0],.05),.5).astype('f2')
                    R0.setdefault(mode,[]).append(a)
        np.savez('../out/ph_%d.npz'%n,**{k:np.array(v) for k,v in R0.items()});print(n,'selesai',round(time.time()-t),'dtk',flush=True)
