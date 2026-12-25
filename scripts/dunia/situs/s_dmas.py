# DMAS: Kota Deltamas / GIIC. Kawasan industri terencana: pusat data berpendingin, gardu induk, pabrik otomotif, gudang, danau, bundaran.
from situs import *
s=Situs('DMAS',16,151,N=1536,K=2);p=s.p;m=s.m;X,Z=p.X,p.Z
p.dasar(p.tex('leafy_grass',2.4,srgb(108,118,62),kon=.9)*(.74+.5*p.n1)[...,None]);p.lap(p.tex('dirt_aerial_03',5.,srgb(166,148,118),kon=.8)*(.82+.36*p.n1)[...,None],ss(.60,.70,p.n1*.6+p.n2*.4)*.5)
# jaringan jalan boulevard
for P,w in(([(-16.5,4.6),(16.5,4.6)],.42),([(0,-16),(0,16.5)],.42),([(-15.5,-3.6),(15.5,-3.6)],.30),([(-8.4,-13.5),(-8.4,13.5)],.28),([(8.4,-13.5),(8.4,13.5)],.28),([(-13,-9.8),(13,-9.8)],.26),([(-12.6,10.6),(12.6,10.6)],.26)):p.aspal(P,w,True,True,0)
r=np.hypot(X,Z-4.6);asp=p.tex('aerial_asphalt_01',3.2,srgb(82,82,83),kon=.8)*(.86+.28*p.n1)[...,None];p.lap(asp,ss(1.92,1.88,r));p.lap(p.tex('leafy_grass',2.0,srgb(92,112,50),kon=.9)*(.8+.4*p.n1)[...,None],ss(1.17,1.13,r));p.lap(srgb(206,202,190)*np.ones(3),ss(.05,.03,np.abs(r-1.18)))
K=dict(dc1=(-4.2,.5,7.0,7.0),dc2=(4.2,.5,7.0,7.0),dc3=(-4.2,-6.7,7.0,5.2),pab=(4.2,-6.7,7.0,5.2),gd1=(-11.6,.4,5.2,6.8),gd2=(11.6,.4,5.2,6.8),gd3=(-11.0,-6.7,4.2,5.0),gi=(11.0,-6.7,4.2,5.0),kt=(-4.2,7.6,7.0,5.0),dn=(4.2,7.6,7.0,5.0),lot=(-10.9,7.6,4.2,4.8),ru=(10.9,7.6,4.2,4.8),bl=(-4.2,-12.0,7.0,3.4),bl2=(4.2,-12.0,7.0,3.4))
for k,(x,z,w,d) in K.items():
    if k in('dn','lot'):continue
    p.beton(x,z,w-.5,d-.5,0,(172,170,163) if k[0]!='g' else (162,160,154),1.2,.92);q=kotak(X,Z,x,z,w-.1,d-.1,0,.3);p.lap(p.tex('leafy_grass',2.0,srgb(96,116,52),kon=.9)*(.8+.4*p.n1)[...,None],ss(.03,-.03,np.abs(q+.16)-.12))
p.lap(p.tex('dirt_aerial_02',4.,srgb(182,152,110),kon=.9)*(.8+.4*p.n2)[...,None],ss(.2,-.2,kotak(X,Z,-10.9,7.6,4.0,4.6,0,.4)));p.lap(srgb(150,140,110)*np.ones(3),ss(.16,.02,np.hypot((X-4.3)/2.5,(Z-7.7)/1.6)-1.02)*.8);p.tepi((112,116,62))
rg=np.random.default_rng(7)
def pendingin(x,z,w,d,y,nx,nz):  # deretan chiller atap
    for i in range(nx):
        for j in range(nz):
            a=x-w/2+(i+.5)*w/nx;b=z-d/2+(j+.5)*d/nz;m.box(a,y+.06,b,w/nx*.80,.17,d/nz*.70,LVR,0xd4d8da,top=CAT,tcol=0xc6cbce,sub=0)
            for k in(-.25,.25):m.cyl(a+k*w/nx*.80,y+.23,b,min(w/nx*.17,d/nz*.27),min(w/nx*.17,d/nz*.27),.025,10,GRT,0x2b2f32,nv=1)
    for f in(-1,1):m.pipe([(x-w/2,y+.10,z+f*d*.5),(x+w/2,y+.10,z+f*d*.5)],.035,6,CAT,0xc9ced1)
def dc(x,z,w,d,h,c,ak,tx=1):
    """pusat data: kotak panel besar, aksen vertikal, chiller atap, deret genset, tangki, gardu"""
    m.box(x,0,z-.35,w,h,d,PNL,c,top=BTN,tcol=0xb9bcbd);m.box(x,h,z-.35,w+.04,.22,d+.04,PNL,c,top=False);m.box(x,0,z-.35,w+.03,.22,d+.03,BTN,0x8c9093,top=False)
    for i in range(int(w/.9)):xx=x-w/2+.55+i*.9;m.box(xx,.35,z-.35+d/2+.012,.14,h*.72,.02,GLS,sub=0);m.box(xx,.35,z-.35-d/2-.012,.14,h*.72,.02,GLS,sub=0)
    m.box(x-w/2+.62,0,z-.35+d/2+.16,1.2,h*.96,.34,GLS,0xffffff,top=CAT,tcol=0xd9dcdd);m.box(x+w*.12,h*.72,z-.35+d/2+.02,w*.55,.16,.03,CAT,ak,sub=0,g=.25);pendingin(x+.15,z-.35,w-1.1,d-.8,h,int((w-1)/.62),int((d-.6)/.55))
    for i in range(int(w/.62)):m.box(x-w/2+.35+i*.62,0,z-.35-d/2-.55,.50,.34,.26,CAT,0xdadcda,sub=0);m.cyl(x-w/2+.20+i*.62,.34,z-.35-d/2-.55,.025,.025,.22,6,GAL,0x777d82,nv=1)
dc(-4.2,.7,5.4,4.6,1.55,0xeef0f1,0x2f8fd0);dc(4.2,.7,5.4,4.6,1.55,0xdfe3e6,0x3fae7f);dc(-4.2,-6.5,5.6,3.2,1.35,0xe9ecee,0xd9702a)
for x,z in((-6.9,2.9),(6.9,2.9)):[tangkim(m,x+.0,z-i*.62,.24,.42) for i in range(3)]
# pabrik otomotif bersurya + lahan mobil baru
gudang(m,4.2,-7.0,3.2,6.2,1.05,pi/2,0xeff1f0,0xd5dadd,.10,.0,4);[m.box(4.2-2.6+i*.86,1.42-.0,-7.75,.70,.03,1.05,PV,0xffffff,sub=0) for i in range(7)]
for i in range(16):
    for j in range(3):
        if rg.random()<.08:continue
        s.pasang('mobil',1.35+i*.37,-4.95+j*.36-.12,pi/2,.80,int(rg.choice([0xf4f2ec,0xf4f2ec,0xb9bfc4,0x24282d,0xb23327,0x2c5f96])))
# gudang logistik
for x,z,w,d,at in((-12.0,-1.0,2.3,2.4,0x5f8fb8),(-12.0,1.9,2.3,2.2,0xd8d4c6),(12.0,-1.0,2.3,2.4,0x6fae9c),(12.0,1.9,2.3,2.2,0xc9ced1),(-11.2,-6.9,2.6,3.0,0xd5dadd)):gudang(m,x,z,d,w+1.4,.80,pi/2,0xeceeee,at,.14,.08,3)
for x,z,ry,c in((-9.6,-1.6,0,0x2f6ea8),(-9.6,-.9,0,0xc8412f),(-9.6,1.4,0,0xe9e6de),(9.6,-1.4,pi,0x3f8f5f),(9.6,-.6,pi,0xe0a322),(9.6,1.8,pi,0x2f6ea8),(9.6,2.4,pi,0xe9e6de)):s.pasang('lori',x,z,ry,.82,c)
# gardu induk dan transmisi
gardu(m,10.9,-6.4,pi/2,4);kantor(m,10.2,-8.4,1.2,.5,1,0,0xe9e6de);[sutet(m,x,z,3.3,.25) for x,z in((12.6,-8.7),(9.4,-12.4),(14.2,-3.0))];[kabel(m,(12.6+a*cos(.25),3.3*f-.1,-8.7-a*sin(.25)),(q[0]+a*cos(.25),3.3*f-.1,q[1]-a*sin(.25)),.3) for q in((9.4,-12.4),(14.2,-3.0)) for a,f in((.62,.64),(-.62,.64),(.5,.8),(-.5,.8))]
# kawasan niaga, danau, gerbang
for x,z,w,d,n,c in((-6.2,6.6,1.5,1.2,6,0xf0eee6),(-3.9,6.6,1.6,1.2,8,0xe6e0d2),(-1.9,6.9,1.2,1.5,5,0xf0eee6),(-6.2,8.9,1.8,.9,3,0xe9e6de),(-3.4,9.0,2.4,.8,2,0xf0eee6)):kantor(m,x,z,w,d,n,0,c)
kolam(m,[(4.3+2.45*cos(-a)*(1+.10*sin(2*a+1)+.06*sin(3*a)),7.7+1.55*sin(-a)*(1+.10*sin(2*a+1))) for a in np.arange(40)/40*2*pi],.04,0x3f7f78);m.cyl(4.3,.03,7.7,.05,.03,.5,6,AIR,0xdfeef0)
m.cyl(0,0,4.6,.62,.66,.16,30,BTN,0xd8d4c8);[m.push(0,.16,4.6,a).sweep([(.36,0,0),(.24,1.1,0),(0,1.9,0)],[(-.05,.11),(.05,.11),(.05,-.11),(-.05,-.11)],CAT,0xe9ecee).pop() for a in(0,2*pi/3,4*pi/3)];m.dome(0,2.0,4.6,.17,.17,14,5,CAT,0xe0b040,True)
# kavling dimatangkan: alat berat
for x,z,r,o in((-10.2,7.0,.6,'exca'),(-11.6,8.6,2.2,'dozer'),(-10.0,8.9,1.0,'dozer'),(-9.6,7.6,.3,'trukt')):s.pasang(o,x,z,r,.66 if o=='exca' else .8,0xf0b41c)
# rumah klaster dan ruko
i=0
for a in range(5):
    for b in range(5):
        if (a==2):continue
        s.pasang(['rumah2','rumah3','rumah1'][i%3],9.25+a*.86,5.75+b*.92,0 if b%2 else pi,.62,int(rg.choice([0xf4efe2,0xe9dcc0,0xe6ebe8,0xf3dfc4])));i+=1
gudang(m,-4.2,-12.1,2.2,5.4,.85,pi/2,0xeceeee,0x7fa9c4,.14,.08,4);gudang(m,4.2,-12.1,2.2,5.4,.85,pi/2,0xeceeee,0xb9c2c8,.14,.08,4)
papan_nama(s,-2.4,13.0,0,3.2,.34)
s.gerak+=[dict(o='mobil',p=[[-16,.05,4.6],[-1.9,.05,4.6],[-1.45,.05,5.6],[0,.05,6.15],[1.45,.05,5.6],[1.9,.05,4.6],[16,.05,4.6]],n=9,v=.95,k=.9,c=[0xf4f2ec,0x9aa1a7,0x24282d,0xb23327,0x2c5f96,0xf4f2ec,0xe0a322],w=.20),dict(o='lori',p=[[-15,.05,-3.6],[15,.05,-3.6]],n=5,v=.65,k=.82,c=[0x2f6ea8,0xe9e6de,0xc8412f,0x3f8f5f],w=.14),dict(o='mobil',p=[[-8.4,.05,-13],[-8.4,.05,13]],n=5,v=.85,k=.9,c=[0xf4f2ec,0x9aa1a7,0xc8412f],w=.13),dict(o='mobil',p=[[8.4,.05,-13],[8.4,.05,13]],n=5,v=.85,k=.9,c=[0xf4f2ec,0x24282d,0xe0a322],w=.13),dict(o='bis',p=[[0,.05,-15],[0,.05,2.8]],n=2,v=.7,k=.8,c=[0xe9e6de,0x3f8f5f],w=.18)]
for x in(-14,-11,-6,-3,3,6,11,14):s.tiang(x,5.2,1.0,.7,4.6)
for z in(-13,-7,-1,1.6,8,11):s.tiang(.56,z,1.0,.7,4.6,None,0)
for x,z in((-4.2,3.6),(4.2,3.6),(-6.6,-4.4),(6.8,-4.2),(-10,-3.2),(10,-3.2),(-10.4,3.4),(10.4,3.4),(-5,-9.3),(5,-9.3),(10.9,-4.8),(-2,8.0),(-5.2,8.0)):s.tiang(x,z,.9,.8,4.4)
# pohon jalan teratur
jl=[]
for x in np.arange(-15,15.1,.95):
    if abs(x)>2.3:jl+=[(x,3.92),(x,5.28)]
for z in np.arange(-13.5,14.1,.95):
    if abs(z-4.6)>2.3:jl+=[(-.68,z),(.68,z)]
    jl+=[(-7.86,z),(7.86,z)] if abs(z-4.6)>.9 and abs(z+3.6)>.8 and abs(z+9.8)>.8 else []
for x,z in jl:
    if np.hypot(x,z)<15.2 and rg.random()<.86:s.pohon.append([x+rg.uniform(-.06,.06),-.03,z+rg.uniform(-.06,.06),rg.uniform(.62,.92),int(rg.choice([0,1,3])),rg.uniform(-.8,.8)])
for i in range(26):a=rg.uniform(0,2*pi);s.pohon.append([4.3+2.75*cos(a),-.03,7.7+1.85*sin(a),rg.uniform(.6,1.0),int(rg.choice([0,2,3,6])),rg.uniform(-1,1)])
def luar(n):
    t=0;k=0
    while k<n and t<4000:
        t+=1;a=rg.uniform(0,2*pi);r=16*np.sqrt(rg.uniform(.60,1.));x,z=r*cos(a),r*sin(a)
        if any(kotak(np.float64(x),np.float64(z),*q)<.35 for q in K.values()) or min(abs(z-4.6),abs(x))<.9 or abs(z+3.6)<.7 or abs(abs(x)-8.4)<.6 or abs(z+9.8)<.6 or abs(z-10.6)<.6 or any(np.hypot(q[0]-x,q[2]-z)<.7 for q in s.pohon):continue
        s.pohon.append([x,-.05,z,rg.uniform(.8,1.5),int(rg.choice([0,1,2,3,5])),rg.uniform(-1,1)]);k+=1
luar(120);s.ekspor(4.4)
