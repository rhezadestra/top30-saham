# Kantor Destranomic: dimodelkan dengan skrip (meter, Z ke atas, kamera dari -Y).
import bpy,bmesh,math,random,sys,os
import numpy as np
from mathutils import Matrix,Vector,Euler
PI=math.pi;TX='/home/claude/mk/tex/';SC='/home/claude/mk/scr/'
X,Y,RC,HW=11.0,6.0,1.6,3.0
MAT={};OBJ=[]
def mat(n,col=(.8,.8,.8),r=.5,m=0,tex=None,nm=None,uv=1.0,em=None,es=0,etex=None,a=1,ns=1,tint=None,rotuv=False):
    if n in MAT: return MAT[n]
    M=bpy.data.materials.new(n);nt=M.node_tree;b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    def im(f,cs):
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f,check_existing=True);t.image.colorspace_settings.name=cs;return t
    if tex: 
        t=im(tex,'sRGB')
        if tint:
            mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;nt.links.new(t.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*tint,1);nt.links.new(mx.outputs[2],b.inputs['Base Color'])
        else: nt.links.new(t.outputs[0],b.inputs['Base Color'])
    if nm: t=im(nm,'Non-Color');k=nt.nodes.new('ShaderNodeNormalMap');k.inputs[0].default_value=ns;nt.links.new(t.outputs[0],k.inputs['Color']);nt.links.new(k.outputs[0],b.inputs['Normal'])
    if em or etex:
        b.inputs['Emission Color'].default_value=(*(em or (1,1,1)),1);b.inputs['Emission Strength'].default_value=es
        if etex: t=im(etex,'sRGB');nt.links.new(t.outputs[0],b.inputs['Emission Color'])
    b.inputs['Alpha'].default_value=a;M['uv']=uv;M['rot']=rotuv;MAT[n]=M;return M
T=lambda n:TX+n+'.jpg'
WHITE=mat('white',(.78,.78,.77),.38);PLA=mat('plaster',(.62,.62,.60),.85);BLK=mat('black',(.018,.02,.024),.42);BLKM=mat('blackmetal',(.03,.032,.036),.34,.85);STEEL=mat('steel',(.62,.64,.67),.26,1);BRASS=mat('brass',(.83,.61,.32),.26,1);CHROME=mat('chrome',(.82,.83,.85),.1,1)
OAK=mat('oak',r=.42,tex=T('oak'),nm=T('oak_n'),uv=2.0,ns=.6);OAKT=mat('oaktop',r=.38,tex=T('oak'),nm=T('oak_n'),uv=1.6,ns=.3,tint=(1.0,.93,.85));WAL=mat('walnut',r=.45,tex=T('walnut'),nm=T('walnut_n'),uv=1.6,ns=.4,tint=(1.5,1.4,1.3));CON=mat('concrete',r=.22,tex=T('concrete'),nm=T('concrete_n'),uv=3.4,ns=.25);MARB=mat('marble',r=.12,tex=T('marble'),uv=1.4)
def fab(n,c,uv=.5): return mat(n,r=.92,tex=T('fabric'),nm=T('fabric_n'),uv=uv,tint=c,ns=.7)
def carp(n,c): return mat(n,r=.97,tex=T('carpet'),nm=T('carpet_n'),uv=.8,tint=c,ns=.8)
F_SAND=fab('f_sand',(.74,.66,.55));F_GREY=fab('f_grey',(.30,.32,.35));F_TEAL=fab('f_teal',(.06,.24,.26));F_RUST=fab('f_rust',(.58,.20,.09));F_CREAM=fab('f_cream',(.86,.82,.74));F_LAV=fab('f_lav',(.36,.29,.52));F_PINK=fab('f_pink',(.80,.47,.46));F_NAVY=fab('f_navy',(.05,.09,.18));F_MUST=fab('f_must',(.78,.50,.12))
C_NEWS=carp('c_news',(.085,.13,.22));C_LAV=carp('c_lav',(.55,.49,.66));C_CREAM=carp('c_cream',(.86,.81,.72));C_TEAL=carp('c_teal',(.09,.27,.30));C_OWN=carp('c_own',(.25,.17,.09))
LEATH=mat('leather',(.27,.115,.05),.42);LEAF=mat('leaf',(.045,.145,.04),.42);LEAF2=mat('leaf2',(.085,.21,.055),.45);SOIL=mat('soil',(.05,.035,.025),1);TERR=mat('terra',(.80,.77,.72),.7);BARK=mat('bark',(.16,.105,.07),.9)
def E(n,c,s): return mat(n,(0,0,0),.5,em=c,es=s)
E_WARM=E('e_warm',(1,.72,.42),9);E_CY=E('e_cyan',(.25,.85,1),7);E_BL=E('e_blue',(.25,.55,1),7);E_GR=E('e_mint',(.25,1,.62),6);E_GO=E('e_gold',(1,.62,.18),7);E_LA=E('e_lav',(.62,.42,1),7);E_WH=E('e_white',(1,.93,.84),8);E_RED=E('e_red',(1,.08,.05),5)
def reg(o,k): o['k']=k;OBJ.append(o);return o
def link(me,name,m,k,M=None):
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    if m is not None: me.materials.append(m)
    if M is not None: o.matrix_world=M
    return reg(o,k)
STK=[Matrix()]
class at:
    def __init__(s,x=0,y=0,z=0,r=0,sc=1): s.m=Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Z')@Matrix.Scale(sc,4)
    def __enter__(s): STK.append(STK[-1]@s.m)
    def __exit__(s,*a): STK.pop()
def put(bm,m,x=0,y=0,z=0,r=(0,0,0),k='v',smooth=True,name='o'):
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    if smooth: 
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    M=STK[-1]@Matrix.Translation((x,y,z))@Euler(r).to_matrix().to_4x4();o=link(me,name,m,k,M);o['sm']=1 if smooth else 0;return o
def rbox(w,d,h,m,x=0,y=0,z=0,b=.008,s=2,r=(0,0,0),k='v',puff=0,sub=0):  # z = alas
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(w,d,h),verts=bm.verts);b=min(b,.49*min(w,d,h))
    if b>0: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=s,profile=.5,affect='EDGES',clamp_overlap=True)
    if sub: bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>min(w,d)*.4],cuts=sub,use_grid_fill=True)
    if puff:
        for v in bm.verts:
            u=max(0,1-(2*v.co.x/w)**4)*max(0,1-(2*v.co.y/d)**4);v.co.z+=puff*u*(1 if v.co.z>0 else -.3)
    c=Vector((0,0,h/2)) if r==(0,0,0) else Vector((0,0,0));o=put(bm,m,x,y,z+(h/2),r,k);return o
def cyl(r1,h,m,x=0,y=0,z=0,r2=None,n=32,b=.004,r=(0,0,0),k='v',cap=True):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=cap,segments=n,radius1=r1,radius2=r1 if r2 is None else r2,depth=h)
    if b and cap: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if len(e.link_faces)==2 and any(len(f.verts)>4 for f in e.link_faces)],offset=min(b,h*.45,r1*.4),segments=2,affect='EDGES')
    return put(bm,m,x,y,z+h/2,r,k)
def sph(r,m,x=0,y=0,z=0,sc=(1,1,1),n=20,k='v'):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=n//2+2,radius=r);bmesh.ops.scale(bm,vec=sc,verts=bm.verts);return put(bm,m,x,y,z,k=k)
def tube(pts,r,m,n=8,k='v',closed=False):
    bm=bmesh.new();P=[Vector(p) for p in pts];L=len(P);rg=[];up=Vector((0,0,1))
    for i,p in enumerate(P):
        t=((P[(i+1)%L] if closed or i<L-1 else p)-(P[i-1] if closed or i>0 else p)).normalized();a=t.cross(up if abs(t.z)<.95 else Vector((1,0,0))).normalized();b=t.cross(a);rr=r(i/(L-1)) if callable(r) else r
        rg.append([bm.verts.new(p+a*math.cos(q/n*2*PI)*rr+b*math.sin(q/n*2*PI)*rr) for q in range(n)])
    for i in range(L if closed else L-1):
        for q in range(n): bm.faces.new((rg[i][q],rg[i][(q+1)%n],rg[(i+1)%L][(q+1)%n],rg[(i+1)%L][q]))
    if not closed: bm.faces.new(rg[0][::-1]);bm.faces.new(rg[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return put(bm,m,k=k)
def rrect(hx,hy,r,n=10):
    P=[]
    for cx,cy,a in((hx-r,hy-r,0),(-hx+r,hy-r,PI/2),(-hx+r,-hy+r,PI),(hx-r,-hy+r,1.5*PI)): P+=[(cx+r*math.cos(a+i/n*PI/2),cy+r*math.sin(a+i/n*PI/2)) for i in range(n+1)]
    return P
def slab(P,h,m,z,b=0,k='lm',grid=0):
    bm=bmesh.new();f=bm.faces.new([bm.verts.new((p[0],p[1],0)) for p in P]);
    if h>0:
        g=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(0,0,h),verts=[v for v in g['geom'] if isinstance(v,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        if b: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-6],offset=b,segments=2,affect='EDGES')
    return put(bm,m,0,0,z,k=k,smooth=h>0)
def plane(w,h,m,x,y,z,r=(PI/2,0,0),k='scr',name='p',curve=0):  # bidang menghadap -Y, UV 0..1
    bm=bmesh.new();uv=bm.loops.layers.uv.new('UVMap');n=16 if curve else 1;V=[]
    for i in range(n+1):
        u=i/n;a=(u-.5)*w/curve if curve else 0;px=curve*math.sin(a) if curve else (u-.5)*w;pz=curve*(1-math.cos(a)) if curve else 0;V.append((bm.verts.new((px,-h/2,pz)),bm.verts.new((px,h/2,pz)),u))
    for i in range(n):
        f=bm.faces.new((V[i][0],V[i+1][0],V[i+1][1],V[i][1]))
        for l,q in zip(f.loops,((V[i][2],0),(V[i+1][2],0),(V[i+1][2],1),(V[i][2],1))): l[uv].uv=q
    return put(bm,m,x,y,z,r,k,name=name)
def screen(n,w,h,x,y,z,s=1.6,fr=.03,back=BLK,cur=0,tilt=0):
    m=mat('SCR_'+n,(0,0,0),.25,etex=SC+n+'.png',es=s)
    plane(w,h,m,x,y,z,(PI/2-tilt,0,0),name='SCR_'+n,curve=cur)
    if not cur: rbox(w+fr*2,.05,h+fr*2,back,x,y+.03,z-h/2-fr,.008)
# ---------- struktur ----------
def shell():
    slab(rrect(X,Y,RC,14),.42,mat('fascia',(.045,.05,.06),.35,.6),-.44,.02,k='lm');slab(rrect(X-.06,Y-.06,RC-.06,14),0,CON,0,k='lm')
    F=[(-7.15,3.55,6.9,4.1,C_NEWS),(0,3.55,6.7,4.1,OAK),(7.15,3.55,6.9,4.1,C_OWN),(-7.15,-3.55,6.9,4.0,OAK),(0,-3.55,6.7,4.0,CON),(7.15,-3.55,6.9,4.0,OAK)]
    for x,y,w,d,m in F:
        if m is CON: continue
        P=rrect(X-.35,Y-.35,RC-.35,10);x0,x1,y0,y1=x-w/2,x+w/2,y-d/2,y+d/2;Q=[(min(max(p[0],x0),x1),min(max(p[1],y0),y1)) for p in rrect(X-.35,Y-.35,RC-.35,14)]
        R=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];S=[]
        for (cx,cy) in R:
            if abs(cx)>X-RC-.4 and abs(cy)>Y-RC-.4:
                sx,sy=(1 if cx>0 else -1),(1 if cy>0 else -1);rr=1.2;ex,ey=cx-sx*rr,cy-sy*rr;a0=math.atan2(sy,0) if sx*sy>0 else math.atan2(0,sx);A=[]
                for i in range(11):
                    t=i/10*PI/2;A.append((ex+sx*rr*math.cos(t),ey+sy*rr*math.sin(t)))
                if sx*sy<0: A=A[::-1]
                S+=A
            else: S.append((cx,cy))
        o=slab(S,.012,m,.001,0)
    # lis kuningan antar zona + garis cahaya koridor
    for y in(-1.42,1.38): rbox(X*2-1.6,.035,.012,E_CY,0,y,.003,0,k='em')
    # dinding belakang per ruang
    for x,w,m,k in((-7.15,6.95,WAL,'slat'),(0,6.75,mat('sage',(.20,.27,.235),.9),'pl'),(7.15,6.95,mat('bronze',(.115,.088,.066),.55,.35),'pan')):
        x0=max(x-w/2,-X+1.2);x1=min(x+w/2,X-1.2);cx,ww=(x0+x1)/2,x1-x0;rbox(ww,.16,HW,BLK if k=='slat' else m,cx,Y-.24,0,.01,k='lm')
        if k=='slat':
            n=int(ww/.075)
            for i in range(n): rbox(.042,.04,HW-.1,m,x0+.04+i*(ww-.08)/(n-1),Y-.345,.05,.006,1,k='v')
        if k=='pan':
            for i in range(6): rbox(ww/6-.02,.03,HW-.1,m,x0+(i+.5)*ww/6,Y-.335,.05,.01,k='lm')
        rbox(ww,.05,.03,E_WARM,cx,Y-.40,HW-.03,.0,k='em');rbox(ww,.20,.05,BLKM,cx,Y-.27,HW+.002,.006)
        rbox(ww,.02,.09,BLKM,cx,Y-.33,0,.003)
    # sudut belakang & sisi kiri: kaca penuh
    G=mat('GLASS',(.75,.86,.92),.04,0,a=.12)
    def gw(pts,h,mull=1,rail=False,z=0):
        bm=bmesh.new();v=[(bm.verts.new((p[0],p[1],z)),bm.verts.new((p[0],p[1],z+h))) for p in pts]
        for a,b in zip(v,v[1:]): bm.faces.new((a[0],b[0],b[1],a[1]))
        put(bm,G,k='gl',name='GLASS')
        if mull:
            d=0;q=pts[0]
            for i,p in enumerate(pts):
                d+=math.dist(p,q);q=p
                if i in(0,len(pts)-1) or d>=mull: d=0;rbox(.045,.06,h,BLKM,p[0],p[1],z,.004,1,r=(0,0,0))
        tube([(p[0],p[1],z+h) for p in pts],.028 if rail else .035,STEEL if rail else BLKM,8);tube([(p[0],p[1],z+.02) for p in pts],.03,BLKM,6)
    O=rrect(X-.14,Y-.14,RC-.14,10);seg=lambda a,b,n:[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
    n=11;tr,tl,bl,br=O[0:n],O[n:2*n],O[2*n:3*n],O[3*n:4*n]
    gw(tl+seg(tl[-1],bl[0],6)[1:-1]+[bl[0]],HW,1.3);gw(tr,HW,1.3)
    gw([bl[0]]+bl[1:]+seg(bl[-1],br[0],12)[1:-1]+br+seg(br[-1],tr[0],6)[1:-1]+[tr[0]],1.08,0,True)
    # partisi kaca ruang belakang
    for x in(-3.62,3.62): gw([(x,1.75),(x,3.7),(x,Y-.35)],2.55,1.0)
    # partisi rendah ruang depan: rak tanaman
    for x in(-3.62,3.62):
        rbox(.34,3.2,.78,WAL,x,-3.9,0,.012,k='lm');rbox(.26,3.1,.04,SOIL,x,-3.9,.765,.002);rbox(.36,3.22,.025,BLKM,x,-3.9,.0,.004)
        random.seed(int(x*10))
        for i in range(17): fern(x+random.uniform(-.05,.05),-5.35+i*.18,.79,random.uniform(.26,.46))
def fern(x,y,z,h,n=9):
    bm=bmesh.new()
    for i in range(n):
        a=random.random()*2*PI;L=h*random.uniform(.8,1.2);w=.022+random.random()*.018;t=random.uniform(.35,1.0);p=[];
        for s in range(5):
            u=s/4;R=L*u*t*.75;zz=L*(u-(u**2.4)*t*.55);c=Vector((x+math.cos(a)*R,y+math.sin(a)*R,z+zz));sd=Vector((-math.sin(a),math.cos(a),0))*w*(1-u)**.6*(1 if s else .4);p.append((bm.verts.new(c-sd),bm.verts.new(c+sd)))
        for q,r in zip(p,p[1:]): bm.faces.new((q[0],q[1],r[1],r[0]))
    put(bm,random.choice([LEAF,LEAF2]),k='v',name='leaf')
def tree(x,y,h=1.9,seed=1,pot=TERR,n=46,ls=.24):
    random.seed(seed);cyl(.17,.38,pot,x,y,0,.215,b=.012);cyl(.195,.02,SOIL,x,y,.355)
    top=[];
    for b in range(4):
        a=b/4*2*PI+random.random();ln=h*random.uniform(.78,1);tl=random.uniform(.12,.34);P=[(x+math.cos(a)*tl*u**1.6,y+math.sin(a)*tl*u**1.6,.35+(ln-.35)*u) for u in[i/7 for i in range(8)]];tube(P,lambda u:.017*(1-.6*u),BARK,6);top.append(P)
    for mm in(LEAF,LEAF2):
        bm=bmesh.new()
        for i in range(n//2):
            P=random.choice(top);u=random.uniform(.34,1);k=min(6,int(u*7));c=Vector(P[k]).lerp(Vector(P[k+1]),u*7-k if u<1 else 0);a=random.random()*2*PI;pt=random.uniform(-.25,.75);L=ls*random.uniform(.75,1.25);W=L*.36;d=Vector((math.cos(a)*math.cos(pt),math.sin(a)*math.cos(pt),math.sin(pt)));s=d.cross(Vector((0,0,1))).normalized();up=s.cross(d);q=[]
            for j in range(6):
                v=j/5;wd=W*(math.sin(PI*min(1,v*.97+.04))**.75)*(1.1-.25*v);cc=c+d*(L*v+.03)-up*(L*.42*v*v);cu=up*wd*.18;q.append((bm.verts.new(cc-s*wd+cu),bm.verts.new(cc),bm.verts.new(cc+s*wd+cu)))
            for e,f in zip(q,q[1:]): bm.faces.new((e[0],e[1],f[1],f[0]));bm.faces.new((e[1],e[2],f[2],f[1]))
        put(bm,mm,k='v',name='leaf')
# ---------- perabot ----------
def desk(w=1.8,d=.8,top=OAKT,h=.74):
    rbox(w,d,.032,top,0,0,h-.032,.006,k='lm')
    for s in(-1,1):
        x=s*(w/2-.12);rbox(.05,.05,h-.05,BLKM,x,0,.02,.005);rbox(.06,d-.12,.025,BLKM,x,0,0,.006);rbox(.05,d-.16,.03,BLKM,x,0,h-.062,.005)
    rbox(w-.3,.04,.05,BLKM,0,.1,h-.085,.004);rbox(w-.5,.02,.28,BLKM,0,d/2-.06,h-.36,.004)
def monitor(n,w=.82,x=0,y=.16,r=0,z=.74,cur=1.5,s=1.5):
    with at(x,y,z,r):
        h=w*.595 if not cur else w*.5;zc=.30+h/2-.10;m=mat('SCR_'+n,(0,0,0),.25,etex=SC+n+'.png',es=s);plane(w,h,m,0,0,zc,name='SCR_'+n,curve=cur)
        bm=bmesh.new();N=16;V=[]
        for i in range(N+1):
            u=(i/N-.5);ww=w+.016;a=u*ww/cur;px=cur*math.sin(a);py=-(cur*(1-math.cos(a)));t=.022
            V.append([bm.verts.new((px,py+.004,-h/2-.012)),bm.verts.new((px,py+.004,h/2+.008)),bm.verts.new((px,py+t,h/2+.008)),bm.verts.new((px,py+t,-h/2-.012))])
        for a,b in zip(V,V[1:]):
            for i in range(4): bm.faces.new((a[i],b[i],b[(i+1)%4],a[(i+1)%4]))
        bm.faces.new(V[0]);bm.faces.new(V[-1][::-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);put(bm,BLK,0,0,zc,smooth=False)
        cyl(.018,.24,STEEL,0,.07,.01);rbox(.24,.17,.01,STEEL,0,.06,0,.004);rbox(.09,.06,.09,BLK,0,.045,zc-.045,.01)
def kbd(x=0,y=-.2,z=.74):
    rbox(.42,.13,.014,BLK,x,y,z,.005)
    for r in range(4): rbox(.40,.024,.008,mat('keys',(.10,.105,.115),.6),x,y-.045+r*.03,z+.012,.002)
    rbox(.06,.10,.028,WHITE,x+.31,y,z,.012,3)
def mug(x,y,z=.74,m=WHITE): cyl(.037,.09,m,x,y,z,.04,24);cyl(.033,.004,mat('kopi',(.05,.022,.01),.15),x,y,z+.084,b=0,n=20);tube([(x+.036,y,z+.07),(x+.066,y,z+.066),(x+.068,y,z+.032),(x+.038,y,z+.022)],.006,m,6)
def papers(x,y,z=.74,n=3,seed=1):
    random.seed(seed)
    for i in range(n): rbox(.21,.297,.002,mat('kertas',(.86,.85,.82),.9),x+random.uniform(-.03,.03),y+random.uniform(-.03,.03),z+i*.0025,0,r=(0,0,random.uniform(-.4,.4)))
def books(w,m0,x,y,z,h=.25,seed=1,d=.17,dens=.85):
    random.seed(seed);u=0;C=[(.55,.50,.42),(.10,.14,.20),(.42,.12,.08),(.12,.25,.22),(.75,.72,.66),(.24,.24,.26),(.60,.38,.12),(.16,.20,.32),(.80,.78,.74)]
    while u<w-.03:
        t=random.uniform(.020,.050)
        if random.random()<dens: i=random.randrange(len(C));hh=h*random.uniform(.72,1);rbox(t-.002,d*random.uniform(.8,1),hh,mat('bk%d'%i,C[i],.7),x+u+t/2,y,z,.002,1)
        else: u+=random.uniform(.03,.10)
        u+=t
def chair(m=F_GREY,r=0,x=0,y=0,arm=True):
    with at(x,y,0,r):
        for i in range(5):
            a=i/5*2*PI+.3;tube([(0,0,.10),(math.cos(a)*.17,math.sin(a)*.17,.095),(math.cos(a)*.31,math.sin(a)*.31,.075)],lambda u:.024-.008*u,CHROME,8);sph(.028,BLK,math.cos(a)*.31,math.sin(a)*.31,.028,(1,1,1),12)
        cyl(.026,.3,CHROME,0,0,.1);rbox(.24,.24,.04,BLK,0,0,.395,.012);rbox(.50,.49,.085,m,0,0,.43,.038,4,puff=.018,sub=2)
        bm=bmesh.new();N,Mz=10,10;V=[]
        for i in range(N+1):
            row=[]
            for j in range(Mz+1):
                u=i/N-.5;v=j/Mz;ww=.47*(1-.25*max(0,v-.55)**1.5-.10*(1-v)**3);zz=.12+v*.62;row.append((u*ww,.235+.05*v+.05*math.sin(v*PI*1.1)*-1-(.055)*(1-(2*u)**2)*-1*.6,zz))
            V.append(row)
        def sh(o): return [[bm.verts.new((p[0],p[1]+o,p[2])) for p in r] for r in V]
        A,B=sh(0),sh(.035)
        for i in range(N):
            for j in range(Mz): bm.faces.new((A[i][j],A[i+1][j],A[i+1][j+1],A[i][j+1]));bm.faces.new((B[i][j],B[i][j+1],B[i+1][j+1],B[i+1][j]))
        for j in range(Mz): bm.faces.new((A[0][j],A[0][j+1],B[0][j+1],B[0][j]));bm.faces.new((A[N][j],B[N][j],B[N][j+1],A[N][j+1]))
        for i in range(N): bm.faces.new((A[i][0],B[i][0],B[i+1][0],A[i+1][0]));bm.faces.new((A[i][Mz],A[i+1][Mz],B[i+1][Mz],B[i][Mz]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);put(bm,m,0,0,.42);tube([(0,.1,.41),(0,.29,.44),(0,.315,.62),(0,.29,.80)],.02,BLK,8)
        if arm:
            for s in(-1,1): tube([(s*.2,.05,.41),(s*.29,.05,.42),(s*.29,.05,.64)],.014,BLK,6);rbox(.07,.24,.025,BLK,s*.29,.0,.64,.01,3)
def sofa(w=2.5,d=.92,m=F_SAND,n=3,ch=0):
    for x in(-w/2+.12,w/2-.12):
        for y in(-d/2+.1,d/2-.1): cyl(.014,.11,BLKM,x,y,0,n=12)
    rbox(w-.03,d-.03,.17,m,0,0,.105,.03,3);iw=w-.36;cw=iw/n
    for i in range(n):
        x=-iw/2+cw*(i+.5);rbox(cw-.012,d-.24,.17,m,x,-.10,.275,.045,4,puff=.025,sub=2);rbox(cw-.02,.20,.42,m,x,.26,.42,.06,4,r=(-.16,0,0),sub=1)
    rbox(w,.17,.56,m,0,d/2-.085,.12,.045,4)
    for s in(-1,1): rbox(.18,d,.42,m,s*(w/2-.09),0,.12,.05,4)
def armchair(m=F_TEAL,x=0,y=0,r=0):
    with at(x,y,0,r):
        for a in(.6,2.54,3.74,5.68): tube([(math.cos(a)*.20,math.sin(a)*.20,.30),(math.cos(a)*.34,math.sin(a)*.34,0)],lambda u:.018-.006*u,WAL,8)
        rbox(.66,.62,.17,m,0,-.03,.27,.06,4,puff=.03,sub=2)
        bm=bmesh.new();N=22;V=[]
        for i in range(N+1):
            t=i/N;a=-.35+t*(PI+.7);h=.30+.46*math.sin(max(0,min(PI,a)))**1.3;q=[]
            for (ro,zz) in((.37,0),(.42,h*.5),(.46,h*.92),(.445,h),(.39,h*.97),(.35,h*.5),(.31,0)): q.append(bm.verts.new((math.cos(a)*ro,math.sin(a)*ro*.92-.02,.27+zz)))
            V.append(q)
        for a,b in zip(V,V[1:]):
            for j in range(6): bm.faces.new((a[j],b[j],b[j+1],a[j+1]))
        bm.faces.new(V[0]);bm.faces.new(V[-1][::-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);put(bm,m)
def rtable(r=.45,h=.42,top=MARB,x=0,y=0,base=BRASS):
    cyl(r,.025,top,x,y,h-.025,n=56,b=.006);cyl(.022,h-.03,base,x,y,.01);cyl(r*.55,.014,base,x,y,0,n=40)
def rug(r,m,x,y): cyl(r,.016,m,x,y,.012,n=72,b=.005,k='lm')
def pillow(m,x,y,z,r=(0,0,0),s=.42): 
    bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=9,y_segments=9,size=s/2);g=[v.co.copy() for v in bm.verts]
    for v in bm.verts:
        u,w=2*v.co.x/s,2*v.co.y/s;v.co.z=.075*(max(0,(1-u**2)*(1-w**2)))**.42;k=1-.07*(abs(u*w));v.co.x*=k;v.co.y*=k
    b2=bm.verts[:];f2=bm.faces[:];d=bmesh.ops.duplicate(bm,geom=f2)
    for e in d['geom']:
        if isinstance(e,bmesh.types.BMVert): e.co.z*=-1
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    put(bm,m,x,y,z,r)
def holo(x,y,r,m,h=.72):
    cyl(r,h-.1,mat('gloss',(.03,.034,.042),.12,.3),x,y,0,r*.86,64,.012);cyl(r*1.04,.05,BLKM,x,y,h-.1,n=64,b=.012);cyl(r*.93,.012,mat('gloss2',(.012,.016,.024),.05,.2),x,y,h-.05,n=64,b=.003)
    for q,z in((r*.96,h-.044),(r*.60,h-.036)): tube([(x+math.cos(i/48*2*PI)*q,y+math.sin(i/48*2*PI)*q,z) for i in range(48)],.009,m,6,'em',True)
    tube([(x+math.cos(i/48*2*PI)*r*1.02,y+math.sin(i/48*2*PI)*r*1.02,.03) for i in range(48)],.012,m,6,'em',True)
def lamp(x,y,r=0):
    with at(x,y,0,r):
        cyl(.16,.03,MARB,0,0,0,n=40);tube([(0,0,.02),(0,0,1.0)]+[(.62*(1-math.cos(t))*1.0,0,1.0+.86*math.sin(t)) for t in[i/12*PI*.62 for i in range(1,13)]],.011,BRASS,8);q=(.62*(1-math.cos(PI*.62)),0,1.0+.86*math.sin(PI*.62));cyl(.05,.16,BRASS,q[0],0,q[2]-.16,.03);cyl(.19,.13,mat('kap',(.80,.74,.64),.8),q[0],0,q[2]-.27,.10,40,.004,cap=False);sph(.055,E_WH,q[0],0,q[2]-.22,k='em')
def robot(x,y,r):
    with at(x,y,0,r):
        cyl(.21,.10,BLK,0,0,.03,.22,40,.03);rbox(.42,.36,.56,WHITE,0,0,.11,.13,6);rbox(.40,.32,.27,WHITE,0,-.01,.70,.115,6);rbox(.31,.05,.17,mat('visor',(.006,.008,.012),.06),0,-.155,.755,.05,4);tube([(-.175,-.0,.688),(.175,0,.688)],.012,BLKM,8)
        for s in(-1,1): sph(.021,E_CY,s*.065,-.182,.84,(1,.4,1.5),14,'em')
        tube([(.12*math.cos(i/24*2*PI),-.185,.42+.12*math.sin(i/24*2*PI)) for i in range(24)],.006,E_CY,6,'em',True)
# ---------- ruang ----------
def rooms():
    # BERITA
    screen('news',4.9,2.04,-6.55,Y-.40,1.62,1.7)
    with at(-8.9,3.05,0,.62): desk(1.9,.82);monitor('m5',.78,-.42,.18,.14);monitor('m4',.78,.42,.18,-.14);kbd(0,-.18);mug(.75,-.2);papers(-.72,-.22,seed=3);chair(F_NAVY,PI+.2,.05,-.72)
    # kamera studio & lampu softbox
    with at(-4.55,2.55,0,-.5):
        for i in range(3): a=i/3*2*PI+.5;tube([(0,0,1.22),(math.cos(a)*.36,math.sin(a)*.36,0)],.013,BLKM,6)
        rbox(.14,.34,.16,BLK,0,0,1.27,.02,3);cyl(.055,.16,BLK,0,.17,1.27,r=(PI/2,0,0));cyl(.05,.01,mat('lensa',(.02,.03,.06),.03),0,.255,1.345,r=(PI/2,0,0));rbox(.02,.14,.10,BLKM,-.11,-.12,1.36,.004);sph(.012,E_RED,.05,-.18,1.42,n=10,k='em')
    with at(-9.75,4.65,0,.75):
        for i in range(3): a=i/3*2*PI;tube([(0,0,.7),(math.cos(a)*.34,math.sin(a)*.34,0)],.011,BLKM,6)
        tube([(0,0,.0),(0,0,1.95)],.013,BLKM,6);rbox(.62,.16,.86,BLK,0,-.02,1.62,.03,2);plane(.56,.80,E_WH,0,-.105,2.05,k='em')
    rbox(.62,.05,.17,BLK,-4.35,Y-.42,2.62,.02,3);plane(.54,.10,E_RED,-4.35,Y-.448,2.705,k='em')
    # RISET
    screen('research',4.3,1.87,-.35,Y-.38,1.70,1.7)
    with at(2.62,Y-.52,0):
        rbox(1.0,.34,2.6,WAL,.05,0,0,.006,k='lm')
        for i in range(6): rbox(.92,.30,.40,BLK,.05,-.028,.06+i*.42,.0);books(.86,None,-.38,-.09,.065+i*.42,.32,i+4,.24,.985 if i!=3 else .55);rbox(.94,.34,.02,OAKT,.05,-.012,.045+i*.42,.002)
        rbox(.92,.02,.018,E_WARM,.05,-.16,2.555,0,k='em')
    with at(-1.0,3.0,0): desk(2.1,.86);monitor('m1',.86,-.46,.2,.12);monitor('m2',.86,.46,.2,-.12);kbd(0,-.18);mug(.86,-.22,m=mat('mugg',(.12,.32,.24),.4));papers(-.80,-.2,seed=8,n=5);chair(F_GREY,PI-.45,.12,-.80)
    tree(-3.05,5.1,2.05,11);tree(3.05,2.3,1.35,5,mat('potg',(.10,.13,.12),.5),34,.2)
    # KEPEMILIKAN
    screen('owner',3.35,1.563,5.75,Y-.40,1.80,1.6)
    for i in range(3):
        x=8.05+i*.66;rbox(.62,.9,2.15,BLKM,x,Y-.95,0,.012,k='lm');plane(.52,1.98,mat('RACK',(.02,.02,.025),.3,tex=TX+'rack.jpg',etex=TX+'rack_e.jpg',es=5),x,Y-1.405,1.07,k='em',name='RACK')
    with at(5.65,3.3,0): desk(1.9,.84,WAL);chair(LEATH,0,.0,.70);rbox(.34,.235,.014,STEEL,0,.12,.74,.005);plane(.33,.21,BLK,0,-.035,.865,(PI/2+.25+PI,0,0),k='v');rbox(.335,.012,.215,STEEL,0,-.02,.755,.004,r=(.25,0,0));mug(.62,.05);papers(-.55,.02,seed=5);
    with at(5.65,3.3,0): cyl(.09,.012,BRASS,-.8,-.18,.74);tube([(-.8,-.18,.75),(-.8,-.18,1.12),(-.62,-.18,1.20)],.007,BRASS,6);cyl(.07,.06,BRASS,-.6,-.18,1.15,.03);sph(.028,E_WH,-.6,-.18,1.15,n=12,k='em')
    holo(8.55,2.95,.58,E_GO);tree(10.15,4.75,1.9,21)
    # PSIKOLOGI
    rug(1.65,C_LAV,-7.7,-3.5);armchair(F_LAV,-8.55,-3.25,PI/2+.35+PI);armchair(F_CREAM,-6.75,-3.75,PI/2-.55);rtable(.30,.50,MARB,-7.75,-2.65);mug(-7.68,-2.6,.50);books(.0,None,0,0,0)
    lamp(-9.55,-2.35,-.35);tree(-9.75,-4.55,1.7,31);tree(-4.35,-2.05,1.5,37,n=38)
    with at(-9.95,-3.35,0,PI/2):rbox(1.3,.32,.62,WAL,0,0,0,.01,k='lm');books(.8,None,-.6,-.02,.62,.24,17)
    with at(-5.35,-2.35,0,-.25): cyl(.40,.05,BLKM,0,0,0,n=48,b=.012);tube([(0,0,.04),(0,0,.42)],.025,BLKM,10);rbox(.9,.05,.03,BLKM,0,0,.42,.01)
    # MAKRO
    rug(1.75,C_TEAL,-.35,-3.55);holo(-.05,-3.6,.80,E_CY,.70)
    with at(2.25,-2.65,0,-.42): desk(1.7,.8);monitor('macro',.98,0,.17,0,s=1.5);kbd(0,-.2);mug(-.62,-.16,m=mat('mugo',(.65,.24,.06),.4));chair(F_MUST,PI+.4,.1,-.76)
    # KOMANDO
    rbox(3.5,1.05,.09,mat('gloss',r=.12),0,.05,.80,.03,3);m=mat('SCR_table',(0,0,0),.12,etex=SC+'table.png',es=1.7);plane(3.28,.90,m,0,.05,.8935,(0,0,0),name='SCR_table')
    for s in(-1,1): rbox(.5,.62,.80,mat('gloss',r=.12),s*1.05,.05,0,.05,4);rbox(.52,.64,.015,E_CY,s*1.05,.05,.02,0,k='em')
    tube([(-1.74,-.475,.815),(1.74,-.475,.815)],.008,E_CY,6,'em')
    # LIFT KACA
    cyl(.98,.07,STEEL,-9.0,-.05,0,n=64,b=.01);cyl(.90,.012,CON,-9.0,-.05,.07,n=64,b=0);cyl(1.0,.16,BLKM,-9.0,-.05,3.05,n=64,b=.02);cyl(.86,.012,E_WH,-9.0,-.05,3.035,n=64,b=0,k='em')
    G=MAT['GLASS'];cyl(.95,2.98,G,-9.0,-.05,.07,n=48,b=0,cap=False,k='gl')
    for i in range(4): a=i/4*2*PI+PI/4;rbox(.05,.05,2.98,STEEL,-9.0+math.cos(a)*.95,-.05+math.sin(a)*.95,.07,.006)
    for z in(.12,3.0): tube([(-9+math.cos(i/64*2*PI)*.99,-.05+math.sin(i/64*2*PI)*.99,z) for i in range(64)],.014,E_CY,6,'em',True)
    # KELUARGA
    with at(6.35,-2.35,0): sofa(2.7,.94,F_SAND,3);pillow(F_RUST,-.92,.02,.62,(1.15,0,.12));pillow(F_CREAM,.95,.04,.62,(1.15,0,-.15));
    with at(4.55,-3.75,0,PI/2): sofa(1.55,.90,F_SAND,2);pillow(F_TEAL,.42,.03,.62,(1.15,0,-.1),.40)
    slab([(5.15+p[0],-4.0+p[1]) for p in rrect(0,0,0)] if False else [(p[0]+6.6,p[1]-3.95) for p in rrect(1.75,1.05,.12,6)],.016,C_CREAM,.012,.004);cyl(.46,.03,MARB,6.35,-3.75,.35,n=56,b=.008);cyl(.05,.34,BRASS,6.35,-3.75,.01);cyl(.26,.015,BRASS,6.35,-3.75,.028,n=40);cyl(.28,.03,OAKT,6.98,-3.95,.25,n=48,b=.008);cyl(.035,.24,BLKM,6.98,-3.95,.01);cyl(.17,.012,BLKM,6.98,-3.95,.028,n=36)
    papers(6.25,-3.72,.38,2,4);mug(6.5,-3.65,.38);cyl(.045,.15,mat('vas',(.75,.70,.62),.5),6.1,-3.88,.38,.06);random.seed(4);[fern(6.1,-3.88,.5,.28,7) for _ in range(2)]
    # mainan
    C=[(.80,.14,.10),(.95,.68,.10),(.10,.42,.75),(.16,.56,.30)];random.seed(9)
    for i in range(11): c=i%4;rbox(.115,.115,.115,mat('toy%d'%c,C[c],.42),8.15+random.uniform(-.5,.35),-4.95+random.uniform(-.25,.3),.0+(.0 if i<8 else .117),.012,2,r=(0,0,random.random()))
    with at(9.35,-4.55,0,.4):
        P=[];h=1.55
        for i in range(4): a=i/4*2*PI+PI/4;P.append((math.cos(a)*.66,math.sin(a)*.66));tube([(P[i][0],P[i][1],0),(-P[i][0]*.18,-P[i][1]*.18,h+.24)],.014,OAKT,6)
        bm=bmesh.new();tp=bm.verts.new((0,0,h));v=[bm.verts.new((p[0]*1.02,p[1]*1.02,.01)) for p in P]
        for i in(0,1,3): bm.faces.new((v[i],v[(i+1)%4],tp))
        a,b=Vector((P[2][0],P[2][1],.01)),Vector((P[3][0],P[3][1],.01));q=[bm.verts.new(a.lerp(b,t)) for t in(.18,.82)];mm=bm.verts.new((0,-.12,h*.86));bm.faces.new((v[2],q[0],mm,tp));bm.faces.new((q[1],v[3],tp,mm));put(bm,F_CREAM,smooth=False)
        cyl(.55,.05,F_PINK,0,0,.01,n=40,b=.02)
    # bar kopi
    with at(10.05,-2.55,0,-PI/2):
        rbox(2.1,.62,1.0,WAL,0,0,0,.01,k='lm');rbox(2.2,.70,.04,MARB,0,0,1.0,.008,k='lm');n=28
        for i in range(n): rbox(.045,.03,.90,WAL,-1.0+i*2.0/(n-1),-.32,.05,.014,2)
        rbox(.42,.40,.34,CHROME,-.55,.06,1.04,.04,4);rbox(.38,.30,.05,BLK,-.55,-.02,1.10,.01);cyl(.02,.10,BLK,-.62,-.1,1.24);cyl(.02,.10,BLK,-.48,-.1,1.24);[cyl(.032,.06,WHITE,.1+i*.09,.12,1.04,.036,20) for i in range(5)];cyl(.10,.02,WHITE,.75,-.05,1.04,.13,32);[sph(.038,mat('jeruk',(.90,.36,.04),.45),.75+dx,-.05+dy,1.085+dz) for dx,dy,dz in((0,.04,0),(.05,-.03,0),(-.05,-.02,0),(0,0,.055))]
        rbox(2.0,.02,.015,E_WARM,0,-.33,.975,0,k='em')
        for x in(-.5,.45):
            with at(x,-.72): cyl(.17,.05,LEATH,0,0,.68,n=36,b=.02);cyl(.022,.66,BLKM,0,0,.02);cyl(.20,.02,BLKM,0,0,0,n=36);tube([(math.cos(i/24*2*PI)*.14,math.sin(i/24*2*PI)*.14,.25) for i in range(24)],.009,BLKM,6,closed=True)
    rbox(.9,.03,.62,BLK,-9.0,Y-.42,2.05,.004) if False else None
    tree(10.1,-4.95,1.45,51,n=40);tree(9.9,.25,2.0,61);tree(-3.1,-1.95,.0001,1) if False else None
def probes():
    m=mat('probe',(.5,.5,.5),1)
    for z in(.35,1.25):
        for j in range(11):
            for i in range(20):
                bm=bmesh.new();v=[bm.verts.new(p) for p in((.012,0,0),(-.012,0,0),(0,.012,0),(0,-.012,0),(0,0,.012),(0,0,-.012))]
                for a,b,c in((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)): bm.faces.new((v[a],v[b],v[c]))
                o=put(bm,m,-10.45+i*1.1,-5.5+j*1.1,z);o['sm']=0
def lights():
    L=[]
    def area(x,y,z,w,d,p,c):
        l=bpy.data.lights.new('A','AREA');l.shape='RECTANGLE';l.size=w;l.size_y=d;l.energy=p;l.color=c;o=bpy.data.objects.new('A',l);o.location=(x,y,z);bpy.context.collection.objects.link(o);L.append(o)
    W,Nn=(1,.79,.58),(1,.88,.74)
    area(-7.1,3.3,3.3,4.8,2.2,230,(1,.88,.78));area(0,3.3,3.3,4.6,2.2,250,Nn);area(7.1,3.3,3.3,4.8,2.2,215,W);area(-7.2,-3.4,3.3,4.6,2.4,215,W);area(0,-3.4,3.3,4.2,2.2,185,(1,.9,.8));area(7.0,-3.4,3.3,4.8,2.4,260,W);area(0,0,3.4,16,.5,170,Nn)
    return L

def finish():  # UV kotak skala meter + tepi tajam
    for o in OBJ:
        me=o.data
        if o['k'] in('scr',) or not me.materials: continue
        if o.get('sm'): me.set_sharp_from_angle(angle=math.radians(38))
        m=me.materials[0]
        if 'UVMap' in me.uv_layers: continue
        n=len(me.polygons);L=len(me.loops);nl=np.empty(n*3,'f');me.polygons.foreach_get('normal',nl);nl=np.abs(nl.reshape(-1,3));co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);M=np.array(o.matrix_world);
        big=max(abs(M[0][3]),abs(M[1][3]))
        off=np.array([M[0][3],M[1][3],M[2][3]]) if o['k']=='lm' and o.dimensions.x>4 else np.array([(sum(map(ord,o.name))%97)/13.,(sum(map(ord,o.name))%89)/7.,0])
        vi=np.empty(L,'i');me.loops.foreach_get('vertex_index',vi);ls=np.empty(n,'i');lt=np.empty(n,'i');me.polygons.foreach_get('loop_start',ls);me.polygons.foreach_get('loop_total',lt);ax=np.repeat(nl.argmax(1),lt);order=np.concatenate([np.arange(a,a+b) for a,b in zip(ls,lt)]) if n else []
        p=(co+off)[vi];axs=np.empty(L,'i');axs[order]=ax;uv=np.where((axs==2)[:,None],p[:,[0,1]],np.where((axs==0)[:,None],p[:,[1,2]],p[:,[0,2]]))
        sz=o.dimensions
        if m.name.startswith('walnut') and sz.z>max(sz.x,sz.y)*.4: uv=np.where((axs!=2)[:,None],uv[:,::-1],uv)
        if m.name in('oaktop',) and sz.y>sz.x: uv=uv[:,::-1]
        l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',(uv/m.get('uv',1)).astype('f').ravel())
