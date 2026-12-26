# INCO (Vale Indonesia): tambang nikel laterit berjenjang, smelter Sorowako (pengering, tanur putar, tungku listrik, konverter matte),
# Danau Matano dengan bendungan PLTA, stok bijih, HPAL yang masih dibangun, dan reklamasi. Ilustrasi, bukan lokasi asli.
from tambahan import *
s=Situs('INCO',14,461,N=1536);X,Z=s.gx,s.gz;p=s.p;m=s.m;rg=np.random.default_rng(14)
tepian=lambda x:7.6+.7*np.sin(x*.34+1.1)+.3*np.sin(x*.95)
def H(X,Z):
    b=3.0*np.exp(-((X+7.6)/4.4)**2-((Z+6.4)/3.8)**2)+2.6*np.exp(-((X+1.0)/4.2)**2-((Z+10.2)/2.8)**2)+1.6*np.exp(-((X+11.0)/2.4)**2-((Z-.6)/3.0)**2)+(fbm(X*.5,Z*.5,3)-.5)*.3
    b=np.maximum(0,b-.2);l=b/.32;f=l-np.floor(l);t=(np.floor(l)+ss(.55,1.,f))*.32
    danau=-np.clip((Z-tepian(X))/1.2,0,1)*.28
    hulu=2.8*np.exp(-((X-10.6)/2.0)**2-((Z+9.4)/2.8)**2)
    return np.where(Z>tepian(X)-.05,danau,t+hulu*ss(8.6,9.8,X)*ss(.0,1.,np.abs(X-10.4)*.8))
s.tinggi(H);R1=[(-1.6,0,-3.3),(-2.6,0,-3.9),(-3.8,.5,-4.0),(-6.6,1.2,-4.4),(-8.8,1.6,-6.0),(-6.8,2.2,-7.2)];s.H,_,Q=jalur(X,Z,s.H,R1,.30,.22);h,sl=besar(s)
hijau=p.tex('leafy_grass',2.4,srgb(84,112,52),kon=.9)*(.74+.5*p.n1)[...,None];p.dasar(hijau)
merah=ss(.16,-.16,kotak(p.X,p.Z,-4.6,-4.6,11.4,8.6,.3,1.4)+(p.n1-.5)*2.2)
p.lap(p.tex('red_mud_stones',4.,srgb(170,84,44),kon=.8)*(.74+.5*p.n1)[...,None],merah);p.lap(p.tex('red_laterite_soil_stones',2.2,srgb(130,56,32),kon=1.)*(.7+.55*p.n2)[...,None],ss(.35,.9,sl)*merah)
p.kali(1-.28*ss(.45,.8,vn(p.X*6,p.Z*1.2)),ss(.4,1.,sl)*merah)
p.jalantanah([(a[0],a[1]) for a in Q],.28,(192,118,72),5,.9,0,.74)
p.beton(2.6,-.6,10.2,5.4,0,(166,156,142),1.1,.95);p.beton(6.8,-5.6,4.8,3.2,0,(170,166,156),1.0,.95);p.beton(4.6,4.4,8.0,3.2,0,(176,150,120),1.0,.8)
JL=[[(-14,2.8),(-3,2.6),(9.6,2.7),(14,3.4)],[(-3.0,2.6),(-3.1,-1.0),(-2.2,-3.3),(1.0,-3.6),(4.0,-3.9),(9.1,-3.9),(9.6,2.7)]]
for i,P in enumerate(JL):p.aspal(P,.34 if i==0 else .28,i==0,True,3)
p.jalantanah([(-3.0,2.6),(-4.4,.6),(-8.6,1.0),(-10.4,-1.4)],.32,(186,120,76),5)
p.tepi((70,104,48))
# Danau Matano: air bening kehijauan lalu biru tua
pt=p.Z-tepian(p.X);p.lap(p.tex('dirt',2.2,srgb(188,150,112),kon=.7)*(.9+.2*p.n2)[...,None],ss(-.55,-.25,pt+(p.n2-.5)*.25));laut(p,pt,(58,150,150),(14,58,92),False)
# sungai dari waduk ke bendungan lalu danau
waduk=[(10.9,-8.6),(10.5,-7.0),(10.6,-5.9)];d0,_,_=seg(p.X,p.Z,halus(waduk));p.lap(srgb(40,120,126)*(.92+.16*p.n2)[...,None],ss(.95,.8,d0+(p.n3-.5)*.2))
hilir=[(10.6,-5.6),(11.2,-2.6),(11.0,1.0),(11.6,4.6),(11.2,9.4)];d1,_,_=seg(p.X,p.Z,halus(hilir));p.lap(srgb(152,140,112)*np.ones(3),ss(.62,.46,d1));p.lap(srgb(52,128,128)*(.9+.2*p.n2)[...,None],ss(.40,.28,d1))
for x,z,r in((10.9,-8.2,.7),(10.6,-7.1,.75),(10.6,-6.2,.6)):kolam(m,lingkar(x,z,r,26,1.15),.16,0x2b8a90)
# bendungan PLTA: tubuh beton, pelimpah berbuih, rumah turbin, pipa pesat, gardu
m.box(10.6,0,-5.55,2.6,.85,.42,BTN,0xc3bfb4,sub=1.);m.box(10.6,.85,-5.55,2.7,.07,.5,BTN,0xd4d0c6,sub=1.)
for i in range(5):
    x=9.66+i*.47;m.box(x,0,-5.3,.1,.96,.12,BTN,0xb0aca2,sub=0)
    if 0<i<4:m.quad((x-.34,.8,-5.33),(x-.34,.04,-4.75),(x-.12,.04,-4.75),(x-.12,.8,-5.33),CAT,0xe6f4f2)
m.box(9.1,0,-4.55,.8,.55,.6,PLS,0xeef0ea,top=ATP,tcol=0x2f6ea8);m.pipe([(9.35,.7,-5.5),(9.2,.62,-5.0),(9.15,.35,-4.8)],.09,10,CAT,0x6d8b9a,.15);m.pipe([(9.0,.7,-5.5),(8.85,.62,-5.0),(8.85,.35,-4.8)],.09,10,CAT,0x6d8b9a,.15)
gardu(m,7.6,-6.0,0,3);[sutet(m,x,z,2.8,.19) for x,z in((5.4,-6.0),(3.4,-4.6))]
# smelter Sorowako: pengering dan dua tanur putar miring, tungku listrik, konverter, cerobong
for i in range(2):
    z=-1.9+i*1.05;a,b=np.array([-.9,1.02,z]),np.array([3.8,.62,z]);m.pipe([a,b],.22,18,KRT,0xc9a48a)
    for f in(.12,.38,.64,.9):q0=a+(b-a)*f;t=(b-a)/np.linalg.norm(b-a);m.pipe([q0-t*.05,q0+t*.05],.27,18,GAL,0xa9adb0);m.box(q0[0],0,q0[2],.34,q0[1]-.26,.5,BTN,0xb5b0a6,sub=0)
    m.box(-1.3,0,z,.8,1.55,.7,DIN,0xd9dddc,top=ATP,tcol=0x9a4f34)
cerobong(m,-2.0,-.2,5.4,.19);s.asap.append([-2.0,5.5,-.2,.8,1])
m.box(5.2,0,-1.35,1.9,1.9,2.4,DIN,0xdcdfdd,top=ATP,tcol=0x2f6f66);m.box(5.2,1.9,-1.35,1.1,.6,1.7,DIN,0xdcdfdd,top=ATP,tcol=0x2f6f66);m.box(5.2,1.35,-1.35,1.93,.22,2.43,DIN,0x2f6f66,top=False)
for k,z in enumerate((-2.0,-1.35,-.7)):m.cyl(5.2,2.5,z,.06,.06,.55,8,CAT,0x3a3d40,nv=1)
for z in(-1.85,-.85):m.box(6.156,.1,z,.02,.5,.55,CAT,0xffa04a,g=1.6)
cerobong(m,6.6,-2.6,4.6,.16);s.asap.append([6.6,4.7,-2.6,.6,2]);gudang(m,3.0,1.1,1.5,3.6,.9,pi/2,0xdcdfdd,0x2f6f66,.22,.14,2)
for i in range(2):bejana(m,(5.6,.4,.7+i*.6),(6.8,.4,.7+i*.6),.24,CAT,0x8d8f91,2);m.pipe([(6.2,.6,.7+i*.6),(6.2,1.5,.7+i*.6)],.07,8,CAT,0xb3bbc0)
tangkim(m,7.8,-1.6,.4,.7);tangkim(m,7.8,-.4,.4,.7);rakpipa(m,[(-1.8,1.9),(7.6,1.9)],.34,.52,5,.03)
for i in range(3):
    for j in range(5):
        if rg.random()<.12:continue
        x,z=.0+j*.26,.9+i*.28;m.box(x,0,z,.19,.14,.2,CAT,0x6d5a4c,top=CAT,tcol=0x8a7a68,sub=0)  # karung matte
konveyor(m,(-3.6,.2,-.2),(-1.6,1.45,-1.4),.18,.16,1.1,0xe4e7e8,0x2f6f66,s.y)
# stok bijih merah di bawah atap dan terbuka
for x,z,r,hh in((-5.0,-.6,.85,.8),(-6.7,-.7,.7,.62),(-8.2,-.5,.6,.5),(-4.2,.9,.55,.45)):m.cone(x,s.y(x,z)-.04,z,r,hh,22,BTU,0xb4603a,tl=1.6)
# HPAL masih dibangun: fondasi, autoklaf menunggu, tangki belum selesai, rangka, derek (tanpa lampu proses)
for i,isi in enumerate((.6,.3,.12)):rangka_tangki(m,1.6+i*1.5,4.4,.56,1.0,isi)
for i in range(2):
    z=3.7+i*.75
    for x in(6.0,7.2):m.box(x,0,z,.2,.24,.5,BTN,0xb9b6ad,sub=0)
bejana(m,(5.7,.45,3.7),(7.5,.45,3.7),.24,CAT,0xc9ced1,0)
for i in range(5):
    for z in(5.0,5.6):m.box(5.6+i*.5,0,z,.05,.95 if i%2==0 else .6,.05,CAT,0xa9532f,sub=0)
for z in(5.0,5.6):m.beam((5.6,.95,z),(7.6,.95,z),.05,.05,CAT,0xa9532f)
derek(m,8.4,4.6,3.2,2.6,pi,KUNING);derek(m,3.6,5.8,2.4,2.0,.3,0xe06a1d);[orang(m,x,z) for x,z in((1.2,5.4),(3.0,3.6),(4.8,4.0),(6.4,4.4),(8.0,3.8))];s.pasang('forklif',5.0,5.4,2.4,1.3)
# reklamasi: barisan bibit muda
for i in range(9):
    for j in range(6):
        x,z=-12.0+i*.62+.1*(j%2),3.9+j*.52
        if np.hypot(x,z)<13.4 and z<tepian(x)-.6:s.pohon.append([x,s.y(x,z)-.03,z,float(rg.uniform(.34,.5)),int(rg.choice([0,1,2])),float(rg.uniform(-1,1))])
p.lap(p.tex('dirt_aerial_02',3.,srgb(168,104,66),kon=.8)*(.85+.3*p.n2)[...,None],ss(.12,-.12,kotak(p.X,p.Z,-9.3,5.2,5.8,3.3,0,.5))*ss(.05,.14,np.abs(((p.Z-3.9)/.52)%1-.5))*.85)
# Sorowako: kantor, permukiman tepi danau, dermaga kecil
kantor(m,-6.0,4.4,1.5,.7,2,0,0xefece2);[s.pasang('mobil',-6.6+i*.34,5.4,pi/2,.9,int([0xf4f2ec,0x2f6f66,0xf4f2ec,MERAH][i])) for i in range(4)]
m.box(-1.6,.02,tepian(-1.6)+.6,.3,.07,1.7,KYU,0xa9845a,sub=.4);[m.box(-1.6+a,-.3,tepian(-1.6)+b,.05,.38,.05,KYU,0x7a5c3c,sub=0) for a in(-.13,.13) for b in(.3,.9,1.4)]
for x,z,r in((-.9,tepian(-.9)+1.5,.3),(2.6,tepian(2.6)+2.0,1.9)):m.box(x,-.02,z,.62,.1,.2,CAT,0xf4f4ef,ry=r,sub=0);m.box(x-.06,.08,z,.2,.11,.15,CAT,0x2f6ea8,ry=r,sub=0)
# jembatan di atas sungai
m.box(11.4,0,3.0,1.25,.07,.66,BTN,0xbab6ac,ry=-.16,sub=.6);m.rail([(10.8,.07,2.58),(12.0,.07,2.78)],.11,.006,0xe0e3e4,.3);m.rail([(10.75,.07,3.22),(11.95,.07,3.42)],.11,.006,0xe0e3e4,.3)
# alat tambang
for x,z,r,k in((-4.2,-6.2,.6,.62),(-9.0,-3.6,2.0,.62),(-2.2,-7.4,2.6,.6),(-7.4,-8.4,.2,.56)):s.pasang('exca',x,z,r,k,0xf0b41c)
for x,z,r in((-3.4,-6.6,1.2),(-8.0,-3.4,.4),(-1.6,-6.4,.2)):s.pasang('trukl',x,z,r,.6,0xf2f2ec)
for x,z,r in((-5.6,-2.2,.3),(-4.6,-8.2,1.)):s.pasang('dozer',x,z,r,.85)
s.gerak.append(dict(o='trukl',p=drone(Q[::-1],s),n=8,v=.45,k=.58,c=0xf2f2ec,w=.12));s.gerak.append(dict(o='lori',p=[[-13.6,.04,2.8],[-3,.04,2.6],[9.6,.04,2.7],[13.6,.04,3.4]],n=5,v=.6,k=.8,c=[0xd8d2c4,0x2f6f66,0xc8412f],w=.13));s.gerak.append(dict(o='mobil',p=[[-3.0,.04,2.3],[-3.1,.04,-1.0],[-2.2,.04,-3.3],[4.0,.04,-3.9],[9.1,.04,-3.9],[9.6,.04,2.4]],n=3,v=.6,k=.86,c=[0xf4f2ec,MERAH,0x2f6f66],w=.11))
papan_nama(s,-.2,6.2,0,2.9)
[s.tiang(x,z,.95,.9,4.6) for x,z in((-6.2,2.0),(-1.6,3.4),(2.8,3.4),(7.2,3.4),(-3.9,-2.6),(1.2,-4.2),(5.4,-4.4),(9.0,-3.0),(8.8,1.4),(-4.4,5.6),(2.2,7.0))];s.lampu+=[[5.2,2.8,.3,1.2,4.6],[1.4,2.0,.6,1.0,4.0],[-6.0,2.6,-5.2,1.3,6]]
jj=jauh_jalan(JL,.9);basah=lambda x,z:z>tepian(x)-.6 or seg(np.float64(x),np.float64(z),halus(hilir))[0]<.75 or seg(np.float64(x),np.float64(z),halus(waduk))[0]<1.05
def pakai(x,z):return basah(x,z) or kt(x,z,2.6,-.6,11.0,6.2) or kt(x,z,6.8,-5.6,5.8,4.0) or kt(x,z,4.6,4.4,8.8,4.0) or kt(x,z,-9.3,5.3,6.4,3.8) or kt(x,z,-6.0,4.6,2.6,2.6) or kt(x,z,-.2,6.4,3.6,1.5) or kt(x,z,-6.0,-.2,5.8,2.8)
kampung(s,22,lambda x,z:jj(x,z) and not pakai(x,z) and z>3.4,rg,x0=-5.4,x1=.6,z0=3.6,z1=7.2)
jh=jauh_jalan(JL,.6)
hutan(s,430,lambda x,z:jh(x,z) and not pakai(x,z) and kotak(np.float64(x),np.float64(z),-4.6,-4.6,11.4,8.6,.3,1.4)>.35,rg,(.7,1.35),(0,1,2,3,0,1,6),.55,.99,.55)
s.ekspor(6.2)
