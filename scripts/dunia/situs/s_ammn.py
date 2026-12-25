# AMMN: Batu Hijau. Pit tembaga-emas bundar berjenjang rapat dengan danau di dasar, konsentrator, smelter tembaga, katoda, PLTGU.
from situs import *
s=Situs('AMMN',10,71);X,Z=s.gx,s.gz;p=s.p;m=s.m;CX,CZ,RX,RZ=-3.0,-3.0,6.1,5.5
D=lambda x,z:radial(x,z,CX,CZ,RX,RZ,1.9,.05);n=13;hb=.345
def H(X,Z):
    h=jenjang(D(X,Z),hb,.375,n,.42);t=tumpuk(X,Z,6.6,-8.0,2.4,-8.9,1.4,1.1);return np.where(h<-.01,h,t*ss(.1,1.,-D(X,Z)))
s.tinggi(H);R1=[(2.9,0,2.7)]+spiral(CX,CZ,RX,RZ,0,-n*hb*.86,.72,-1.55,.99,.36,34);s.H,_,Q=jalur(X,Z,s.H,R1,.25,.16);h,sl=besar(s);d=D(p.X,p.Z)
p.dasar(p.tex('dirt_aerial_03',5.,srgb(160,146,122),kon=.8)*(.82+.36*p.n1)[...,None]);p.rumput(ss(.48,.60,p.n1*.6+p.n2*.4)*ss(.3,1.4,-d)*.9,(100,112,58))
catpit(s,d,h,sl,(178,170,152),(160,152,134),[],None,'aerial_ground_rock','rocks_ground_09',.5)
an=np.arctan2(p.Z-CZ,p.X-CX);zo=fbm(np.cos(an)*1.5+3,np.sin(an)*1.5+h*.22,4);p.lap(p.tex('rocks_ground_09',2.2,srgb(150,112,82),kon=1.)*(.75+.5*p.n2)[...,None],ss(.52,.62,zo)*ss(0,.3,d)*.8);p.lap(p.tex('rocks_ground_09',2.2,srgb(128,140,120),kon=1.)*(.75+.5*p.n2)[...,None],ss(.44,.34,zo)*ss(0,.3,d)*.75);p.kali(1-.20*ss(.45,.8,vn(an*40,h*1.2)),ss(.4,1.,sl)*ss(0,.2,d))
p.jalantanah([(a[0],a[1]) for a in Q],.22,(188,180,162),4,.9,0,.78);p.jalantanah([(2.9,2.7),(3.6,3.6),(6.4,3.9),(9.8,4.3)],.42,(176,164,142),7);p.jalantanah([(3.6,3.6),(1.4,4.6),(-3,4.6),(-9.4,3.9)],.36,(176,164,142),6)
p.beton(6.3,-2.9,6.0,6.6,0,(162,158,148),1.1,.95);p.beton(2.6,7.0,11.4,3.7,0,(164,160,152),1.1,.96);p.aspal([(-9.8,9.35),(9.8,9.35)],.24,True,True,0);p.tepi()
yd=float(s.H.min());kolam(m,lingkar(CX+.05,CZ-.05,1.55,40,1.08),yd+.62,0x2f9a94)
# konsentrator: penghancur, tumpukan bijih kasar berkubah, konveyor darat, gedung SAG, flotasi, pengental
m.box(3.5,0,.7,.9,.95,.8,DIN,0xd9dedd,top=ATP,tcol=0x3f8f86);m.cone(4.7,0,-1.0,1.05,1.05,24,BTU,0xe4e0d6,tl=1.6);konveyor(m,(3.6,.6,.5),(4.5,1.35,-.75),.18,.16,1.1,0xe4e7e8,0x3f8f86);konveyor(m,(4.9,.22,-1.7),(5.9,1.5,-3.0),.18,.16,1.1,0xe4e7e8,0x3f8f86)
gudang(m,6.5,-3.7,1.9,2.9,1.5,0,0xe3e8e7,0x3f8f86,.2,.16,2);gudang(m,8.2,-3.7,1.3,2.9,1.05,0,0xe3e8e7,0x3f8f86,.2,.12,2)
for x,z,r in((4.6,-4.9,.95),(6.9,-.7,.85),(8.75,-.7,.85)):
    m.cyl(x,0,z,r,r,.26,34,BTN,0xb9b6ad,False);m.cyl(x,.26,z,r+.02,r+.02,.03,34,BTN,0xc9c6bd,False,nv=1);kolam(m,lingkar(x,z,r-.05,34),.235,0x6f7f74);m.beam((x-r,.36,z),(x+r,.36,z),.09,.05,GRT,0x9aa1a5);m.cyl(x,.2,z,.08,.08,.26,10,CAT,0x3f8f86);m.rail([(x-r,.38,z+.05),(x+r,.38,z+.05)],.09,.005,0xe0b020,.3)
for i in range(4):
    for j in range(2):m.cyl(5.15+i*.0+j*.52,.0,-5.9+i*.0-.0+0*.5,.0001,.0001,.001,3)
tangkim(m,8.9,-2.0,.34,.6);tangkim(m,8.9,-5.7,.42,.7)
# smelter: tungku kilat bertingkat, konverter, cerobong tinggi, pabrik asam, rumah elektrolisis
m.box(.4,0,6.5,1.7,1.5,1.5,DIN,0xdfe4e5,top=ATP,tcol=0x8a5a3c);m.box(.4,1.5,6.5,1.2,1.0,1.1,DIN,0xdfe4e5,top=ATP,tcol=0x8a5a3c);m.box(.4,2.5,6.5,.7,.6,.7,DIN,0xdfe4e5,top=ATP,tcol=0x8a5a3c);m.box(.4,1.18,6.5,1.73,.20,1.53,DIN,0x9a5a34,top=False)
for y in(1.55,2.55):m.rail([(-.25,y,7.27),(1.05,y,7.27)],.10,.005,0xe0b020,.25)
gudang(m,2.35,6.5,1.5,2.0,1.15,pi/2,0xdfe4e5,0x8a5a3c,.22,.16,2);cerobong(m,-.95,5.7,6.6,.20);s.asap.append([-.95,6.7,5.7,.75,1]);m.pipe([(.4,2.9,5.95),(.4,3.3,5.4),(-.95,2.2,5.55)],.14,12,CAT,0xb3bbc0,.2)
for i,(x,r,hh) in enumerate(((4.15,.34,1.9),(5.0,.30,2.3),(5.8,.34,1.7))):
    m.cyl(x,0,5.95,r,r,hh,20,CAT,0xe6e9ea,False);m.dome(x,hh,5.95,r,.12,20,4,CAT,0xe6e9ea);[m.cyl(x,hh*f,5.95,r+.05,r+.05,.02,20,GRT,0x8d959b,nv=1) for f in(.45,.8)]
m.pipe([(4.15,2.05,5.95),(4.15,2.35,5.95),(5.0,2.35,5.95)],.07,8,GAL,0xc9ced1,.1);m.pipe([(5.0,2.45,5.95),(5.0,2.62,5.95),(5.8,2.62,5.95),(5.8,1.85,5.95)],.07,8,GAL,0xc9ced1,.1);rakpipa(m,[(1.6,5.35),(7.6,5.35)],.42,.62,6,.032)
[tangkim(m,4.4+i*.86,7.55,.36,.58,0xe8e6df) for i in range(3)];gudang(m,7.4,7.1,1.6,2.0,.75,0,0xe6e9ea,0x8a5a3c,.24,.12,2)
rg=np.random.default_rng(3)  # katoda tembaga
for i in range(9):
    for j in range(2):
        if rg.random()<.1:continue
        m.box(1.5+i*.31,0,8.05+j*.36,.24,.07+.05*int(rg.integers(1,5)),.27,GAL,0xd98a52,sub=0)
s.pasang('forklif',4.6,8.45,.4);s.pasang('forklif',1.0,8.3,2.)
# PLTGU: dua blok turbin gas dan HRSG
for i in range(2):
    x=5.0+i*1.7;z=1.85;m.box(x,0,z,1.2,.5,.42,DIN,0xe6e9ea,top=ATP,tcol=0xb9c2c8);m.box(x+.35,.5,z,.4,.34,.5,LVR,0xc9ced1);m.box(x-.75,0,z,.5,.85,.5,CAT,0xb9c2c8);cerbong2(m,x-.98,z,1.7,.12)
gardu(m,8.6,1.6,pi/2,2)
# alat di pit dan jalan
for x,z,r,k in((-6.4,-1.6,.6,.52),(-1.2,-6.5,2.2,.52),(-4.6,-5.6,1.,.52),(.4,-2.2,3.2,.52)):s.pasang('exca',x,z,r,k,0xd9d9d2)
for x,z,r in((-6.0,-2.0,1.4),(-1.7,-6.2,.4),(.0,-1.8,1.2)):s.pasang('trukk',x,z,r,.50,0xf0b41c)
s.gerak.append(dict(o='trukk',p=drone(Q[::-1]+[np.array([3.3,1.6,0])],s,.45),n=14,v=.42,k=.48,c=0xf0b41c,w=.10));s.gerak.append(dict(o='mobil',p=[[-9.6,.05,9.35],[9.6,.05,9.35]],n=5,v=.8,k=.9,c=[0xffffff,0xc8412f,0xffffff,0x9aa1a7],w=.11))
kantor(m,-6.6,7.4,1.8,.7,3,0,0xefece2);[s.pasang('mobil',-7.4+i*.33,8.4,pi/2,.9,[0xffffff,0xffffff,0x9aa1a7,0xc8412f,0xffffff][i]) for i in range(5)];p.aspal([(-7.8,8.4),(-5.4,8.4)],.24,False,False,0)
papan_nama(s,-3.2,8.35);[s.tiang(x,z,.95,.8,4.2) for x,z in((-5.0,5.2),(-1.8,7.9),(1.6,4.9),(3.4,7.9),(6.1,8.4),(8.8,5.4),(9.0,.4),(3.6,-2.6),(5.4,-6.4),(-8.2,6.4),(9.2,-4.6))];s.lampu+=[[-3.0,-2.0,-3.0,1.6,7],[-6.2,-1.8,-1.8,.9,4],[.4,3.6,7.4,.8,3]]
pohon_acak(s,60,.74,1.0,[lambda x,z:D(np.float64(x),np.float64(z))>-.9,lambda x,z:kotak(x,z,6.4,-1.6,7.0,11)<0,lambda x,z:kotak(x,z,2.4,6.9,12.2,4.8)<0,lambda x,z:kotak(x,z,-5.4,7.9,7.2,2.4)<0,lambda x,z:abs(z-4.4)<.8,lambda x,z:z>8.9],12,(.8,1.4))
s.ekspor(7.0)
