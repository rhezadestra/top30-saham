# PTBA: tambang Tanjung Enim. Pit berjenjang berlapis batu bara, timbunan, stasiun muat kereta, rangkaian KAI, PLTU mulut tambang.
from situs import *
s=Situs('PTBA',10,11);X,Z=s.gx,s.gz
def lubangd(X,Z):  # jarak masuk ke pit
    a=np.arctan2(Z+3.2,X+3.4);r=np.hypot((X+3.4)/1.16,(Z+3.2));b=4.9*(1+.09*np.sin(2*a+.6)+.06*np.sin(3*a+2.)+.03*np.sin(7*a));return b-r+(fbm(X*.9,Z*.9,3)-.5)*.35
def H(X,Z):
    h=jenjang(lubangd(X,Z),.46,.78,6,.34);t=tumpuk(X,Z,-8.6,-7.0,-9.4,-1.0,2.3,1.5);t=np.maximum(t,tumpuk(X,Z,1.4,-9.2,4.2,-8.4,1.3,.0));t=np.round(t/.5*1.0)*.5*.35+t*.65
    return h+t*ss(.4,1.4,-lubangd(X,Z))
s.tinggi(H)
R1=[(2.6,0,1.9),(1.4,-.05,.6),(.3,-.75,-.4),(-1.2,-1.35,-.1),(-3.4,-1.85,-.3),(-5.2,-2.25,-1.6),(-5.4,-2.55,-3.2),(-4.2,-2.72,-3.9)]
s.H,_,Q=jalur(X,Z,s.H,R1,.42,.30);p=s.p;h,sl=besar(s);d=lubangd(p.X,p.Z)
# warna tanah
p.dasar(p.tex('dirt_aerial_03',5.,srgb(158,136,106),kon=.9)*(.80+.40*p.n1)[...,None]);p.rumput(ss(.50,.62,p.n1*.6+p.n2*.4)*ss(.2,1.2,-d)*.85)
muka=ss(.35,.9,sl)*ss(-.05,.12,d);lap=p.tex('excavated_soil_wall',3.,srgb(176,146,104),kon=.9,rot=1.57)*(.80+.40*p.n2)[...,None];p.lap(p.tex('dirt_aerial_02',4.2,srgb(170,146,112),kon=.7)*(.78+.42*p.n1)[...,None],ss(-.15,.2,d));p.lap(lap,muka)
w=(p.n2-.5)*.16+(p.n1-.5)*.35
for y0,t in((-.86,.10),(-1.52,.17),(-2.30,.30)):p.lap(p.tex('gravel_stones',1.8,srgb(26,25,26),kon=1.)*(.7+.7*p.n3)[...,None],ss(t+.05,t-.03,np.abs(h-y0+w*.35))*ss(.05,.3,d)*ss(.25,.6,sl))
p.lap(p.tex('gravel_stones',2.2,srgb(24,23,24),kon=1.1)*(.65+.8*p.n2)[...,None],ss(-2.42,-2.62,h+w*.2)*.96)
p.kali(np.full(p.X.shape,.80),ss(.0,-2.6,h)*.6)
Qd=[(q[0],q[1]) for q in Q];p.jalantanah(Qd,.40,(150,130,104),7,.92,0);p.jalantanah([(2.6,1.9),(4.2,2.6),(6.6,3.3),(9.6,3.6)],.48,(150,130,104),7);p.jalantanah([(2.6,1.9),(0,3.4),(-4,3.6),(-9.6,4.2)],.40,(156,134,106),5);p.jalantanah([(-5.8,2.6),(-7.6,.6),(-8.2,-2.4)],.36,(156,134,106),5)
# pelataran batu bara
hit_=p.tex('gravel_stones',2.,srgb(30,29,30),kon=1.1)*(.7+.7*p.n2)[...,None]
q0=kotak(p.X,p.Z,6.5,.2,6.6,4.6,.0,1.);p.lap(hit_,ss(.35,-.35,q0+(p.n2-.5)*.9)*.93)
T_=np.maximum(tumpuk(X,Z,4.4,1.35,8.7,1.35,.82,.86),tumpuk(X,Z,4.4,-.95,8.7,-.95,.82,.92));s.H=np.where(T_>0,np.maximum(s.H,T_),s.H);p.noda(2.6,6.1,1.3,.75,srgb(30,29,29));p.noda(4.6,6.2,1.6,.5,srgb(38,36,36))
P=[(-10.6,6.9),(-5,6.35),(0,6.2),(5,6.2),(10.6,6.6)];L=rel(s,P);P2=[(-10.6,7.7),(-5,7.1),(0,6.95),(5,6.95),(10.6,7.35)];rel(s,P2)
p.beton(-6.6,1.2,4.4,2.6,.0,(150,144,134),.9,.9);p.beton(5.6,-5.4,7.2,4.6,0,(158,154,146),1.2,.92);p.aspal([(9.8,3.6),(8.9,-1.2),(8.9,-8.6)],.24,False);p.tepi()
m=s.m
# stasiun muat kereta (TLS) mengangkangi rel
for x in(1.95,3.25):
    for z in(5.55,6.85):m.box(x,0,z,.17,1.45,.17,BTN,0xb9b5ab,top=False)
m.box(2.6,1.35,6.2,1.7,.14,1.7,BTN,0xb9b5ab);silo(m,2.6,6.2,.82,1.75,1.49,0xcfcac0,0,.22,24);m.box(2.6,1.05,6.2,.5,.3,.42,CAT,0x4f7fae);m.box(3.75,0,5.35,.5,.8,.5,DIN,0xdfe3e4,top=ATP,tcol=0x6f8aa0)
m.box(2.6,3.52,6.2,.9,.42,.7,DIN,0x8fb0c8,top=ATP,tcol=0x6f8aa0);konveyor(m,(6.4,.12,2.75),(2.95,3.60,5.95),.24,.24,1.2,0xe4e7e8,0x5f7f98,s.y);m.box(6.55,0,2.75,.8,.62,.7,DIN,0x8fb0c8,top=ATP,tcol=0x6f8aa0)
# penumpuk/pengambil di antara dua timbunan
rel_=[(3.9,.02,.2),(9.4,.02,.2)]
for z in(.02,.38):m.beam((3.9,.05,z),(9.4,.05,z),.03,.05,GAL,0x8a7a6c)
konveyor(m,(9.5,.10,.2),(3.6,.10,.2),.16,.10,9,0x7a8288,0x59636a,None);m.box(6.7,.1,.2,.7,.3,.62,CAT,0xe0a81e);m.box(6.7,.4,.2,.32,.5,.32,CAT,0xe0a81e);m.truss((6.7,.86,.2),(6.1,1.12,-1.9),.14,.16,9,.010,CAT,0xe0a81e);m.truss((6.7,.86,.2),(7.0,.95,1.25),.14,.16,5,.010,CAT,0xe0a81e);m.rod((6.7,1.5,.2),(6.15,1.25,-1.7),.010,GAL,0x55585c,3);m.rod((6.7,1.5,.2),(6.98,1.1,1.2),.010,GAL,0x55585c,3);m.box(6.7,.86,.2,.08,.66,.08,CAT,0xe0a81e);m.push(6.08,1.05,-1.95,.28,1,pi/2);m.cyl(0,-.05,0,.26,.26,.10,12,GRT,0x6a5a30);m.pop();m.box(7.02,.86,1.3,.34,.22,.26,BTN,0x8a8f94)
# konveyor dari pit: hopper, penghancur, galeri panjang
m.box(2.9,0,.0,.95,.85,.8,DIN,0xd6dadb,top=ATP,tcol=0x9a6a4c);m.quad((2.5,.85,-.45),(3.3,.85,-.45),(3.4,1.15,-.75),(2.4,1.15,-.75),CAT,0x7a6a50);konveyor(m,(3.2,.55,.1),(4.0,.16,.2),.2,.2,2,0xe4e7e8,0x5f7f98,None)
# PLTU mulut tambang
gudang(m,5.6,-5.2,1.5,3.0,1.25,0,0xe6e9ea,0x6f9ac0,.18,.14,2);m.box(4.1,0,-5.4,1.5,3.1,1.7,DIN,0xd7dde0,top=ATP,tcol=0x7a93a6);m.box(4.1,2.35,-5.4,1.54,.28,1.74,DIN,0x3f78a8,top=False);m.box(4.1,3.1,-5.6,.9,.5,.8,DIN,0xcfd6da,top=ATP,tcol=0x7a93a6);m.box(3.05,0,-5.4,.55,2.3,1.5,DIN,0xc2ccd2,top=ATP,tcol=0x7a93a6)
m.box(4.1,0,-7.1,1.6,1.15,.9,CAT,0xa9b2b8);
for i in range(5):m.box(3.5+i*.3,1.15,-7.1,.18,.12,.6,LVR,0x8c969c)
m.pipe([(4.1,1.0,-7.5),(4.1,1.0,-8.2),(5.2,1.0,-8.2)],.20,12,CAT,0xb3bbc0,.25);cerobong(m,5.4,-8.2,5.6,.19);s.asap.append([5.4,5.7,-8.2,.9,1])
for i in range(4):  # menara pendingin berderet
    x=7.6;z=-7.4+i*.85;m.box(x,0,z,1.0,.62,.80,LVR,0xc9ced1,top=BTN,tcol=0xb0b4b5);m.cyl(x,.62,z,.32,.36,.24,18,CAT,0xd9dddf,False);m.cyl(x,.70,z,.30,.30,.02,14,GRT,0x2f3437);s.asap.append([x,.95,z,.42,2])
konveyor(m,(8.7,.14,-.95),(4.4,2.9,-4.7),.18,.18,1.3,0xe4e7e8,0x5f7f98,s.y);tangkim(m,7.3,-3.5,.42,.62);tangkim(m,8.3,-3.5,.42,.62)
for i in range(3):m.box(6.0+i*.55,.05,-3.1,.32,.26,.26,CAT,0x8d9a92);m.box(6.0+i*.55,.12,-2.94,.28,.14,.05,LVR,0x7d8a82)
sutet(m,9.0,-5.6,2.9,.3);sutet(m,7.6,-9.2,2.9,.5);[kabel(m,(9.0+a*cos(.3),2.9*f-.1,-5.6-a*sin(.3)),(7.6+a*cos(.5),2.9*f-.1,-9.2-a*sin(.5)),.25) for a,f in((.62,.64),(-.62,.64),(.52,.8),(-.52,.8),(.4,.95),(-.4,.95))]
# bengkel, kantor, papan
gudang(m,-7.6,.9,1.5,2.0,.72,pi/2,0xe9ebe6,0x9c4a34,.22,.0,3);kantor(m,-5.2,.7,1.4,.7,2,0,0xefece2);tangkim(m,-4.6,2.05,.26,.42,pita=0x2f6ea8);tangkim(m,-5.25,2.05,.26,.42,pita=0x2f6ea8)
for x,z,c,r in((-6.9,2.2,0xffffff,.1),(-6.3,2.25,0xffffff,0),(-5.9,2.25,0xc8412f,0)):s.pasang('mobil',x,z,pi/2+r,1.,c)
for x,z,r in((-8.6,2.25,1.5),(-7.75,2.25,1.6)):s.pasang('truk0',x,z,r,.82,0xf0b41c)
papan_nama(s,-2.6,8.7)
# alat di pit
for x,z,r,k in((-3.9,-3.0,2.4,.72),(-6.3,-4.6,.6,.72),(-1.0,-5.6,-2.2,.66)):s.pasang('exca',x,z,r,k,0xf0b41c)
for x,z,r in((-3.0,-3.5,.8),(-5.6,-4.0,3.5)):s.pasang('trukb',x,z,r,.72,0xf0b41c)
for x,z,r in((-2.1,-4.4,1.),(7.9,1.9,.2),(5.2,.0,2.8)):s.pasang('dozer',x,z,r,.9)
s.gerak.append(dict(o='trukb',p=drone([q for q in Q][::-1]+[np.array([2.75,1.2,0])],s),n=5,v=.55,k=.72,c=0xf0b41c,w=.17))
L2=[[a[0],a[1],a[2]] for a in L];n=9;s.gerak.append(dict(o='gerbong',p=L2,n=n,v=.62,r=1,j=1.16,k=1.0,c=0x6d4a3a));s.gerak.append(dict(o='lok',p=L2,n=1,v=.62,r=1,j=0,k=1.,c=0xb03a2e,o0=n*1.16+.2))
for x,z in((-2.6,3.9),(1.2,3.6),(4.0,3.4),(-6.6,2.9),(8.9,2.6),(3.2,-3.4),(6.7,-2.6),(8.6,-6.4),(2.0,7.8),(-3.2,7.8)):s.tiang(x,z,.95,.8,4.4)
s.lampu+=[[2.6,1.2,7.2,.9,4],[-3.6,-1.6,-2.4,1.0,5],[-6.0,-1.6,-4.0,.8,4],[4.1,3.7,-4.2,.8,4]]
pohon_acak(s,46,.72,1.0,[lambda x,z:lubangd(np.float64(x),np.float64(z))>-1.0,lambda x,z:kotak(x,z,6.3,.2,7.4,5.6)<0,lambda x,z:kotak(x,z,6.2,-5.6,7.6,7.8)<0,lambda x,z:4.9<z<9.4,lambda x,z:abs(z-3.6)<.8,lambda x,z:kotak(x,z,-6.6,1.2,5,3.4)<0])
s.ekspor(6.2)
