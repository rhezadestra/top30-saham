# AKRA (AKR Corporindo): terminal tangki BBM dan kimia dengan dermaga dan kapal tanker, kawasan industri JIIPE (smelter, pabrik kaca,
# pabrik kimia, kaveling siap jual), gardu dan pengolahan air, SPBU, dan truk tangki. Ilustrasi, bukan lokasi asli.
from tambahan import *
s=Situs('AKRA',15,421,N=1536,K=2);m=s.m;p=s.p;X,Z=p.X,p.Z;rg=np.random.default_rng(12)
TEPI=7.4;pt=np.minimum(X-TEPI,np.minimum(14.2-np.hypot(X,Z),10.6-np.abs(Z+1.6))+(p.n1-.5)*1.1);dasar(s,(170,150,120),(108,116,62),.6);
JL=[[(-15,2.6),(6.6,2.6)],[(-3.0,15),(-3.0,-14.4)],[(-13,-6.0),(6.4,-6.0)],[(5.9,2.6),(5.9,-12.6)]]
p.beton(3.0,-9.4,7.4,6.0,0,(168,166,158),1.0,.96);p.beton(1.4,-1.7,8.0,7.2,0,(166,163,154),1.0,.96);p.beton(-8.2,-2.0,9.4,6.6,0,(170,166,156),1.0,.95);p.beton(-8.6,6.6,6.2,5.0,0,(120,120,122),.9,.96)
for i,P in enumerate(JL):p.aspal(P,.38 if i<2 else .26,i<2,True,0)
# kaveling siap jual
for i in range(3):
    cx=-12.0+i*3.0
    q=kotak(X,Z,cx,-9.2,2.7,4.4,0,.2);p.lap(p.tex('dirt_aerial_02',3.,srgb(188,152,104),kon=.9)*(.84+.3*p.n2)[...,None],ss(.08,-.08,q))
    for a in(-1.25,1.25):
        for b in(-2.1,0,2.1):m.box(cx+a,0,-9.2+b,.04,.2,.04,KYU,0xd8c7a0,sub=0);m.box(cx+a,.16,-9.2+b,.055,.055,.055,CAT,MERAH,sub=0)
    m.box(cx,0,-7.2,.04,.4,.04,GAL,0x9aa1a5,sub=0);m.box(cx,.34,-7.2,.62,.30,.035,CAT,PUTIH,sub=0)
s.pasang('dozer',-9.0,-9.6,2.4,.9);s.pasang('exca',-6.3,-10.2,.7,.8,KUNING);p.tepi((112,116,62));laut(p,pt,(62,132,140),(16,52,80),False)
# dinding dermaga dan batu pelindung
m.box(TEPI,-.3,-2.0,.22,.38,19.4,BTN,0xb6b2a8,sub=2.)
for z in np.arange(-11.2,7.6,.9):m.box(TEPI+.14,-.1,z,.08,.14,.24,GRT,0x232426,sub=0);m.cyl(TEPI-.06,.08,z+.45,.05,.07,.10,10,CAT,KUNING,nv=1)
for z in list(np.arange(7.9,12.6,.5))+list(np.arange(-12.6,-11.6,.5)):
    if np.hypot(TEPI,z)<14.4:m.cone(TEPI+rg.uniform(-.1,.2),-.04,z,rg.uniform(.2,.34),rg.uniform(.14,.24),7,BTN,0x85827a)
# trestle dermaga dengan lengan muat
m.box(9.3,.05,-3.0,3.8,.1,.62,BTN,0xb9b5aa,sub=1.);m.box(11.3,.05,-2.4,.9,.12,4.2,BTN,0xb9b5aa,sub=1.)
for x in np.arange(7.9,11.2,.7):
    for b in(-.22,.22):m.cyl(x,-.6,-3.0+b,.06,.06,.66,8,BTN,0x8b867a,False,nv=2)
for z in np.arange(-4.2,-.4,.9):
    for x in(11.0,11.6):m.cyl(x,-.6,z,.08,.08,.66,8,BTN,0x8b867a,False,nv=2)
for j,c in enumerate((0xf0c030,0xc9ced1,0x3f8f5f)):m.pipe([(5.4,.26,-3.18+j*.17),(7.4,.26,-3.18+j*.17),(11.2,.26,-3.18+j*.17)],.04,8,CAT,c)
for z in(-3.2,-2.2,-1.2):m.cyl(11.55,.17,z,.07,.07,.5,8,CAT,0x2f6ea8,nv=1);m.rod((11.55,.65,z),(12.05,.86,z),.035,CAT,0x2f6ea8,6);m.rod((12.05,.86,z),(12.3,.44,z),.03,CAT,0xf0c030,6)
def tanker(x,z,ry,L=5.6,B=1.35,badan=0x1d2a38):
    m.push(x,0,z,ry);h=B/2;O=[(-L/2,-h*.9),(L*.3,-h),(L*.43,-h*.55),(L/2,0),(L*.43,h*.55),(L*.3,h),(-L/2,h*.9)]
    for i,(a,b) in enumerate(O):
        c,d=O[(i+1)%len(O)]
        for y0,y1,col in((-.02,.16,0x8a2b22),(.16,.5,badan),(.5,.55,PUTIH)):m.quad((c,y0,d),(a,y0,b),(a,y1,b),(c,y1,d),CAT,col)
    for i in range(1,len(O)-1):m.tri((O[0][0],.5,O[0][1]),(O[i+1][0],.5,O[i+1][1]),(O[i][0],.5,O[i][1]),CAT,0x9a4a38)
    for k in(-.13,.13):m.pipe([(-L*.22,.58,k),(L*.34,.58,k)],.035,6,CAT,0xd9dcdd)
    for i in range(5):
        a=-L*.18+i*L*.12;m.pipe([(a,.56,-h*.8),(a,.56,h*.8)],.028,6,CAT,0xc9ced1)
        for k in(-h*.45,h*.45):m.cyl(a+.16,.5,k,.09,.09,.09,10,CAT,0xb86a48,nv=1)
    m.box(-L*.38,.5,0,L*.14,.55,B*.82,CAT,PUTIH,sub=0);m.box(-L*.38,1.05,0,L*.11,.24,B*.95,KCA,0xffffff,top=CAT,tcol=PUTIH);m.box(-L*.44,1.29,0,.22,.42,.22,CAT,MERAH,sub=0)
    m.rod((L*.4,.55,0),(L*.4,1.15,0),.015,GAL,0xb9bdbf,5);m.rail([(-L*.48,.56,-h*.88),(L*.28,.56,-h*.95)],.11,.005,0xe0e3e4,.35);m.rail([(-L*.48,.56,h*.88),(L*.28,.56,h*.95)],.11,.005,0xe0e3e4,.35)
    for a in(-L*.42,L*.42):s.lampu.append([x+cos(ry)*a,1.0,z-sin(ry)*a,.8,3.2])
    m.pop()
tanker(12.65,-1.9,pi/2,5.4,1.25);tanker(10.4,4.6,pi/2+.25,3.4,.95,0x8a3a30)
# terminal tangki dalam tanggul
def tanggul(cx,cz,w,d):
    for a,b,ww,dd in((0,-d/2,w,.08),(0,d/2,w,.08),(-w/2,0,.08,d),(w/2,0,.08,d)):m.box(cx+a,0,cz+b,ww,.12,dd,BTN,0xb3afa5,sub=1.)
tanggul(1.4,-1.7,7.4,6.6)
for i in range(4):
    for j in range(3):
        x=-1.3+i*1.8;z=-3.9+j*2.05;r=.66 if j<2 else .5;tangkim(m,x,z,r,1.0 if j<2 else .72,0xf2f2ee,pita=[BIRU,MERAH][j%2] if i%2==0 else None)
rakpipa(m,[(-2.3,-4.95),(5.2,-4.95)],.36,.56,5,.03);rakpipa(m,[(-2.3,1.35),(5.2,1.35),(5.2,-2.9)],.34,.5,5,.03,(0xf0c030,0xc9ced1,0x3f8f5f))
[s.pasang('tangki',-1.6+i*1.25,2.0,0,.82) for i in range(3)];[orang(m,x,z,ORANYE) for x,z in((-.4,1.75),(3.9,1.7),(6.6,-2.6),(6.9,.4))]
# JIIPE: smelter, pabrik kaca, pabrik kimia, gardu, pengolahan air
m.box(1.3,0,-10.2,1.9,1.55,1.8,DIN,0xdfe4e5,top=ATP,tcol=0x8a5a3c);m.box(1.3,1.55,-10.2,1.1,.75,1.2,DIN,0xdfe4e5,top=ATP,tcol=0x8a5a3c);gudang(m,3.3,-10.3,1.6,2.2,.95,0,0xdfe4e5,0x8a5a3c,.22,.14,2);cerobong(m,.0,-11.2,5.6,.19);s.asap.append([0,5.7,-11.2,.6,1]);konveyor(m,(2.9,.2,-8.2),(1.5,1.5,-9.3),.16,.16,1.0,0xe4e7e8,0x8a5a3c)
gudang(m,-.2,-7.6,1.2,2.6,.66,pi/2,0xe6eef0,0x3f8f86,.24,.1,0);[cerbong2(m,-1.6+i*.5,-8.5,2.1,.09) for i in range(2)];s.asap.append([-1.6,2.2,-8.5,.3,2])
for i in range(3):x=3.0+i*.6;m.cyl(x,0,-7.5,.18,.18,1.5+.3*(i%2),14,CAT,0xe6e9ea,False);m.dome(x,1.5+.3*(i%2),-7.5,.18,.1,14,4,CAT,0xe6e9ea);[m.cyl(x,f,-7.5,.23,.23,.02,14,GRT,0x8d959b,nv=1) for f in(.6,1.1)]
for i in range(2):bejana(m,(4.9,.34,-8.2+i*.5),(6.0,.34,-8.2+i*.5),.16,CAT,0xeceeee,2)
gardu(m,-5.2,-3.4,0,4);[sutet(m,x,z,3.1,.2) for x,z in((-12.6,-4.6),(-7.6,-4.9))]
for x,z,r in((-11.4,-1.0,.8),(-9.4,-1.0,.8),(-11.4,.95,.62)):m.cyl(x,0,z,r,r,.24,30,BTN,0xb9b6ad,False);kolam(m,lingkar(x,z,r-.06,30),.2,0x4f9fb0);m.beam((x-r,.32,z),(x+r,.32,z),.08,.05,GRT,0x9aa1a5);m.cyl(x,.18,z,.07,.07,.24,8,CAT,BIRU)
gudang(m,-8.2,-.4,1.5,2.6,.72,pi/2,0xeef0ea,0x9fb1b8,.2,.08,0);kantor(m,-6.0,.4,1.7,.9,4,0,0xf0ece2);[s.pasang('mobil',-7.0+i*.34,1.45,pi/2,.84,int([0xf4f2ec,BIRU,0x24282d,0xf4f2ec,MERAH,0x9aa1a7,0xf4f2ec][i])) for i in range(7)]
# SPBU
for x,z in((-9.8,5.8),(-7.4,5.8),(-9.8,7.6),(-7.4,7.6)):m.cyl(x,0,z,.07,.07,.95,10,CAT,0xe4e4de,False,nv=2)
m.box(-8.6,.95,6.7,3.2,.16,2.6,CAT,0xf4f4f0,bot=True);m.box(-8.6,.93,6.7,3.26,.09,2.66,CAT,MERAH,top=False);m.box(-8.6,1.02,6.7,3.27,.05,2.67,CAT,BIRU,top=False)
for x in(-9.3,-7.9):
    for z in(6.1,7.3):m.box(x,0,z,.5,.05,.22,BTN,0xc9c6bd,sub=0);m.box(x,.05,z,.16,.34,.13,CAT,MERAH,sub=0);m.box(x,.28,z+.07,.10,.07,.01,GLS,sub=0);s.lampu.append([x,.9,z,.9,2.6])
for x,z,ry,c in((-9.85,6.1,0,0xf4f2ec),(-8.45,7.3,0,0x2c5f96),(-7.35,6.1,0,0x24282d),(-10.7,7.3,0,MERAH)):s.pasang('mobil',x,z,ry,.95,int(c))
kantor(m,-11.0,9.0,1.3,.7,1,0,0xf4f2ec);m.box(-6.2,0,4.6,.3,1.3,.12,CAT,BIRU);m.box(-6.2,.95,4.67,.24,.24,.01,CAT,PUTIH,sub=0,g=.6);[orang(m,x,z,MERAH) for x,z in((-9.1,6.4),(-7.7,7.0))]
# hidup
s.gerak+=[dict(o='tangki',p=[[-14.4,.04,2.6],[6.2,.04,2.6]],n=6,v=.7,k=.86,w=.17),dict(o='tangki',p=[[-3.0,.04,14.4],[-3.0,.04,-13.6]],n=4,v=.55,k=.82,w=.17),dict(o='lori',p=[[-12.6,.04,-6.0],[6.2,.04,-6.0]],n=3,v=.55,k=.82,c=[0xf4f2ec,0x8a5a3c,0x2f6ea8],w=.13),dict(o='mobil',p=[[5.9,.04,2.4],[5.9,.04,-12.4]],n=3,v=.7,k=.86,c=[0xf4f2ec,MERAH,0x24282d],w=.11)]
papan_nama(s,.9,8.6,0,2.9)
[s.tiang(x,z,1.0,1.0,5.0) for x,z in((-12.6,1.7),(-7.8,3.4),(-4.0,3.5),(-1.8,3.5),(2.6,3.5),(5.2,3.5),(-2.2,-5.1),(5.2,-5.1),(-6.8,-6.9),(2.0,-6.9),(6.8,-9.6),(-3.9,-1.6),(6.8,.6))]
s.lampu+=[[1.4,1.6,1.0,1.4,4.6],[1.4,1.6,-4.4,1.4,4.6],[1.3,2.6,-9.0,1.0,4.0]]
jj=jauh_jalan(JL,.95)
def pakai(x,z):return (x>TEPI-.5 and min(14.6-np.hypot(x,z),11.2-abs(z+1.6))>0) or kt(x,z,3.0,-9.4,8.0,6.6) or kt(x,z,1.4,-1.7,8.4,7.8) or kt(x,z,-8.2,-2.0,9.8,7.0) or kt(x,z,-8.8,7.2,7.0,5.8) or kt(x,z,-9.0,-9.2,9.4,5.2) or kt(x,z,.9,8.8,3.8,1.6)
kampung(s,42,lambda x,z:jj(x,z) and not pakai(x,z) and z>3.6,rg,x0=-9,x1=6.2,z0=4,z1=14)
jh=jauh_jalan(JL,.62)
hutan(s,250,lambda x,z:jh(x,z) and not pakai(x,z),rg)
s.ekspor(6.2)
