# Pohon hutan hujan dan kelapa buatan sendiri (geometri numpy), tinggi dinormalkan 1 satuan.
from pohon import *
def nz(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def mesh(name,V,F,C,mat):
    me=bpy.data.meshes.new(name);n=len(V);m=len(F);k=F.shape[1];me.vertices.add(n);me.vertices.foreach_set('co',V.astype('f4').ravel());me.loops.add(m*k);me.loops.foreach_set('vertex_index',F.astype('i4').ravel());me.polygons.add(m);me.polygons.foreach_set('loop_start',np.arange(0,m*k,k,dtype='i4'));me.polygons.foreach_set('loop_total',np.full(m,k,'i4'))
    a=me.color_attributes.new('C','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([C,np.ones((n,1))],1).astype('f4').ravel());me.materials.append(mat);me.update();me.validate();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
def mat_leaf(tr=.42,gl=.022,ro=.55):
    m=bpy.data.materials.new('daun');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new;L=nt.links.new;o=N('ShaderNodeOutputMaterial');a=N('ShaderNodeAttribute');a.attribute_name='C';d=N('ShaderNodeBsdfDiffuse');t=N('ShaderNodeBsdfTranslucent');g=N('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=ro;L(a.outputs[0],d.inputs[0]);tc=N('ShaderNodeMix');tc.data_type='RGBA';tc.blend_type='MULTIPLY';tc.inputs[0].default_value=1;L(a.outputs[0],tc.inputs[6]);tc.inputs[7].default_value=(1.45,1.35,.5,1);L(tc.outputs[2],t.inputs[0]);x=N('ShaderNodeMixShader');x.inputs[0].default_value=tr;L(d.outputs[0],x.inputs[1]);L(t.outputs[0],x.inputs[2]);y=N('ShaderNodeMixShader');y.inputs[0].default_value=gl;L(x.outputs[0],y.inputs[1]);L(g.outputs[0],y.inputs[2]);L(y.outputs[0],o.inputs[0]);return m
def mat_wood():
    m=bpy.data.materials.new('kayu');m.use_nodes=True;nt=m.node_tree;P=nt.nodes['Principled BSDF'];a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name='C';nt.links.new(a.outputs[0],P.inputs['Base Color']);P.inputs['Roughness'].default_value=.9;return m
def tube(P,R,c,seg=8):
    P=np.asarray(P,'f8');n=len(P);T=nz(np.gradient(P,axis=0));u=nz(np.cross(T,[.31,.17,.93]));v=np.cross(T,u);a=np.arange(seg)/seg*2*np.pi;V=(P[:,None]+(u[:,None]*np.cos(a)[None,:,None]+v[:,None]*np.sin(a)[None,:,None])*np.asarray(R)[:,None,None]).reshape(-1,3);i=np.arange(n-1)[:,None]*seg;j=np.arange(seg)[None];k=(j+1)%seg;F=np.stack([i+j,i+k,i+seg+k,i+seg+j],-1).reshape(-1,4);return V,F,np.tile(np.asarray(c,'f8'),(len(V),1))
def join(L):
    V=[];F=[];C=[];o=0
    for v,f,c in L:V.append(v);F.append(f+o);C.append(c);o+=len(v)
    return np.concatenate(V),np.concatenate(F),np.concatenate(C)
def leaves(P,Nn,S,C,rg,asp=.45):
    # P pusat, Nn normal, S ukuran, C warna -> wajik daun
    n=len(P);t=nz(np.cross(Nn,rg.normal(size=(n,3))));b=np.cross(Nn,t);s=S[:,None];tip=Nn*s*.25
    V=np.stack([P-t*s-tip,P+b*s*asp,P+t*s-tip,P-b*s*asp],1).reshape(-1,3);F=np.arange(n*4).reshape(n,4);return V,F,np.repeat(C,4,0)
def pohon(seed,a=.42,b=.30,hb=.42,nc=30,rc=(.26,.40),nk=14,nl=150,ls=.017,col=(.060,.120,.022),dc=.16,dl=.22,flat=.0,wood=(.16,.12,.085),up=.55,lean=.04,sparse=0.,warm=.12):
    """a jari-jari tajuk, b setengah tinggi tajuk, hb dasar tajuk; nc gumpal besar, nk gumpal kecil per gumpal, nl daun per gumpal kecil"""
    rg=np.random.default_rng(seed);cz=1-b;W=[];off=np.array([rg.normal()*lean,rg.normal()*lean,0])
    # pusat gumpal besar: sebaran merata di kubah atas
    Q=[];tr=0
    while len(Q)<nc and tr<20000:
        tr+=1;z=rg.uniform(-.25,1);t=rg.uniform(0,2*np.pi);r=np.sqrt(max(0,1-z*z));q=np.array([r*np.cos(t),r*np.sin(t),z])
        dmin=1.55/np.sqrt(nc)*(1-.0004*tr)
        if all(np.linalg.norm(q-p)>dmin for p in Q):Q.append(q)
    Q=np.array(Q);rr=rg.uniform(*rc,size=len(Q))*(1-.25*(Q[:,2]<0));k=rg.uniform(.66,.95,size=len(Q))
    Cn=np.stack([Q[:,0]*a*k,Q[:,1]*a*k,Q[:,2]*b*k*(1-flat)],1)+np.array([0,0,cz])+off;Rb=rr*a
    LP=[];LN=[];LC=[];LS=[];base=np.array(col)
    for c,r,q in zip(Cn,Rb,Q):
        tone=base*np.exp(rg.normal(0,dc))*np.array([1+rg.normal(0,warm),1,1+rg.normal(0,warm*.6)])
        d=nz(rg.normal(size=(nk*3,3)));d=d[(d@nz(np.array([q[0],q[1],max(q[2],.2)+up])))>-.15][:nk]
        for e in d:
            if rg.random()<sparse:continue
            p=c+e*r*rg.uniform(.62,.92)*np.array([1,1,.82]);s=r*rg.uniform(.34,.52);n=int(nl*rg.uniform(.7,1.3));x=nz(rg.normal(size=(n,3)));x[:,2]=np.abs(x[:,2])*np.where(rg.random(n)<.8,1,-1);w=p+x*(s*np.cbrt(rg.uniform(.25,1,size=n)))[:,None]*np.array([1,1,.75]);nn=nz(x*.9+np.array([0,0,.9])+rg.normal(size=(n,3))*.55);t2=tone*np.exp(rg.normal(0,dc*.5));LP.append(w);LN.append(nn);LC.append(t2*np.exp(rg.normal(0,dl,size=(n,1)))*(.72+.5*np.clip((x[:,2:3]+.3),0,1)));LS.append(ls*rg.uniform(.7,1.3,size=n))
    V,F,C=leaves(np.concatenate(LP),np.concatenate(LN),np.concatenate(LS),np.concatenate(LC),rg);mesh('daun',V,F,C,mat_leaf())
    # batang dan dahan utama
    top=np.array([0,0,hb])+off*.5;T=[tube([[0,0,-.02],[off[0]*.1,off[1]*.1,.1],top*.6+[0,0,0],top,np.array([0,0,cz])+off],[.034,.022,.017,.015,.010],wood,9)]
    for c in Cn[::max(1,len(Cn)//16)]:
        m=top*.45+c*.55-np.array([0,0,.04]);T.append(tube([top-[0,0,rg.uniform(0,.12)],m,c],[.010,.007,.003],wood,6))
    V,F,C=join(T);mesh('kayu',V,F,C*np.exp(rg.normal(0,.12,size=(len(V),1))),mat_wood())
def kelapa(seed,h=.80,nf=27,L=.30,bend=.10):
    rg=np.random.default_rng(seed);t=np.linspace(0,1,14);az=rg.uniform(0,6.28);dx=np.stack([np.cos(az)*bend*t**1.8*1.2,np.sin(az)*bend*t**1.8*1.2,h*t],1);wd=np.array([.30,.25,.19]);V,F,C=tube(dx,.0135-.0045*t+.010*np.exp(-t*16),wd,9);ring=.82+.3*(np.arange(len(V))//9%2);T=[(V,F,C*ring[:,None])];top=dx[-1];LV=[];LF=[];LC=[];o=0
    for i in range(nf):
        a=i*2.39996+rg.normal(0,.12);u=i/(nf-1);el=np.radians(84-128*u**1.05+rg.normal(0,5));ln=L*rg.uniform(.88,1.08)*(1 if u<.86 else .82);dr=np.radians(62+48*u);n=22;s=np.linspace(0,1,n);e=el-dr*s**1.25;st=ln/(n-1);r=np.concatenate([[0],np.cumsum(np.cos(e[:-1])*st)]);z=np.concatenate([[0],np.cumsum(np.sin(e[:-1])*st)]);d=np.array([np.cos(a),np.sin(a),0]);R=top+d*r[:,None]+np.array([0,0,1])*z[:,None];T.append(tube(R,.0042*(1-s*.85),np.array([.17,.19,.06]) if u<.88 else np.array([.24,.16,.08]),5))
        side=np.array([-np.sin(a),np.cos(a),0]);tg=nz(np.gradient(R,axis=0));nr=nz(np.cross(side,tg));m=74;q=np.linspace(.10,.995,m);ix=q*(n-1);i0=np.clip(ix.astype(int),0,n-2);f=(ix-i0)[:,None];P=R[i0]*(1-f)+R[i0+1]*f;tt=nz(tg[i0]*(1-f)+tg[i0+1]*f);nn=nz(nr[i0]*(1-f)+nr[i0+1]*f)
        ll=ln*.27*np.sin(np.pi*np.clip(q*.86+.12,0,1))**.7*rg.uniform(.86,1.1,size=m);old=u>.88;cl=np.array([.075,.125,.022])*np.exp(rg.normal(0,.12)) if not old else np.array([.26,.17,.075])
        for sg in(-1,1):
            dd=nz(side*sg*.86+tt*.52+nn*rg.normal(.10-.35*u,.08,size=(m,1)));mid=P+dd*(ll*.55)[:,None];end=P+dd*(ll*.96)[:,None]+np.array([0,0,-1])*(ll*(.26+.32*u))[:,None];w=np.cross(dd,nn)*.0;w=tt*(.0052*(1-.35*q))[:,None]
            v=np.stack([P-w*.7,P+w*.7,mid+w,end,mid-w],1).reshape(-1,3);LV.append(v);k=np.arange(m)[:,None]*5+o;LF.append(np.concatenate([k+[0,1,2,4],k+[4,2,3,3]],0));o+=m*5;LC.append(np.repeat(cl*np.exp(rg.normal(0,.10,size=(m,1)))*(1.0 if not old else 1),5,0))
    V=np.concatenate(LV);F=np.concatenate(LF);q=F[F[:,2]!=F[:,3]];tri=F[F[:,2]==F[:,3]][:,:3];F2=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]],tri]);mesh('pelepah',V,F2,np.concatenate(LC),mat_leaf(.35,.05,.45))
    for i in range(9):
        a=rg.uniform(0,6.28);c=top+np.array([np.cos(a)*.017,np.sin(a)*.017,-.012-rg.uniform(0,.016)]);p=np.linspace(0,np.pi,6);T.append(tube(np.stack([np.full(6,c[0]),np.full(6,c[1]),c[2]-np.cos(p)*.0105],1),np.sin(p)*.0088+1e-4,np.array([.16,.20,.05]) if i%3 else np.array([.24,.15,.07]),7))
    V,F,C=join(T);mesh('kayu',V,F,C,mat_wood())
