# Situs umum per bidang usaha: dipakai emiten yang belum punya model khusus. Nama kode ditulis aplikasi pada papan.
from situs import *
from gedung import *
import gedung as GD
RUMPUT=(104,114,58)
def lahan(s,tanah=(160,142,112)):
    p=s.p;p.dasar(p.tex('leafy_grass',2.4,srgb(*RUMPUT),kon=.9)*(.74+.5*p.n1)[...,None]);p.lap(p.tex('dirt_aerial_03',5.,srgb(*tanah),kon=.8)*(.82+.36*p.n1)[...,None],ss(.58,.70,p.n1*.6+p.n2*.4)*.5);return p
def mobil_parkir(s,x0,z0,nx,nz,dx=.37,dz=.62,isi=.8,ry=pi/2,k=.80,rg=None,jarak=2,C=(0xf4f2ec,0xf4f2ec,0xb9bfc4,0x24282d,0xb23327,0x2c5f96,0x8d949a)):
    for j in range(nz):
        for i in range(nx):
            if rg.random()<isi:s.pasang('mobil',x0+i*dx,z0+j*dz+(j//jarak)*.42,ry if j%2 else -ry,k,int(rg.choice(C)))
def garis_parkir(p,x0,z0,nx,nz,dx=.37,dz=.62,jarak=2):
    for j in range(nz):
        z=z0+j*dz+(j//jarak)*.42
        for i in range(nx+1):p.lap(srgb(206,204,194)*np.ones(3),ss(.016,.006,np.abs(p.X-(x0-dx/2+i*dx)))*(np.abs(p.Z-z)<.26)*.8)
def taman(s,L,rg,h=(.7,1.2),J=(0,1,3)):
    for x,z in L:
        if all(np.hypot(q[0]-x,q[2]-z)>.45 for q in s.pohon):s.pohon.append([x,-.03,z,rg.uniform(*h),int(rg.choice(J)),rg.uniform(-.9,.9)])
def tepi_pohon(s,n,rg,buang,r0=.82):
    t=k=0
    while k<n and t<n*30:
        t+=1;a=rg.uniform(0,2*pi);r=s.R*np.sqrt(rg.uniform(r0*r0,1.));x,z=r*cos(a),r*sin(a)
        if any(b(x,z) for b in buang) or any(np.hypot(q[0]-x,q[2]-z)<.65 for q in s.pohon):continue
        s.pohon.append([x,-.05,z,rg.uniform(.9,1.5),int(rg.choice([0,1,2,3,5])),rg.uniform(-1,1)]);k+=1
def sawit():
    s=Situs('U_SAWIT',10,301,K=2);p=lahan(s,(150,118,82));m=s.m;X,Z=p.X,p.Z;rg=np.random.default_rng(3)
    p.lap(p.tex('dirt',2.6,srgb(168,132,96),kon=.8)*(.84+.3*p.n1)[...,None],ss(.35,-.2,kotak(X,Z,0,.4,11.4,8.2,0,.8)));p.beton(0,-.4,9.4,4.6,0,(160,157,149),1.);p.jalantanah([(0,10.4),(0,4),(-2.6,3.1),(-5.6,3.0)],.55,(172,136,100));p.jalantanah([(-10.4,3.2),(10.4,3.2)],.50,(172,136,100));p.jalantanah([(-6.2,-10),(-6.2,3)],.40,(172,136,100));p.jalantanah([(6.4,-10),(6.4,3)],.40,(172,136,100))
    gudang(m,.2,-1.1,2.5,5.2,1.35,pi/2,0xe2e4df,0x4f8f63,.34,.16,4);gudang(m,-1.4,1.0,1.4,2.2,.85,pi/2,0xe2e4df,0x5f9f73,.30,0,2);m.box(3.5,.05,-1.5,1.3,1.9,1.3,DIN,0xcfd3d2,top=ATP,tcol=0x8d9699);cerobong(m,4.7,-1.9,4.4,.17,False,.05,0xb9bdbd);cerbong2(m,4.1,-2.6,3.4,.08,.05);s.asap+=[[4.7,4.5,-1.9,.62],[4.1,3.5,-2.6,.40]]
    for i in range(4):tangkim(m,-4.0+(i%2)*1.25,-2.3+(i//2)*1.2,.50,.92,0xeef0ec,.05,22,0x3f8f5f if i<2 else None)
    for i in range(3):bejana(m,(1.3,.48,1.05+i*.42),(3.3,.48,1.05+i*.42),.17,CAT,0xc9cdcb,2,.05)
    for x,z in((-2.5,-2.7),(-1.7,-2.7)):silo(m,x,z,.30,1.5,.05,0xdadcd8,.3)
    konveyor(m,(-3.3,.35,2.0),(-1.4,1.75,-.6),.16,.18);p.noda(-4.2,2.0,1.7,.6,srgb(120,64,34))
    for i in range(9):x,z=-4.9+rg.uniform(0,2.0),1.35+rg.uniform(0,1.1);m.cone(x,.02,z,rg.uniform(.22,.40),rg.uniform(.16,.30),10,KRT,[0xd98a4a,0xc9703a,0xb85a30][i%3])
    for k,(x,z,a,b,c) in enumerate(((-2.4,5.6,1.5,.75,0x6f7a3f),(1.0,5.7,1.4,.75,0x5f7f55),(4.2,5.6,1.4,.8,0x4f7f70))):P=[(x+a*cos(t)*(1+.05*sin(3*t)),z+b*sin(t)) for t in np.arange(26)/26*2*pi];kolam(m,P[::-1],.03,c);p.lap(srgb(130,104,76)*np.ones(3),ss(.22,.04,np.hypot((X-x)/a,(Z-z)/b)-1.02)*.9)
    kantor(m,4.4,1.7,1.5,.8,2,0,0xf0ece0);papan_nama(s,-1.7,7.3,0,2.4);[s.pasang('trukt',x,z,r,.62,0xe0a322) for x,z,r in((-5.3,2.5,.4),(-3.4,3.0,3.0))];s.pasang('tangki',-5.2,-1.4,pi/2,.95);s.pasang('tangki',-5.2,.1,pi/2,.95)
    s.gerak+=[dict(o='lori',p=[[-10,.04,3.2],[10,.04,3.2]],n=4,v=.7,k=.85,c=[0xe0a322,0xe9e6de,0x2f6ea8],w=.17),dict(o='tangki',p=[[0,.04,10],[0,.04,4.2]],n=1,v=.5,k=.85,w=.15)]
    for j in range(-12,13):
        for i in range(-11,12):
            x=i*.98+(j%2)*.49;z=j*.85
            if np.hypot(x,z)>9.7 or (abs(x)<6.0 and -4.2<z<4.2) or (abs(z-5.6)<1.25 and -4.2<x<5.9) or abs(z-3.2)<.75 or abs(x+6.2)<.55 or abs(x-6.4)<.55 or (abs(x)<.9 and z>3) or (abs(x+1.7)<1.7 and 6.7<z<8.4):continue
            s.pohon.append([x+rg.uniform(-.05,.05),-.03,z+rg.uniform(-.05,.05),rg.uniform(1.0,1.25),6+int(rg.random()<.5),rg.uniform(-.5,.3)])
    for x,z in((-3,-3.2),(0,-2.9),(3,-3.2),(-5,.4),(5.4,-.4),(1.6,2.3),(-2.4,2.4),(4.4,2.6)):s.tiang(x,z,1.0,.9,5.)
    p.tepi((102,112,56));s.ekspor(4.9)
def kincir():
    s=Situs('U_KINCIR',10,311,K=2);p=lahan(s);m=s.m;X,Z=p.X,p.Z;rg=np.random.default_rng(4)
    for P in([(-10.4,1.4),(10.4,1.4)],[(-5.6,1.4),(-5.6,-6.4)],[(5.4,1.4),(5.4,-6.4)],[(0,1.4),(0,10.4)],[(-6.4,5.6),(6.4,5.6)]):p.jalantanah(P,.34,(176,164,140),3)
    KT=[(-5.6,-6.6,1.12),(0,-7.6,1.12),(5.4,-6.6,1.12),(-7.6,5.4,.96),(7.6,5.4,.96)];s.extra['baling']=[]
    for i,(x,z,k) in enumerate(KT):
        p.lap(p.tex('gravel_floor_02',1.6,srgb(172,166,152))*(.85+.3*p.n1)[...,None],ss(1.02,.92,np.hypot(X-x,Z-z)));m.push(x,0,z,0,k);m.cyl(0,0,0,.42,.42,.08,20,BTN,0xb9b6ad,nv=1);m.cyl(0,.08,0,.20,.11,6.4,18,CAT,0xf2f3f1,False,nv=5);m.box(0,6.44,-.16,.34,.34,.98,CAT,0xf2f3f1,sub=0,bot=True);m.cyl(0,6.61,.36,.001,.001,.01,4,CAT,0xffffff,False,nv=1);m.box(.52,.08,.20,.30,.26,.24,CAT,0xd9dcd9,sub=0);m.box(0,.08,.205,.10,.24,.012,CAT,0x8d9599,sub=0);m.pop();s.extra['baling'].append([x,6.61*k,z+.42*k,k,i])
    def pv(x0,x1,z0,z1):
        z=z0
        while z<=z1:
            x=x0
            while x<=x1:
                if not(any(np.hypot(x-a,z-b)<1.3 for a,b,_ in KT)):
                    a,b,h0,h1=x-.60,x+.60,.16,.44;m.quad((a,h0,z+.27),(b,h0,z+.27),(b,h1,z-.27),(a,h1,z-.27),PV,0xffffff,sub=0);m.quad((b,h0-.015,z+.27),(a,h0-.015,z+.27),(a,h1-.015,z-.27),(b,h1-.015,z-.27),GAL,0xb9bdbf,sub=0);[m.rod((q,0,z),(q,.30,z),.012,GAL,0xaab0b4,4) for q in(x-.4,x+.4)]
                x+=1.27
            z+=.86
    pv(-4.4,4.2,-5.3,.4);pv(-4.8,-1.2,2.7,4.8);pv(1.2,4.8,2.7,4.8);p.lap(p.tex('sparse_grass',3.,srgb(122,122,72))*(.8+.4*p.n1)[...,None],ss(.3,-.2,kotak(X,Z,0,-2.4,10.2,7.0))*.55)
    for x,z in((-5.0,.6),(4.8,.6),(-.05,2.3)):m.box(x,0,z,.62,.30,.28,KNT,0xe9ece9,sub=0);m.box(x+.5,0,z,.24,.26,.24,LVR,0x9aa7a0,sub=0)
    p.beton(-6.9,8.0-.4,3.2,2.0,0,(166,163,155),.8);gardu(m,-7.0,7.3,0,2) if False else None;p.beton(6.6,-1.6,2.4,3.4,0,(166,163,155),.8);gardu(m,6.7,-1.6,-pi/2,3);[sutet(m,x,z,3.0,.3) for x,z in((8.6,-3.8),(9.2,1.0))];kantor(m,2.2,6.8,1.5,.8,1,0,0xf0ece0);papan_nama(s,-2.6,7.4,0,2.4);mobil_parkir(s,1.7,8.0,4,1,.40,.6,.9,pi/2,.8,rg)
    s.gerak+=[dict(o='mobil',p=[[-10,.04,1.4],[10,.04,1.4]],n=3,v=.8,k=.85,c=[0xf4f2ec,0xb23327,0x2c5f96],w=.12)];tepi_pohon(s,60,rg,[lambda x,z:abs(z-1.4)<.7,lambda x,z:any(np.hypot(x-a,z-b)<1.6 for a,b,_ in KT),lambda x,z:abs(x)<.7 and z>0,lambda x,z:kotak(np.float64(x),np.float64(z),6.7,-1.6,3.2,4.4)<.2],.86)
    for x,z in((-5,1.9),(5,1.9),(6.6,.4),(2.2,7.6),(-2.6,8.2),(0,-5.9)):s.tiang(x,z,.9,.8,4.4)
    p.tepi();s.ekspor(7.4)
def silang(m,x,y,z,k,c=0x2f9a63):m.box(x,y-.5*k,z,.34*k,k,.03,CAT,c,sub=0,g=.35);m.box(x,y-.17*k,z+.004,k,.34*k,.03,CAT,c,sub=0,g=.35)
def sehat():
    s=Situs('U_SEHAT',10,321,K=2);p=lahan(s);m=s.m;X,Z=p.X,p.Z;rg=np.random.default_rng(5);p.beton(0,-.8,12.4,8.4,0,(176,174,167),.9)
    for P in([(-10.4,5.0),(10.4,5.0)],[(0,5.0),(0,10.4)],[(-7.2,5.0),(-7.2,-7.2)],[(-7.2,-6.4),(7.2,-6.4)],[(7.2,-6.4),(7.2,5.0)]):p.aspal(P,.40,True,True,0)
    W=0xf4f4f0
    for (x,z,w,d,h,l,c) in((0,-2.2,5.2,1.7,3.3,PT,0xffffff),(-3.2,-.2,1.6,3.4,2.1,PT,0xffffff),(3.2,-.2,1.6,3.4,2.1,PT,0xffffff),(0,.4,3.2,1.7,1.1,HT,0xffffff)):
        P=seg8(w,d,0,x,z);badan(m,P,.03,h,l,c,yb=.03,par=.14,pc=W);mesin(m,x,z,w*.8,d*.8,h,rg,6,h>2)
    m.box(0,.03,-2.2,1.0,4.5,1.9,PLS,W,top=BTN,tcol=0xb9bcbd,sub=1.6);heli(m,0,-2.2,4.5,.85);silang(m,0,3.75,-1.22,.62);silang(m,-3.2,1.55,1.52,.42);silang(m,3.2,1.55,1.52,.42);m.box(0,1.05,1.75,2.6,.09,1.1,PLS,W,bot=True,sub=0);[m.box(x,.03,2.15,.09,1.02,.09,PLS,W,sub=0) for x in(-1.15,1.15)];m.box(4.4,.85,.6,.9,.07,1.3,CAT,0xc0392b,bot=True,sub=0);[m.box(4.75,.03,z,.06,.82,.06,CAT,0xd9dcdc,sub=0) for z in(.05,1.15)]
    gudang(m,-4.6,-4.6,1.4,2.2,.8,pi/2,0xe9ebea,0x9fb1b8,.2,0,2);kantor(m,4.4,-4.4,2.4,1.3,3,0,0xf0ece2);p.lap(p.tex('leafy_grass',2.0,srgb(96,116,52),kon=.9)*(.8+.4*p.n1)[...,None],ss(.05,-.05,kotak(X,Z,0,3.6,4.6,1.4,0,.3)));P=lingkar(0,3.55,.62);kolam(m,P,.05,0x4f8f96);m.cyl(0,.0,3.55,.70,.70,.06,26,PLS,0xd9d5c9,False,nv=1)
    garis_parkir(p,-5.7,1.95,7,4,.38,.60);mobil_parkir(s,-5.7,1.95,7,4,.38,.60,.82,pi/2,.8,rg);garis_parkir(p,3.35,2.3,7,3,.38,.60);mobil_parkir(s,3.35,2.3,7,3,.38,.60,.82,pi/2,.8,rg);[s.pasang('mobil',4.42+i*.0,.2+i*.62,0,.95,0xffffff) for i in range(2)]
    papan_nama(s,-2.3,6.9,0,2.6);jl=[(x,z) for x in np.arange(-9.3,9.4,.9) for z in(4.35,5.65) if abs(x)>1.0 and abs(abs(x)-7.2)>.8]+[(x,-5.75) for x in np.arange(-6,6.1,.95)]+[(sx*6.55,z) for sx in(-1,1) for z in np.arange(-5,4,.95)];taman(s,jl,rg,(.7,1.05));taman(s,[(rg.uniform(-2.1,2.1),rg.choice([2.95,4.1])) for _ in range(14)],rg,(.5,.8));tepi_pohon(s,70,rg,[lambda x,z:abs(z-5)<.8,lambda x,z:abs(x)<.8 and z>0,lambda x,z:kotak(np.float64(x),np.float64(z),0,-.7,15.6,12.4)<.3])
    s.gerak+=[dict(o='mobil',p=[[-10,.04,5],[10,.04,5]],n=6,v=.95,k=.9,c=[0xf4f2ec,0x24282d,0xb23327,0x2c5f96],w=.19),dict(o='mobil',p=[[-7.2,.04,5],[-7.2,.04,-6.4],[7.2,.04,-6.4],[7.2,.04,5]],n=3,v=.8,k=.9,c=[0xffffff],w=.16)]
    for x,z in((-5,4.3),(5,4.3),(-1.6,2.6),(1.6,2.6),(-6.4,-2),(6.4,-2),(0,-5.6),(-4.5,1.7),(4.8,2.0),(0,8)):s.tiang(x,z,1.0,.9,4.8)
    p.tepi();s.ekspor(5.2)
def pabrik_mobil():
    s=Situs('U_MOBIL',10,331,K=2);p=lahan(s);m=s.m;X,Z=p.X,p.Z;rg=np.random.default_rng(6);p.beton(-.2,-2.6,13.2,8.4,0,(168,166,159),1.1)
    T=[(cos(a)*7.9*(1 if abs(cos(a))<.8 else .98),5.2+sin(a)*2.5) for a in np.linspace(0,2*pi,49)];p.aspal(T,.42,True,True,0);p.aspal([(-10.4,2.05),(10.4,2.05)],.40,True,True,0);p.aspal([(0,2.05),(0,-6.8)],.32,True,False,0)
    for x,z,w,d,h,at in((-3.7,-4.6,5.6,3.0,1.05,0xe3e6e6),(3.7,-4.6,5.6,3.0,1.05,0xe3e6e6),(-3.7,-1.2,5.6,2.4,.92,0xdadedf)):gudang(m,x,z,d,w,h,pi/2,0xeff1f0,at,.10,.10,6);m.box(x,.36,z+d/2+.015,w*.98,.16,.02,CAT,0x2f6ea8,sub=0)
    for x in(-3.7,3.7):[m.box(x-2.3+i*.66,1.22,-5.05,.56,.02,.95,PV,0xffffff,sub=0) for i in range(8)]
    kantor(m,1.6,.3,2.4,1.0,3,0,0xf0f0ea);m.box(3.6,.03,.3,1.4,.75,1.1,GLS,0xffffff,top=CAT,tcol=0xe9ecec,sub=.8);cerbong2(m,6.6,-5.6,2.4,.09);m.lattice(6.4,0,-2.9,.34,.26,1.7,4,.016,GAL,0xaab0b4);m.cyl(6.4,1.7,-2.9,.42,.42,.55,16,CAT,0xe9ecec);m.cone(6.4,2.25,-2.9,.44,.22,16,CAT,0xd0d5d6)
    for i in range(15):
        for j in range(5):
            if rg.random()<.93:s.pasang('mobil',2.05+i*.30 if False else -6.2+i*.0+.0,0,0,.01) if False else None
    C=(0xf4f2ec,0xf4f2ec,0xf4f2ec,0xb9bfc4,0x24282d,0xb23327,0x2c5f96)
    p.lap(p.tex('aerial_asphalt_01',3.2,srgb(86,86,86),kon=.8)*(.86+.28*p.n1)[...,None],ss(.05,-.05,kotak(X,Z,0,5.2,10.8,3.1,0,.9)))
    for i in range(24):
        for j in range(6):
            if rg.random()<.92 and not(i in(11,12)):s.pasang('mobil',-4.55+i*.395,4.02+j*.47,pi/2,.80,int(rg.choice(C)))
    [s.pasang('lori',x,1.15,ry,.85,c) for x,ry,c in((-5.6,0,0x2f6ea8),(-3.9,0,0xe9e6de),(5.4,pi,0xc8412f))];papan_nama(s,-1.9,8.5,0,2.4);s.gerak+=[dict(o='mobil',p=[[round(float(a),2),.04,round(float(b),2)] for a,b in T],n=5,v=1.7,k=.9,r=1,c=[0xb23327,0x2c5f96,0xf4f2ec,0xe0a322]),dict(o='lori',p=[[-10,.04,2.05],[10,.04,2.05]],n=4,v=.75,k=.88,c=[0x2f6ea8,0xe9e6de,0xc8412f],w=.18)]
    tepi_pohon(s,70,rg,[lambda x,z:abs(z-2.05)<.8,lambda x,z:kotak(np.float64(x),np.float64(z),-.2,-2.6,14,9)<.2,lambda x,z:np.hypot(x/8.6,(z-5.2)/3.2)<1,lambda x,z:abs(x+1.9)<1.6 and z>7.6]);taman(s,[(x,1.35) for x in np.arange(-6.4,6.5,.9) if abs(x-1.6)>1.7 and abs(x)>.5],rg,(.6,.9))
    for x,z in((-6,1.4),(-2,1.4),(4.9,1.4),(-4,5.2),(0,5.2),(4,5.2),(0,-2.9),(-6.6,-3),(6.4,-4.2)):s.tiang(x,z,1.1,1.,5.)
    p.tepi();s.ekspor(3.4)
def toko():
    s=Situs('U_TOKO',10,341,K=2);p=lahan(s);m=s.m;X,Z=p.X,p.Z;rg=np.random.default_rng(7);p.beton(0,-3.4,11.6,6.0,0,(178,175,167),.9)
    for P in([(-10.4,6.3),(10.4,6.3)],[(-6.7,6.3),(-6.7,-7.2)],[(6.7,6.3),(6.7,-7.2)],[(-6.7,-6.9),(6.7,-6.9)]):p.aspal(P,.42,True,True,0)
    p.lap(p.tex('aerial_asphalt_01',3.2,srgb(88,88,88),kon=.8)*(.86+.28*p.n1)[...,None],ss(.05,-.05,kotak(X,Z,0,2.6,11.8,5.8,0,.2)))
    P=seg8(9.4,4.4,1.0,0,-3.6);dinding(m,P,P,.03,.72,HT,sub=1.2);dinding(m,P,P,.72,2.05,PNL,0xefece3,sub=1.4);O=pusat(P,1.015);dinding(m,O,O,2.0,2.24,CAT,0xdcd8cd,sub=0);dinding(m,pusat(P,.985)[::-1],pusat(P,.985)[::-1],2.05,2.24,CAT,0xdcd8cd,sub=0);tutup(m,O,2.05)
    for x,c in((-3.1,0x9a4438),(3.1,0x2f6f8a)):m.box(x,.95,-1.36,1.9,.78,.05,CAT,c,sub=0,g=.15)
    m.box(0,.03,-1.25,2.0,2.7,.8,GLS,0xffffff,top=CAT,tcol=0xe4e4de,sub=.9);m.box(0,.62,-.62,2.8,.08,.8,CAT,0xe9e8e4,bot=True,sub=0)
    for i in range(16):
        x=-3.7+i*.49
        for q in(-1,1):m.quad(*[((x-.22),2.10,-3.6+q*.55),((x+.22),2.10,-3.6+q*.55),((x+.22),2.52,-3.6),((x-.22),2.52,-3.6)][::1] if q>0 else [((x+.22),2.10,-3.6-.55),((x-.22),2.10,-3.6-.55),((x-.22),2.52,-3.6),((x+.22),2.52,-3.6)],GLS,0xffffff,sub=0)
    for x,z in((-3.4,-4.9),(-1.6,-5.0),(1.8,-5.0),(3.5,-4.9),(-3.6,-2.4),(3.6,-2.4)):mesin(m,x,z,1.3,.9,2.05,rg,4,False)
    badan(m,seg8(1.9,1.9,.2,2.6,-4.4),2.05,5.4,PT,yb=2.05,par=.14);mesin(m,2.6,-4.4,1.5,1.5,5.4,rg,5);garis_parkir(p,-5.0,.35,27,8,.385,.60);mobil_parkir(s,-5.0,.35,27,8,.385,.60,.70,pi/2,.80,rg)
    gudang(m,-8.3,-2.4,2.0,3.4,.8,0,0xeceeee,0x8fa7b4,.16,.06,3);gudang(m,8.3,-2.4,2.0,3.4,.8,0,0xeceeee,0xb9a98f,.16,.06,3);[s.pasang('lori',x,.1,pi/2,.8,c) for x,c in((-8.6,0x2f6ea8),(-7.9,0xe9e6de),(8.5,0xc8412f))];papan_nama(s,-2.6,8.2,0,2.6)
    s.gerak+=[dict(o='mobil',p=[[-10,.04,6.3],[10,.04,6.3]],n=7,v=.95,k=.9,c=[0xf4f2ec,0x24282d,0xb23327,0x2c5f96,0xe0a322],w=.2),dict(o='bis',p=[[-10,.04,6.3],[10,.04,6.3]],n=1,v=.7,k=.85,w=.2,c=[0x3f8f5f])];taman(s,[(x,z) for x in np.arange(-9.2,9.3,.95) for z in(5.65,6.95) if abs(abs(x)-6.7)>.8]+[(sx*6.05,z) for sx in(-1,1) for z in np.arange(-6,5.4,1.0)],rg,(.7,1.05));taman(s,[(x,z) for x in np.arange(-4.4,4.6,1.55) for z in(1.55,3.2)],rg,(.55,.75));tepi_pohon(s,60,rg,[lambda x,z:abs(z-6.3)<.9,lambda x,z:abs(z)<7.4 and abs(x)<9.6 and z<5.4,lambda x,z:abs(x+2.6)<1.7 and z>7.3])
    for x,z in((-4,1.5),(0,1.5),(4,1.5),(-4,3.3),(0,3.3),(4,3.3),(-2,-.7),(2,-.7),(-7.4,5.6),(7.4,5.6),(-7,-4),(7,-4)):s.tiang(x,z,1.1,1.,5.)
    p.tepi();s.ekspor(5.8)
def kampus():
    s=Situs('U_KANTOR',10,351,K=2);p=lahan(s);m=s.m;X,Z=p.X,p.Z;rg=np.random.default_rng(8);p.beton(0,-.6,12.6,9.6,0,(178,176,168),.8);p.aspal([(-10.4,5.9),(10.4,5.9)],.42,True,True,0);p.aspal([(0,5.9),(0,10.4)],.36,True,True,0);p.aspal([(-7.3,5.9),(-7.3,-6.8),(7.3,-6.8),(7.3,5.9)],.36,True,True,0)
    p.lap(p.tex('leafy_grass',2.0,srgb(96,116,52),kon=.9)*(.8+.4*p.n1)[...,None],ss(.05,-.05,np.hypot(X/3.0,(Z-1.0)/2.1)-1.));P=[(1.7*cos(-a)*(1+.10*sin(2*a+1)),1.0+1.05*sin(-a)*(1+.08*sin(3*a))) for a in np.arange(34)/34*2*pi];kolam(m,P,.04,0x4a8a84)
    for x,z,w,d,h,l,c in((-3.9,-3.2,2.6,2.4,6.2,KG,0xffffff),(0,-4.0,2.6,2.0,8.4,HJ,0xffffff),(3.9,-3.2,2.6,2.4,5.0,PT,0xffffff),(-4.6,1.0,2.0,3.0,2.9,BA,0xffffff),(4.6,1.0,2.0,3.0,2.9,PL,0xf4ecdc)):
        b=seg8(w+.7,d+.7,.2,x,z);kaki(m,b,.62,HT,ledge=.08);P=seg8(w,d,.25 if h>4 else 0,x,z);badan(m,P,.72,h,l,c,yb=.72,par=.18);mesin(m,x,z,w*.8,d*.8,h,rg,6);(sirip(m,P,.72,h+.1,.55,.045,.02,0xd4dadb) if l in(KG,HJ) else None)
    for a,b in(((-2.5,1.5,-3.4),(-1.4,1.5,-3.8)),((1.4,1.5,-3.8),(2.5,1.5,-3.4))):m.beam(a,b,.34,.30,GLS,0xffffff,sub=0) if False else m.box((a[0]+b[0])/2,1.35,(a[2]+b[2])/2,1.3,.34,.40,GLS,0xffffff,top=CAT,tcol=0xd9dcdc,bot=True,sub=0)
    garis_parkir(p,-6.2,3.4,6,3,.38,.60);mobil_parkir(s,-6.2,3.4,6,3,.38,.60,.8,pi/2,.8,rg);garis_parkir(p,4.3,3.4,6,3,.38,.60);mobil_parkir(s,4.3,3.4,6,3,.38,.60,.8,pi/2,.8,rg);papan_nama(s,-2.4,7.9,0,2.6);taman(s,[(rg.uniform(-2.7,2.7),1+rg.choice([-1,1])*rg.uniform(1.25,1.9)) for _ in range(26)],rg,(.6,1.1),(0,2,3,5));taman(s,[(x,z) for x in np.arange(-9.2,9.3,.95) for z in(5.2,6.6) if abs(x)>.9 and abs(abs(x)-7.3)>.8],rg,(.7,1.05));tepi_pohon(s,70,rg,[lambda x,z:abs(z-5.9)<.9,lambda x,z:abs(x)<.8 and z>5,lambda x,z:kotak(np.float64(x),np.float64(z),0,-.5,15.6,13.4)<.2,lambda x,z:abs(x+2.4)<1.7 and z>7])
    s.gerak+=[dict(o='mobil',p=[[-10,.04,5.9],[10,.04,5.9]],n=6,v=.95,k=.9,c=[0xf4f2ec,0x24282d,0xb23327,0x2c5f96],w=.2)]
    for x,z in((-2.6,2.6),(2.6,2.6),(-2,-1.5),(2,-1.5),(-6,4.9),(6,4.9),(0,3.4),(-6.6,-3),(6.6,-3),(-3.6,-5.6),(3.6,-5.6)):s.tiang(x,z,1.0,.9,4.8)
    p.tepi();s.ekspor(8.9)
def berkas():
    s=Situs('U_BERKAS',10,361,K=2);p=lahan(s,(168,146,112));m=s.m;X,Z=p.X,p.Z;rg=np.random.default_rng(9);p.lap(p.tex('dirt',2.6,srgb(176,150,114),kon=.8)*(.84+.3*p.n1)[...,None],ss(1.02,.86,np.hypot(X/7.2,(Z+.4)/5.4)+(p.n2-.5)*.25)*.9);p.jalantanah([(0,10.4),(.4,6),(-1.2,3.2),(-3.6,2.2)],.46,(180,154,118));p.jalantanah([(.2,5.2),(3.4,3.4),(4.6,1.4)],.36,(180,154,118))
    def tenda(x,z,w,d,h,ry,c):
        m.push(x,0,z,ry);b=.42*h
        for q in(-1,1):A=[(q*w/2,b,d/2),(q*w/2,b,-d/2),(0,h,-d/2),(0,h,d/2)];m.quad(*(A if q>0 else [A[1],A[0],A[3],A[2]]),PLS,c,sub=0);B=[(q*w/2,0,d/2),(q*w/2,0,-d/2),(q*w/2,b,-d/2),(q*w/2,b,d/2)];m.quad(*(B if q>0 else [B[1],B[0],B[3],B[2]]),PLS,c,sub=0)
        for q in(-1,1):A=[(-w/2,0,q*d/2),(w/2,0,q*d/2),(w/2,b,q*d/2),(-w/2,b,q*d/2)];m.quad(*(A if q>0 else [A[1],A[0],A[3],A[2]]),PLS,c,sub=0);t=((-w/2,b,q*d/2),(w/2,b,q*d/2),(0,h,q*d/2));m.tri(*(t if q>0 else (t[1],t[0],t[2])),PLS,c)
        m.box(0,.0,d/2+.006,w*.30,b*.95,.01,PLS,0x4a4438,sub=0);[m.rod((q*w/2,b,e*d/2),(q*(w/2+.35),0,e*(d/2+.12)),.006,GAL,0xd9d6cc,3) for q in(-1,1) for e in(-1,1)];m.pop()
    for i,(x,z,w,d,h,r,c) in enumerate(((-3.4,-1.6,1.5,2.4,.95,.2,0xe9e2cf),(-1.2,-2.4,1.5,2.4,.95,.05,0xe4dcc6),(1.2,-2.4,1.5,2.4,.95,-.05,0xe9e2cf),(3.4,-1.6,1.5,2.4,.95,-.2,0xdfe3dc),(-5.0,1.0,1.1,1.5,.75,.9,0xc9b98f),(5.2,.6,1.1,1.5,.75,-.9,0x9fae8f))):tenda(x,z,w,d,h,r,c)
    for i,c in enumerate((0xe9ebe6,0x2f6ea8,0xe9ebe6)):s.pasang('kont40',-3.0+i*1.25,2.0,0,1.05,c)
    heli(m,4.3,3.6,-.10,.95);m.lattice(0,0,.3,.22,.10,4.2,10,.014,CAT,None,(0xc8412f,0xf4f2ec,0xc8412f,0xf4f2ec,0xc8412f));m.cyl(0,4.2,.3,.012,.006,.8,5,GAL,0xe2e5e6,nv=1);suar(m,0,5.0,.3)
    for i in range(16):m.box(-1.9+(i%6)*.30+rg.uniform(-.03,.03),(i//6)*.0,-.35+(i//6)*.30,.24,rg.uniform(.16,.30),.22,KYU,0xc9a46a,sub=0)
    s.pasang('trukt',-4.6,2.9,2.6,.62,0xe0a322);s.pasang('mobil',2.0,2.3,.3,.95,0xf4f2ec);s.pasang('mobil',2.6,1.6,.3,.95,0x4a5c4e);papan_nama(s,-2.6,6.2,.05,2.4);tepi_pohon(s,150,rg,[lambda x,z:abs(x)<1.0 and z>0,lambda x,z:abs(x+2.6)<1.7 and 5.2<z<7.4],.74)
    for x,z in((-2.3,-.7),(2.3,-.7),(0,1.6),(4.4,2.2),(-4.4,.0),(-2.6,7.0)):s.tiang(x,z,.9,.9,4.6)
    p.tepi();s.ekspor(5.4)
# ---------- kota ----------
def dasar_kota(kode,sd):
    s=Situs(kode,3.6,sd,N=64,K=2);s.m.box(0,0,0,6.6,.08,5.8,BTN,0xcfcabd,sub=1.2);return s,s.m
def lampu_kota(s):s.lampu+=[[-2.4,.9,2.6,.7,2.6],[2.4,.9,2.6,.7,2.6],[0,1.0,2.7,.9,3.],[-3,1,-.6,.5,2.4],[3,1,-.6,.5,2.4]]
def pohon_kota(s,L,rg):[s.pohon.append([x,.06,z,rg.uniform(.6,.85),int(rg.choice([0,1,3])),rg.uniform(-.5,.5)]) for x,z in L]
def bank1():
    s,m=dasar_kota('U_BANK',401);rg=np.random.default_rng(21);B=seg8(5.4,4.3,.45,0,-.15);kaki(m,B,1.35,BP);[m.cyl(x,.08,2.32,.09,.08,1.25,14,PLS,0xefeade,False,nv=2) for x in np.linspace(-2.1,2.1,8)];m.box(0,1.33,2.22,4.7,.16,.62,PLS,0xefeade,bot=True,sub=0);P=seg8(3.3,3.1,.55,0,-.25);Q=seg8(2.9,2.7,.48,0,-.25);y0,h=1.45,16.4
    L=lambda f:[(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f) for a,b in zip(P,Q)]
    for k in range(6):dinding(m,L(k/6),L((k+1)/6),y0+(h-y0)*k/6,y0+(h-y0)*(k+1)/6,KG,0xffffff,y0,sub=0)
    for f in(.34,.68):jidar(m,L(f),y0+(h-y0)*f-.12,.26,k=1.012)
    dinding(m,Q,Q,h,h+.95,KG,0xe8f0f2,y0,sub=0);dinding(m,pusat(Q,.985)[::-1],pusat(Q,.985)[::-1],h,h+.95,CAT,0x9ea6aa,sub=0);tutup(m,Q,h);mesin(m,0,-.25,2.2,2.0,h,rg,6);sirip(m,P,y0,h+.95,.60,.05,.022,0xd9dcdc,Q=Q);m.box(0,h+.12,1.16,2.3,.62,.05,CAT,0x12375c,sub=0);s.papan+=[[0,h+.14,1.20,0,1.75],[0,1.62,2.56,0,1.7]];suar(m,1.0,h+1.0,.6);pohon_kota(s,[(-2.9,2.45),(2.9,2.45),(-3.0,.4),(3.0,.4),(-3.0,-1.6),(3.0,-1.6),(-1.4,-2.7),(1.4,-2.7)],rg);[s.pasang('mobil',x,2.72,0,.9,c,.08) for x,c in((-1.6,0x24282d),(1.5,0xf4f2ec))];lampu_kota(s);s.ekspor(h+1.6,kota=True)
def bank2():
    s,m=dasar_kota('U_BANK2',402);rg=np.random.default_rng(22);kaki(m,seg8(5.4,4.4,.2,0,-.1),1.2,HT);y0=1.3;P=seg8(2.3,3.1,0,-.75,-.3);badan(m,P,y0,14.6,SR,yb=y0,par=.2,pc=0xd6ccb4);R=seg8(1.9,2.5,.25,1.05,-.15);dinding(m,R,R,y0,17.4,HJ,0xffffff,y0);dinding(m,pusat(R,.985)[::-1],pusat(R,.985)[::-1],16.9,17.4,CAT,0x9ea6aa,sub=0);tutup(m,R,16.9);sirip(m,R,y0,17.4,.5,.045,.02,0xe4e6e4);mesin(m,-.75,-.3,1.7,2.4,14.6,rg,6);mesin(m,1.05,-.15,1.4,1.9,16.9,rg,3,False);m.cyl(1.05,16.9,-.15,.035,.012,2.4,6,GAL,0xe2e5e6,nv=1);suar(m,1.05,19.3,-.15);m.box(-.75,13.6,1.27,1.9,.6,.05,CAT,0x12375c,sub=0);s.papan+=[[-.75,13.62,1.31,0,1.5],[0,.55,2.20,0,1.7]];m.box(0,1.0,2.35,2.6,.07,.7,CAT,0xe9e8e4,bot=True,sub=0);pohon_kota(s,[(-2.9,2.5),(2.9,2.5),(-3.0,0),(3.0,0),(-3.0,-2),(3.0,-2),(0,-2.7)],rg);[s.pasang('mobil',x,2.72,0,.9,c,.08) for x,c in((-1.9,0xb9bfc4),(1.8,0xb23327))];lampu_kota(s);s.ekspor(18.4,kota=True)
def tempel(m,f,x,y,z,ry=0,k=1.):
    """salin model gedung ke dalam situs"""
    a=f()[0].done();c,q=cos(ry),sin(ry);R=np.array([[c,0,q],[0,1,0],[-q,0,c]])*k;n=len(a['P']);m.P.append(a['P']@R.T+np.array([x,y,z]));m.N.append(a['N']@(R/k).T);m.U.append(a['U']);m.L.append(a['L']);m.C.append(a['C']);m.G.append(a['G']);m.F.append(a['F']+m.n);m.n+=n
def prop1():
    s,m=dasar_kota('U_PROP',403);rg=np.random.default_rng(23);tempel(m,lambda:apart(2.3,2.3,13.4,31,0xeae4d8,0xf6f3ec,0xffffff,True),-1.65,0,-.9);tempel(m,lambda:apart(2.3,2.3,11.2,32,0xeae4d8,0xf6f3ec,0xffffff,True),1.65,0,-.9,pi);P=seg8(6.0,2.0,.4,0,1.45);kaki(m,P,.62,HT,ledge=.08,lc=0xefe9dc);kolam(m,[(1.7*cos(a)*(1+.1*sin(2*a)),1.42+.42*sin(a)) for a in np.arange(26)/26*2*pi][::-1],.74,0x2fa3b8);[m.box(-1.6+i*.42,.72,2.1,.12,.05,.26,PLS,0xf4f4f0,sub=0) for i in range(8)]
    for x,z in((-2.5,1.2),(-2.5,1.8),(2.5,1.2),(2.5,1.8),(-1.2,.75),(1.2,.75)):s.pohon.append([x,.70,z,.62,6 if abs(x)>2 else 3,.2])
    pohon_kota(s,[(-3.0,2.6),(-1.8,2.7),(1.8,2.7),(3.0,2.6),(-3.05,-2.4),(3.05,-2.4),(0,-2.5)],rg);s.papan+=[[0,.24,2.52,0,1.6]];lampu_kota(s);s.ekspor(14.8,kota=True)
def prop2():
    s,m=dasar_kota('U_PROP2',404);rg=np.random.default_rng(24);tempel(m,mal,0,.02,.35,0,.98);tempel(m,lambda:apart(2.0,1.9,12.2,33,0xe4ddd0,0xf4f1ea,0xe4ddd0,False),-1.5,1.0,-1.25);tempel(m,hotel,1.35,1.2,-1.0,0,.50);s.papan+=[[0,2.05,2.98,0,1.7]];m.box(0,2.0,2.94,1.9,.62,.05,CAT,0xe4e5e2,sub=0);pohon_kota(s,[(-3.0,2.6),(3.0,2.6),(-3.1,.2),(3.1,.2),(-3.05,-2.4),(3.05,-2.4)],rg);lampu_kota(s);s.ekspor(14.2,kota=True)
def baling():
    m=Mesh();m.sub=0;m.dome(0,0,0,.17,.17,14,4,CAT,0xf2f3f1,True)
    for b in range(3):
        m.push(0,0,0,0,1,0,b*2*pi/3);S=[(.12,.10,.05,.9),(.45,.20,.06,.62),(.9,.25,.05,.38),(1.8,.18,.035,.20),(2.8,.11,.022,.08),(3.3,.03,.010,.0)]
        for (y0,w0,t0,a0),(y1,w1,t1,a1) in zip(S[:-1],S[1:]):
            q=lambda w,t,a,y:[(x*cos(a)-z*sin(a),y,x*sin(a)+z*cos(a)) for x,z in((-w*.3,0),(0,t),(w*.7,0),(0,-t))];A,B=q(w0,t0,a0,y0),q(w1,t1,a1,y1)
            for i in range(4):j=(i+1)%4;m.quad(A[i],A[j],B[j],B[i],CAT,0xf4f5f3,sub=0);m.quad(A[j],A[i],B[i],B[j],CAT,0xf4f5f3,sub=0)
        m.pop()
    return m,(6.6,6.6,.3)
D0=dict(sawit=sawit,kincir=kincir,sehat=sehat,mobil=pabrik_mobil,toko=toko,umum=kampus,berkas=berkas,bank1=bank1,bank2=bank2,prop1=prop1,prop2=prop2)
if __name__=='__main__':
    for k in sys.argv[1:] or D0:D0[k]()
