# ADRO (Alamtri): smelter aluminium Kaltara (dua potline panjang, pusat olah gas, silo alumina, cor), pembangkit, batu bara metalurgi.
from situs import *
s=Situs('ADRO',10,23);X,Z=s.gx,s.gz;p=s.p;m=s.m
p.dasar(p.tex('dirt_aerial_03',5.,srgb(150,134,112),kon=.8)*(.82+.36*p.n1)[...,None]);p.rumput(ss(.46,.60,p.n1*.6+p.n2*.4)*.9,(104,112,60))
T_=np.maximum(tumpuk(X,Z,-8.0,4.9,-4.4,5.3,.95,.95),tumpuk(X,Z,-7.4,7.0,-4.6,7.2,.75,.70));s.H=np.where(T_>0,T_,s.H)
p.beton(0,-4.55,16.2,5.2,0,(160,157,150),1.2,.95);p.beton(4.9,1.0,8.6,3.9,0,(164,160,152),1.1,.95);p.beton(-4.6,.9,6.6,3.6,0,(158,154,146),1.1,.9)
for P,w in(([(-9.9,-1.3),(9.9,-1.3)],.26),([(-9.9,3.35),(9.9,3.35)],.28),([(.35,-1.3),(.35,9.8)],.28),([(-9.6,-7.6),(9.6,-7.6)],.22)):p.aspal(P,w,True,True,0)
q0=kotak(p.X,p.Z,-6.1,5.9,5.2,3.9,.05,.8);p.lap(p.tex('gravel_stones',2.,srgb(30,29,30),kon=1.1)*(.7+.7*p.n2)[...,None],ss(.35,-.35,q0+(p.n2-.5)*.9)*.93);p.beton(5.4,6.3,6.2,3.6,0,(150,150,148),0,.0);p.rumput(ss(.1,-.1,kotak(p.X,p.Z,5.6,6.6,8.4,5.4,0,.6))*.9,(96,116,56));p.beton(3.6,5.6,2.6,2.4,0,(166,163,156),.7,1);p.tepi()
# dua potline
for z in(-5.65,-3.75):
    gudang(m,0,z,1.25,14.6,.62,pi/2,0xeef0ef,0xd3d9dc,.42,.20,2,lay=DIN);m.box(0,.05,z,14.62,.16,1.27,DIN,0x2f6f9f,top=False)
for x in(-6.2,-2.1,2.1,6.2):m.box(x,.05,-4.7,.5,.42,.8,DIN,0xdfe4e6,top=ATP,tcol=0xb9c2c8)
# pusat pengolahan gas (GTC) di sisi belakang: modul filter, saluran, cerobong, silo alumina
for x in(-4.2,4.2):
    for i in range(6):m.box(x-1.5+i*.6,.55,-6.95,.46,.62,.62,CAT,0xc4cbcf);m.quad((x-1.5+i*.6-.23,.55,-6.64),(x-1.5+i*.6+.23,.55,-6.64),(x-1.5+i*.6+.05,.25,-6.80),(x-1.5+i*.6-.05,.25,-6.80),CAT,0xaab2b7,sub=0);[m.box(x-1.5+i*.6+a,0,-6.95+b,.03,.55,.03,CAT,0x7d868c,sub=0) for a in(-.2,.2) for b in(-.28,.28)]
    m.pipe([(x-2.2,1.42,-6.95),(x+2.0,1.42,-6.95)],.17,12,CAT,0xb3bbc0);m.pipe([(x-2.6,.85,-6.4),(x+2.6,.85,-6.4)],.13,10,CAT,0xc9ced1)
    for i in range(5):m.pipe([(x-2.+i*1.0,.75,-6.18),(x-2.+i*1.0,.86,-6.4)],.05,7,CAT,0xc9ced1)
    cerobong(m,x+2.35,-6.95,3.6,.15,False);silo(m,x-2.55,-7.0,.34,1.6,0,0xe9ebea,.35,.4,16,CAT)
# silo alumina besar dan konveyor
for i,x in enumerate((-8.0,-6.6,-5.2)):silo(m,x,.75,.60,2.1,0,0xe3e0d8,0,.26,24)
m.box(-6.6,2.34,.75,3.2,.22,.30,DIN,0xdfe4e6,top=ATP,tcol=0x5f87a3);konveyor(m,(-9.7,.35,2.4),(-8.1,2.40,.95),.18,.18,1.1,0xe4e7e8,0x5f87a3);m.box(-3.5,0,.5,1.5,1.5,1.4,DIN,0xe3e7e8,top=ATP,tcol=0x5f87a3);m.box(-3.5,1.5,.5,.8,.8,.8,DIN,0xe3e7e8,top=ATP,tcol=0x5f87a3);cerbong2(m,-2.6,.1,2.6,.08);gudang(m,-3.9,2.1,1.0,3.0,.55,pi/2,0xe3e7e8,0x5f87a3,.3,.1,1)
# pabrik cor dan tumpukan ingot
gudang(m,3.1,.45,1.7,3.8,.85,pi/2,0xeceeee,0x3f7fae,.25,.16,2);rg=np.random.default_rng(1)
for i in range(9):
    for j in range(3):
        if rg.random()<.12:continue
        m.box(5.65+i*.42,.0,1.35+j*.48,.32,.10+.06*int(rg.integers(1,4)),.36,GAL,0xe9eef2,sub=0)
for x,z,r in((5.4,2.55,.3),(7.6,.9,2.2),(6.9,2.7,1.2)):s.pasang('forklif',x,z,r)
# pembangkit listrik smelter
m.box(6.4,0,-.25,1.3,2.5,1.1,DIN,0xd3dbdf,top=ATP,tcol=0x5f87a3);m.box(6.4,1.8,-.25,1.34,.26,1.14,DIN,0x2f6f9f,top=False);m.box(7.95,0,-.25,1.3,2.5,1.1,DIN,0xd3dbdf,top=ATP,tcol=0x5f87a3);m.box(7.95,1.8,-.25,1.34,.26,1.14,DIN,0x2f6f9f,top=False);m.box(7.2,2.5,-.25,2.2,.3,.6,DIN,0xc9d2d7,top=ATP,tcol=0x5f87a3);cerobong(m,9.05,-.3,4.9,.17);s.asap.append([9.05,5.0,-.3,.7,1])
gardu(m,5.1,-2.35,pi,3);sutet(m,8.6,-2.45,2.7,.2);sutet(m,9.2,-5.2,2.7,.1);[kabel(m,(8.6+a*cos(.2),2.7*f-.1,-2.45-a*sin(.2)),(9.2+a*cos(.1),2.7*f-.1,-5.2-a*sin(.1)),.2) for a,f in((.62,.64),(-.62,.64),(.5,.8),(-.5,.8))];[kabel(m,(4.2+i*.95,.95,-1.8),(8.6-.6+i*.6,1.65,-2.45),.12) for i in range(3)]
# batu bara metalurgi: hopper, konveyor pemuat, alat
m.box(-3.2,0,6.0,.8,.7,.7,DIN,0xd6dadb,top=ATP,tcol=0x9a6a4c);konveyor(m,(-3.4,.55,6.0),(-5.6,1.5,6.15),.16,.12,1.2,0xe4e7e8,0x5f87a3,s.y);s.pasang('exca',-3.9,4.4,2.6,.62,0xf0b41c);s.pasang('trukb',-2.7,4.5,.2,.66,0xf0b41c);s.pasang('dozer',-7.2,6.15,.4,.9)
# kantor, taman, parkir
kantor(m,3.6,6.0,1.9,.75,3,0,0xf0eee6);p.o=p.o;m.box(3.6,0,6.55,.7,.32,.35,GLS,0xffffff,top=BTN,tcol=0xdddad2)
for i in range(7):s.pasang('mobil',2.6+i*.32,7.35,pi/2,.86,[0xf4f2ec,0x9aa1a7,0x2a2e33,0xf4f2ec,0xb23327,0xf4f2ec,0x3b5f86][i])
p.aspal([(1.9,7.35),(5.3,7.35)],.24,False,False,0)
papan_nama(s,-1.9,8.75);s.gerak+= [dict(o='lori',p=[[-9.8,.05,3.35],[9.8,.05,3.35]],n=5,v=.55,k=.8,c=[0xd8d2c4,0x2f6ea8,0xc8412f,0xe9e6de,0x3f7f5f],w=.13),dict(o='mobil',p=[[-9.8,.05,-1.3],[9.8,.05,-1.3]],n=4,v=.8,k=.86,c=[0xf4f2ec,0xf4f2ec,0xc8412f,0x9aa1a7],w=.12)]
for x,z in((-8.6,-1.7),(-4.4,-1.7),(-.4,-1.7),(3.4,-1.7),(-8.6,2.95),(-2.0,2.95),(2.0,2.95),(6.0,2.95),(9.0,2.95),(.75,5.4),(.75,8.0),(-7.0,-7.3),(0,-7.3),(7.0,-7.3),(5.5,7.9),(-5.8,4.0)):s.tiang(x,z,.8,.7,3.8)
pagar(m,[(-9.0,-7.95),(9.0,-7.95)]);pohon_acak(s,54,.55,1.0,[lambda x,z:abs(x)<8.4 and z<3.0,lambda x,z:abs(z-3.35)<.7,lambda x,z:abs(z+1.3)<.7,lambda x,z:abs(z+7.6)<.7,lambda x,z:abs(x-.35)<.7,lambda x,z:kotak(x,z,-6.1,5.9,6.0,4.6)<0,lambda x,z:kotak(x,z,3.7,6.2,4.0,3.2)<0,lambda x,z:-3.6<x<-.3 and z>7.9],5,(.8,1.4))
s.ekspor(5.4)
