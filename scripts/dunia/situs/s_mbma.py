# MBMA: tambang nikel laterit SCM, stok bijih merah bertutup terpal, RKEF (tanur putar, tungku), HPAL dan pabrik asam.
from situs import *
s=Situs('MBMA',10,97);X,Z=s.gx,s.gz;p=s.p;m=s.m
def H(X,Z):
    # bukit laterit dikupas berjenjang mengikuti kontur
    b=2.7*np.exp(-((X+5.2)/4.6)**2-((Z+6.2)/3.6)**2)+2.2*np.exp(-((X-1.6)/4.4)**2-((Z+7.8)/2.9)**2)+(fbm(X*.5,Z*.5,3)-.5)*.35;b=np.maximum(0,b-.18);l=b/.30;f=l-np.floor(l);return (np.floor(l)+ss(.55,1.,f))*.30
s.tinggi(H);R1=[(1.6,0,-1.6),(.2,.0,-2.8),(-1.8,.55,-3.6),(-4.2,1.05,-3.9),(-6.4,1.35,-5.0),(-5.6,1.9,-6.4)];s.H,_,Q=jalur(X,Z,s.H,R1,.30,.22);h,sl=besar(s)
T_=np.maximum(np.maximum(tumpuk(X,Z,-8.2,.3,-4.4,.0,.85,.80),tumpuk(X,Z,-8.0,2.3,-4.6,2.2,.80,.72)),tumpuk(X,Z,-3.2,-.6,-1.4,-.8,.7,.6));s.H=np.where(T_>.0,np.maximum(s.H,T_),s.H)
lt=p.tex('red_mud_stones',4.,srgb(168,86,48),kon=.8)*(.74+.5*p.n1)[...,None];p.dasar(lt);p.lap(p.tex('dirt_aerial_02',4.4,srgb(186,112,64),kon=.8)*(.8+.4*p.n2)[...,None],ss(.48,.62,p.n1)*.7);p.lap(p.tex('red_laterite_soil_stones',2.2,srgb(128,58,34),kon=1.)*(.7+.55*p.n2)[...,None],ss(.35,.9,sl)*.85);p.rumput(ss(.56,.66,p.n1*.55+p.n2*.45)*ss(.6,.2,h)*.75,(104,108,54));p.kali(1-.30*ss(.45,.8,vn(p.X*6,p.Z*1.2)),ss(.4,1.,sl))
p.jalantanah([(a[0],a[1]) for a in Q],.28,(190,122,76),5,.9,0,.74);p.jalantanah([(1.6,-1.6),(-1.6,1.0),(-5,1.2),(-9.6,1.1)],.40,(190,122,76),7,.95,3,.74);p.jalantanah([(-1.6,1.0),(-.6,2.6),(.4,3.4)],.34,(190,122,76),5)
p.beton(3.7,.6,11.4,5.0,0,(168,156,142),1.1,.95);p.beton(4.4,6.1,10.2,3.7,0,(166,158,146),1.1,.95);p.aspal([(-9.8,9.2),(9.8,9.2)],.24,True,True,0);p.aspal([(-9.8,3.7),(9.8,3.7)],.25,False,True,0);p.tepi((116,108,58))
# RKEF: dua tanur putar miring + pengering, rumah tungku, cerobong
for i in range(2):
    z=-.6+i*1.05;a,b=np.array([-.3,1.02,z]),np.array([4.6,.62,z]);m.pipe([a,b],.20,18,KRT,0xc9a48a)
    for f in(.12,.38,.64,.9):q0=a+(b-a)*f;t=(b-a)/np.linalg.norm(b-a);m.pipe([q0-t*.05,q0+t*.05],.25,18,GAL,0xa9adb0);m.box(q0[0],0,q0[2],.34,q0[1]-.24,.5,BTN,0xb5b0a6,sub=0)
    m.box(-.7,0,z,.8,1.55,.7,DIN,0xd9dddc,top=ATP,tcol=0x9a4f34);m.pipe([(-.7,1.5,z-.0),(-.7,2.0,z),(-1.35,2.0,z),(-1.35,.9,z)],.12,10,CAT,0xb3bbc0,.15);m.box(-1.45,.35,z,.5,.75,.6,CAT,0xb9c0c4);[m.box(-1.45+u,0,z+v,.04,.35,.04,CAT,0x7d868c,sub=0) for u in(-.2,.2) for v in(-.22,.22)]
cerobong(m,-2.15,-.05,5.0,.17);s.asap.append([-2.15,5.1,-.05,.7,1])
m.box(5.7,0,-.05,1.7,1.75,2.5,DIN,0xdcdfdd,top=ATP,tcol=0x9a4f34);m.box(5.7,1.75,-.05,.9,.55,1.8,DIN,0xdcdfdd,top=ATP,tcol=0x9a4f34);m.box(5.7,1.25,-.05,1.73,.22,2.53,DIN,0x9a4f34,top=False);cerobong(m,7.0,-1.3,4.2,.15);s.asap.append([7.0,4.3,-1.3,.55,2]);m.box(6.555,.1,-.5,.02,.5,.5,CAT,0xffa04a,g=1.6);m.box(6.555,.1,.4,.02,.5,.5,CAT,0xffa04a,g=1.6)
gudang(m,8.05,.4,1.5,3.0,.95,0,0xdcdfdd,0x9a4f34,.22,.14,2);konveyor(m,(-3.4,.15,.9),(-1.05,1.45,.35),.18,.16,1.1,0xe4e7e8,0x9a4f34,s.y);tangkim(m,3.4,2.45,.40,.62);tangkim(m,4.4,2.45,.40,.62);[silo(m,1.2+i*.62,2.4,.24,.95,0,0xe0ddd5,.35,.35,14,CAT) for i in range(3)]
# HPAL: autoklaf, menara penetral, deret pengental, pabrik asam dan belerang
for i in range(3):bejana(m,(.4,.52,5.15+i*.62),(2.5,.52,5.15+i*.62),.21,CAT,0xd6d9da,3)
rakpipa(m,[(-.4,4.65),(8.8,4.65)],.42,.62,6,.032)
for i in range(5):x=3.55+i*1.18;m.cyl(x,0,5.6,.50,.50,.42,26,BTN,0xb9b2a6,False);kolam(m,lingkar(x,5.6,.46,26),.38,[0xb06a3a,0xa87a48,0x8f8a5a,0x6f8f6c,0x5f9a86][i]);m.beam((x-.5,.50,5.6),(x+.5,.50,5.6),.07,.05,GRT,0x9aa1a5);m.cyl(x,.36,5.6,.05,.05,.24,8,CAT,0x3f6f8f)
for i,(x,r,hh) in enumerate(((4.0,.28,1.7),(4.75,.26,2.1),(5.45,.30,1.5))):m.cyl(x,0,7.1,r,r,hh,18,CAT,0xe6e9ea,False);m.dome(x,hh,7.1,r,.1,18,4,CAT,0xe6e9ea);[m.cyl(x,hh*f,7.1,r+.05,r+.05,.02,18,GRT,0x8d959b,nv=1) for f in(.45,.8)]
m.pipe([(4.0,1.8,7.1),(4.0,2.3,7.1),(4.75,2.3,7.1)],.06,8,GAL,0xc9ced1,.1);cerbong2(m,6.1,7.1,2.9,.08);m.cone(7.6,0,7.0,.80,.62,22,PLS,0xe6cc3a,tl=1.5);m.box(7.6,0,6.1,1.7,.5,.05,BTN,0xb5b0a6);[tangkim(m,1.0+i*.78,7.3,.32,.5,0xe8e6df) for i in range(3)]
kantor(m,-5.6,6.4,1.7,.7,2,0,0xefece2);[s.pasang('mobil',-6.4+i*.33,7.4,pi/2,.9,[0xffffff,0xffffff,0x9aa1a7,0xc8412f][i]) for i in range(4)];kolam(m,lingkar(-7.9,6.2,.8,24,1.2),.03,0xb0713e);kolam(m,lingkar(-8.3,8.0,.55,24,1.2),.03,0x9a7a4a)
for x,z,r,k in((-3.2,-5.4,.6,.62),(-7.2,-3.4,2.0,.62),(2.4,-5.6,2.6,.62),(-3.6,1.0,2.6,.56)):s.pasang('exca',x,z,r,k,0xf0b41c)
for x,z,r in((-2.6,-5.9,1.2),(3.0,-5.2,.4),(-3.0,1.35,.2)):s.pasang('trukl',x,z,r,.60,0xf2f2ec)
for x,z,r in((-6.2,-.2,.3),(-5.2,-5.6,1.),(1.0,-6.6,2.)):s.pasang('dozer',x,z,r,.85)
s.gerak.append(dict(o='trukl',p=drone(Q[::-1]+[np.array([-1.0,.7,0]),np.array([-4.8,1.2,0]),np.array([-9.0,1.1,0])],s),n=8,v=.5,k=.6,c=0xf2f2ec,w=.13));s.gerak.append(dict(o='lori',p=[[-9.6,.05,9.2],[9.6,.05,9.2]],n=4,v=.6,k=.8,c=[0xd8d2c4,0x2f6ea8,0xc8412f],w=.11))
papan_nama(s,-2.6,7.7);[s.tiang(x,z,.95,.8,4.2) for x,z in((-3.8,3.3),(-.8,4.1),(2.8,3.2),(6.4,3.2),(9.0,3.2),(-.2,8.4),(3.2,8.4),(6.4,8.4),(-6.8,4.4),(-8.8,-.6),(2.0,-2.6),(8.9,-1.6))];s.lampu+=[[5.7,2.6,1.6,.9,4],[-5.4,3.4,-5.6,1.4,6]]
pohon_acak(s,44,.80,1.0,[lambda x,z:s.y(x,z)>.15,lambda x,z:kotak(x,z,3.6,1.6,13,8.6)<0,lambda x,z:kotak(x,z,4.4,6.4,11,5)<0,lambda x,z:kotak(x,z,-6.2,1.4,6,4.4)<0,lambda x,z:kotak(x,z,-5,7.4,8,3)<0,lambda x,z:abs(z-3.7)<.7 or z>8.8],15,(.8,1.4))
s.ekspor(5.6)
