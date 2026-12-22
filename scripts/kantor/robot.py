import bpy,sys,pickle,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True);sys.path.insert(0,'/home/claude/mk')
from office import *
import office as O
O.OBJ.clear();robot(0,0,0);R=[]
for o in O.OBJ:
    if o.get('sm'): o.data.set_sharp_from_angle(angle=math.radians(38))
    me=o.data;me.calc_loop_triangles();M=np.array(o.matrix_world);V=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',V);V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3];n=np.empty(len(me.loops)*3,'f');me.corner_normals.foreach_get('vector',n);n=n.reshape(-1,3)@np.linalg.inv(M[:3,:3]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    P=[];N=[];T=[];key={}
    for t in me.loop_triangles:
        q=[]
        for l,v in zip(t.loops,t.vertices):
            k=(v,*np.round(n[l],2));
            if k not in key: key[k]=len(P);P.append(V[v]);N.append(n[l])
            q.append(key[k])
        T.append(q)
    m=me.materials[0];b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');C=lambda a:np.array(a)@np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
    R.append(dict(em=o['k']=='em',P=C(P),N=C(N),T=np.array(T),c=list(b.inputs['Base Color'].default_value)[:3],r=b.inputs['Roughness'].default_value,me=b.inputs['Metallic'].default_value))
pickle.dump(R,open('/home/claude/mk/out2/robot.pkl','wb'));print(len(R),sum(len(r['P']) for r in R),sum(len(r['T']) for r in R))
