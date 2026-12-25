# RATU: hulu migas Cepu (Banyu Urip) dan Jabung. Fasilitas pemrosesan pusat, kepala sumur, tangki mentah, suar, helipad.
from situs import *
s=Situs('RATU',10,131);X,Z=s.gx,s.gz;p=s.p;m=s.m
p.dasar(p.tex('dirt_aerial_03',5.,srgb(162,142,112),kon=.8)*(.82+.36*p.n1)[...,None]);p.rumput(ss(.46,.60,p.n1*.6+p.n2*.4)*.95,(108,114,60))
kr=p.tex('gravel_floor_02',1.8,srgb(168,160,146),kon=1.)*(.82+.32*p.n1)[...,None]
for a in((.2,-3.4,16.8,7.6,.5),(-4.6,5.2,7.6,3.4,.4)):p.lap(kr,ss(.12,-.12,kotak(p.X,p.Z,*a[:4],0,a[4])+(p.n3-.5)*.12))
for a in((-5.6,-4.4,4.2,4.0),(1.0,-4.4,6.4,3.6),(-4.0,-1.4,6.0,1.7)):p.beton(*a,0,(170,166,158),1.,.95)
p.aspal([(-9.8,2.2),(9.8,2.2)],.28,True,True,0);p.aspal([(-1.9,2.2),(-1.9,-7)],.20,False,True,0);p.aspal([(1.6,2.2),(1.6,9.7)],.22,False,True,0)
# tanggul tangki
for x in(5.3,8.0):p.lap(p.tex('dirt_aerial_03',3.,srgb(146,134,112),kon=.8),ss(.05,-.05,kotak(p.X,p.Z,x-.0,-1.55 if x<6 else -1.7,0,0)))
p.tepi()
# unit proses: kolom, pemisah, penukar panas, rak pipa
for x,z,r,hh,c in((-6.9,-5.2,.24,3.3,0xe6e9ea),(-6.1,-5.2,.20,2.7,0xe6e9ea),(-5.2,-5.3,.30,2.2,0xe6e9ea),(-4.3,-5.2,.17,2.9,0xd6dadb)):
    m.cyl(x,.10,z,r,r,hh,18,CAT,c,False);m.dome(x,hh+.10,z,r,r*.5,18,4,CAT,c);m.cyl(x,0,z,r+.07,r+.04,.10,18,BTN,0xb3b0a8,False,nv=1)
    for f in(.35,.62,.90):m.cyl(x,hh*f,z,r+.11,r+.11,.025,18,GRT,0x8d959b,nv=1);m.cyl(x,hh*f+.10,z,r+.11,r+.11,.012,18,CAT,0xe0b020,False,nv=1)
    m.rod((x+r+.05,.1,z),(x+r+.05,hh*.92,z),.010,CAT,0xe0b020,3);m.pipe([(x,hh+.2,z),(x,hh+.42,z),(x-r-.16,hh+.42,z),(x-r-.16,.6,z)],.045,8,CAT,0xc9ced1,.1)
for i in range(4):bejana(m,(-6.9,.50,-3.75+i*.52),(-4.6,.50,-3.75+i*.52),.19,CAT,0xe9ebea,3)
for i in range(3):bejana(m,(-6.4+i*1.9,.42,-1.5),(-5.2+i*1.9,.42,-1.5),.20,CAT,0xe9ebea,2);m.pipe([(-5.8+i*1.9,.62,-1.5),(-5.8+i*1.9,.86,-1.5),(-5.8+i*1.9,.86,-.95)],.05,8,CAT,0xc9ced1,.08)
rakpipa(m,[(-8.0,-2.55),(3.9,-2.55)],.52,.78,7,.036);rakpipa(m,[(-.6,-6.6),(-.6,-2.55)],.44,.62,6,.034)
gudang(m,.8,-5.5,1.3,2.6,.80,pi/2,0xe6e9ea,0x3f6f9f,.24,.12,2);gudang(m,3.0,-4.3,1.3,1.8,.9,0,0xe6e9ea,0x3f6f9f,.24,.12,1)
for i in range(2):  # turbin gas pembangkit
    x=-.0+i*1.25;z=-3.75;m.box(x,0,z,.95,.42,.36,DIN,0xe6e9ea,top=ATP,tcol=0xb9c2c8);cerbong2(m,x+.40,z,1.35,.10);s.asap.append([x+.4,1.5,z,.22,2])
# tangki minyak mentah di dalam tanggul
for x,z in((6.0,-5.0),(6.0,-1.9)):
    tangkim(m,x,z,1.18,1.0,0xf0f0ea,pita=0x3f6f9f)
    for a,b,w,d in((x,z+1.52,3.05,.10),(x,z-1.52,3.05,.10),(x-1.52,z,.10,3.05),(x+1.52,z,.10,3.05)):m.box(a,0,b,w,.20,d,BTN,0xb0aca2,sub=0)
tangkim(m,8.3,-4.4,.50,.70,0xf0f0ea);tangkim(m,8.3,-2.9,.50,.70,0xf0f0ea)
# bantalan sumur: deret kepala sumur (pohon natal) dan manifold
for i in range(9):
    x=-7.8+i*.78;z=5.0;m.box(x,0,z,.34,.05,.34,BTN,0xb3b0a8,sub=0);m.cyl(x,.05,z,.075,.075,.14,10,CAT,0xc8412f,nv=1);m.box(x,.19,z,.12,.10,.12,CAT,0xc8412f,sub=0);m.cyl(x,.29,z,.05,.05,.12,8,CAT,0xc8412f,nv=1);m.box(x,.41,z,.10,.07,.10,CAT,0xc8412f,sub=0);m.cyl(x,.48,z,.035,.02,.10,8,CAT,0xf0c030,nv=1)
    for k in(-1,1):m.rod((x-.02,.24,z),(x+k*.15,.24,z),.022,CAT,0xc8412f,6)
    m.pipe([(x,.24,z+.10),(x,.24,z+.42),(x,.12,z+.42),(x,.12,z+.85)],.032,8,CAT,0xe9e9e2,.07)
m.pipe([(-8.0,.14,5.88),(-1.0,.14,5.88)],.085,12,CAT,0xe9e9e2);m.pipe([(-8.0,.14,6.18),(-1.0,.14,6.18)],.075,12,CAT,0xf0c030);m.pipe([(-1.0,.14,5.88),(-.4,.14,5.88),(-.4,.14,2.9),(-.4,.62,2.7),(-.4,.62,-2.4)],.085,10,CAT,0xe9e9e2,.2)
# menara kerja ulang sumur
m.lattice(-2.6,.18,4.9,.30,.09,3.1,9,.013,CAT,0xe07b2c);m.box(-2.6,.02,4.9,.95,.16,.95,CAT,0x55585c);m.box(-2.6,3.25,4.9,.24,.10,.24,CAT,0xe07b2c);m.rod((-2.6,3.2,4.9),(-2.6,.9,4.9),.012,GAL,0x3a3d41,4);[s.pasang('kontainer',-3.6,4.4+i*.30,0,.7,[0x2f6ea8,0xe07b2c][i]) for i in range(2)]
# suar tinggi
m.lattice(8.6,0,.6,.24,.10,5.0,11,.012,CAT,None,(0xc8412f,0xf0efe9,0xc8412f,0xf0efe9,0xc8412f));m.pipe([(8.6,0,.6),(8.6,5.3,.6)],.055,8,GAL,0x9aa1a5);s.api.append([8.6,5.28,.6,1.35]);s.lampu.append([8.6,5.8,.6,3.0,10]);m.pipe([(8.6,.12,.6),(8.6,.12,-.6),(4.2,.12,-.6),(4.2,.60,-2.4)],.06,8,CAT,0xc9ced1,.15)
# kantor, helipad, akomodasi
kantor(m,4.4,6.0,2.0,.8,2,0,0xf0eee6);kantor(m,4.4,4.6,2.0,.7,1,0,0xf0eee6);[s.pasang('mobil',3.6+i*.33,7.2,pi/2,.9,[0xffffff,0xffffff,0xc8412f,0x9aa1a7,0xffffff][i]) for i in range(5)]
p.lap(srgb(74,84,82)*np.ones(3),ss(1.02,.98,np.hypot(p.X-7.6,p.Z-5.6)));p.lap(srgb(232,230,220)*np.ones(3),ss(.05,.03,np.abs(np.hypot(p.X-7.6,p.Z-5.6)-.86)));hh=np.minimum(np.minimum(kotak(p.X,p.Z,7.3,5.6,.12,.75),kotak(p.X,p.Z,7.9,5.6,.12,.75)),kotak(p.X,p.Z,7.6,5.6,.6,.12));p.lap(srgb(232,230,220)*np.ones(3),ss(.01,-.01,hh))
s.gerak+=[dict(o='tangki',p=[[-9.6,.05,2.2],[9.6,.05,2.2]],n=4,v=.55,k=.84,w=.13),dict(o='mobil',p=[[-9.6,.05,2.2],[9.6,.05,2.2]],n=3,v=.8,k=.9,c=[0xffffff,0xc8412f,0x9aa1a7],w=.13)]
papan_nama(s,-.7,8.6,0,2.4);[s.tiang(x,z,.9,.8,4.2) for x,z in((-8.0,-6.4),(-3.2,-6.4),(1.9,-6.6),(4.1,-3.2),(-8.0,-.4),(-2.4,-.5),(1.5,-.8),(7.2,-3.4),(-6.6,1.6),(3.4,1.6),(-8.2,6.6),(-4.8,6.7),(5.8,4.0),(2.2,8.2),(8.9,5.4))]
pagar(m,[(-8.4,-7.4),(8.6,-7.4)]);pohon_acak(s,52,.66,1.0,[lambda x,z:kotak(x,z,.2,-3.0,18.2,9.4)<0,lambda x,z:abs(z-2.2)<.75,lambda x,z:kotak(x,z,-4.6,5.2,8.2,4.2)<0,lambda x,z:kotak(x,z,5.6,6.0,7.2,4.0)<0,lambda x,z:abs(x-1.6)<.7 and z>2,lambda x,z:-2.4<x<1.2 and z>7.6],19,(.8,1.4))
s.ekspor(5.6)
