# Ekspor orang: jala rest pose + bobot ringkas + klip gerak (rotasi delta per tulang), semua Y ke atas, menghadap +Z.
import bpy,sys,pickle,math,os,numpy as np
sys.path.insert(0,'/home/claude/mk');import people as PP
from mathutils import Matrix,Quaternion
C=np.array([[1,0,0],[0,0,1],[0,-1,0]],float) # Blender -> three
AV={'news':'Professions/Business_Female_02','research':'Professions/Business_Male_05','macro':'Professions/Business_Male_06','psych':'Professions/Medical_Female_02','ownership':'Professions/Business_Male_02','orch':'Professions/Business_Male_03','mom':'Adults/Female_Adult_06'}
CL={'f_pres':('static/f_gestic_presentation_left_01',10),'m_presR':('static/m_gestic_presentation_right_01',10),'m_presL':('static/m_gestic_presentation_left_01',10),'m_talk':('static/m_gestic_talk_relaxed_01',10),'f_sitR':('static/f_sit_chair_idle_relaxed_01',10),'m_sitT':('static/m_sit_table_idle_neutral_01',10),'m_sitG':('static/m_sit_table_gestic_thoughtful',10),'f_sitN':('static/f_sit_chair_idle_neutral_01',10),'m_idle':('static/m_idle_neutral_02',10),'f_idle':('static/f_idle_neutral_03',10),'m_walk':('xy/m_walk_neutral_01',15),'f_walk':('xy/f_walk_neutral_01',15)}
USE={'news':['f_pres','f_idle','f_walk'],'research':['m_presR','m_idle','m_walk'],'macro':['m_presL','m_idle','m_walk'],'psych':['f_sitR'],'ownership':['m_sitT','m_sitG'],'orch':['m_talk','m_idle','m_walk'],'mom':['f_sitN']}
BN=['Pelvis','Spine','Spine1','Spine2','Neck','Head']
for s in 'LR': BN+=[s+' '+q for q in('Clavicle','UpperArm','Forearm','Hand')]+[f'{s} Finger{f}{j}' for f in range(5) for j in('','1')]+[s+' '+q for q in('Thigh','Calf','Foot','Toe0')]
BN+=['LEyeBlinkTop','REyeBlinkTop'];bi={b:i for i,b in enumerate(BN)}
nm=lambda b:b[6:]
def keep(b):
    while b is not None:
        n=nm(b.name)
        if n in bi: return n
        b=b.parent
    return 'Pelvis'
def world(arm,b): return arm.matrix_world@b.matrix_local
def quat(m):
    q=Matrix(m.tolist()).to_quaternion();return np.array([q.x,q.y,q.z,q.w])
CH={};PAR=None
for k,av in AV.items():
    bpy.ops.wm.read_factory_settings(use_empty=True);d=PP.R+'Avatars/'+av;O=PP.imp(d+'/Export/'+os.path.basename(av)+'.fbx');arm=next(o for o in O if o.type=='ARMATURE');ms=sorted([o for o in O if o.type=='MESH'],key=lambda o:-len(o.data.vertices));mesh=ms[0]
    if arm.animation_data: arm.animation_data_clear()
    rest={};par={}
    for b in arm.data.bones:
        n=nm(b.name)
        if n in bi: rest[n]=C@np.array(world(arm,b).to_translation());p=b.parent;par[n]=keep(p) if p and n!='Pelvis' else None
    miss=[b for b in BN if b not in rest];
    for b in miss: rest[b]=rest['Head'].copy();par[b]='Head'
    me=mesh.data;MW=C@np.array(mesh.matrix_world.to_3x3());T0=C@np.array(mesh.matrix_world.to_translation());me.calc_loop_triangles();nv=len(me.vertices);V=np.empty(nv*3,'f');me.vertices.foreach_get('co',V);V=V.reshape(-1,3)@MW.T+T0
    gi={g.index:g.name for g in mesh.vertex_groups};bones=arm.data.bones;gm={i:(keep(bones[n]) if n in bones else 'Head') for i,n in gi.items()};W=np.zeros((nv,len(BN)),'f')
    for v in me.vertices:
        for g in v.groups: W[v.index,bi[gm[g.group]]]+=g.weight
    W/=np.maximum(W.sum(1,keepdims=True),1e-6);ln=np.empty(len(me.loops)*3,'f')
    try: me.corner_normals.foreach_get('vector',ln)
    except Exception: me.loops.foreach_get('normal',ln)
    R3=MW/np.cbrt(abs(np.linalg.det(MW)));ln=ln.reshape(-1,3)@R3.T;ln/=np.linalg.norm(ln,axis=1,keepdims=True)+1e-9;uv=np.empty(len(me.loops)*2,'f');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);parts=[]
    for mi,m in enumerate(me.materials):
        key={};P=[];T=[]
        for t in me.loop_triangles:
            if t.material_index!=mi: continue
            q=[]
            for l,v in zip(t.loops,t.vertices):
                kk=(v,round(float(uv[l,0]),5),round(float(uv[l,1]),5),*np.round(ln[l],2))
                if kk not in key: key[kk]=len(P);P.append((v,l))
                q.append(key[kk])
            T.append(q)
        if not T: continue
        a=np.array(P);parts.append((m.name.split('.')[0],dict(P=V[a[:,0]],N=ln[a[:,1]],UV=uv[a[:,1]],W=W[a[:,0]],T=np.array(T))))
    RO={nm(b.name):C@np.array(world(arm,b).to_3x3().normalized()) for b in arm.data.bones if nm(b.name) in bi};CH[k]=dict(ro=RO,mesh=parts,rest=np.array([rest[b] for b in BN]),parent=[-1 if par[b] is None else bi[par[b]] for b in BN]);print(k,'hilang',miss,[(n,len(p['P']),len(p['T'])) for n,p in parts],'tinggi',V[:,1].max().round(2),V[:,1].min().round(2),'pelvis',rest['Pelvis'].round(3),flush=True)
import mommy;mommy.tekstur();CH['mom']['mesh']=mommy.bentuk(CH['mom']['mesh'])
CLP={}
for c,(f,fps) in CL.items():
    bpy.ops.wm.read_factory_settings(use_empty=True);A=PP.imp(PP.R+'Animations/all_animations_max_motextr_'+f+'.max.fbx') if 0 else PP.imp(PP.R+'Animations/'+('all_animations_max_motextr_static/' if f[0]=='s' else 'all_animations_max_motextr_xy/')+f.split('/')[1]+'.max.fbx');aa=next(o for o in A if o.type=='ARMATURE');f0,f1=aa.animation_data.action.frame_range;n=max(2,round((f1-f0)/30*fps));pb={nm(b.name):b for b in aa.pose.bones};Q=[];X=[]
    parA={b:None for b in BN};
    for b in aa.data.bones:
        n_=nm(b.name)
        if n_ in bi and n_!='Pelvis': parA[n_]=keep(b.parent)
    hp=(C@np.array(world(aa,aa.data.bones['Bip01 Pelvis']).to_translation()))[1];GA=[]
    for i in range(n):
        t=f0+(f1-f0)*i/n;bpy.context.scene.frame_set(int(t),subframe=t-int(t));RW={}
        for b in BN: RW[b]=C@np.array((aa.matrix_world@pb[b].matrix).to_3x3().normalized()) if b in pb else None
        GA.append(RW);X.append(C@np.array((aa.matrix_world@pb['Pelvis'].matrix).to_translation()))
    X=np.array(X);sp=0
    if 'walk' in c: 
        bpy.context.scene.frame_set(int(f1));e=C@np.array((aa.matrix_world@pb['Pelvis'].matrix).to_translation());dz=e[2]-X[0][2];sp=dz/((f1-f0)/30);X[:,2]-=dz*np.arange(n)/n
    CLP[c]=dict(dur=(f1-f0)/30,G=GA,par=parA,root=X,speed=sp);print(c,n,round((f1-f0)/30,1),'hip',round(hp,3),'root',X[0].round(3),'kecepatan',round(sp,2),flush=True)
def retarget(ch,cl):
    Q=[]
    for G in cl['G']:
        RW={};q=[]
        for b,p in zip(BN,ch['parent']):
            pr=None if p<0 else BN[p]
            RW[b]=G[b]@ch['ro'][b].T if (G.get(b) is not None and b in ch['ro']) else RW[pr]
            q.append(quat((RW[pr].T if pr else np.eye(3))@RW[b]))
        Q.append(q)
    Q=np.array(Q)
    for j in range(1,len(Q)): s=np.sign((Q[j]*Q[j-1]).sum(-1));s[s==0]=1;Q[j]*=s[:,None]
    return dict(dur=cl['dur'],q=Q,root=cl['root'],speed=cl['speed'])
def skin(ch,cl,i):
    Q=cl['q'][i];k=1;RW=[];X=[]
    for b,p in enumerate(ch['parent']):
        r=np.array(Quaternion((Q[b][3],*Q[b][:3])).to_matrix());RW.append(r if p<0 else RW[p]@r);X.append(cl['root'][i]*k if p<0 else X[p]+RW[p]@(ch['rest'][b]-ch['rest'][p]))
    Z=np.array([np.hstack([RW[b],(X[b]-RW[b]@ch['rest'][b])[:,None]]) for b in range(len(BN))]);o=[]
    for _,m in ch['mesh']: M=np.einsum('vb,bij->vij',m['W'],Z);o.append(np.einsum('vij,vj->vi',M[:,:,:3],m['P'])+M[:,:,3])
    return o
for k,L in USE.items():
    CH[k]['clips']={}
    for c in L: cl=retarget(CH[k],CLP[c]);n=len(cl['q']);y=min(min(p[:,1].min() for p in skin(CH[k],cl,i)) for i in range(0,n,max(1,n//6)));CH[k]['clips'][c]=dict(y=float(-y),**cl);print(k,c,'lantai',round(-y,3))
pickle.dump(dict(ch=CH,bones=BN),open('out2/chars.pkl','wb'))
# pratinjau
sys.path.insert(0,'/home/claude/mk/baby');from pv import *
sc=scene((1700,560),24);i=0
for k,c,f in(('news','f_pres',.3),('news','f_walk',.2),('research','m_presR',.35),('macro','m_walk',.5),('psych','f_sitR',.3),('ownership','m_sitG',.5),('orch','m_talk',.35),('orch','m_walk',.0),('mom','f_sitN',.5)):
    ch=CH[k];cl=ch['clips'][c];P=skin(ch,cl,int(f*len(cl['q'])))
    for (n,m),p in zip(ch['mesh'],P): mesh(k+n,p+np.array([0,ch['clips'][c]['y'],0]),m['T'],(.5,.5,.55) if 'body' in n else (.8,.6,.5) if 'head' in n else (.1,.08,.06),off=(i*1.0,0,0))
    i+=1
cam(sc,(4,-9.5,1.5),(4,0,.85),38);quiet_render(sc,'out2/chars.png')
