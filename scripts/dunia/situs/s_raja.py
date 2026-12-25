# RAJA: infrastruktur gas dan pipa. Stasiun kompresor, tangki bola LPG, pipa besar (termasuk pipa minyak Rokan), meter gas, pengisian CNG.
from situs import *
s=Situs('RAJA',10,113);X,Z=s.gx,s.gz;p=s.p;m=s.m
p.dasar(p.tex('dirt_aerial_03',5.,srgb(156,142,116),kon=.8)*(.82+.36*p.n1)[...,None]);p.rumput(ss(.44,.58,p.n1*.6+p.n2*.4)*.95,(106,116,60))
kr=p.tex('gravel_floor_02',1.8,srgb(166,160,148),kon=1.)*(.82+.32*p.n1)[...,None];p.lap(kr,ss(.12,-.12,kotak(p.X,p.Z,-.4,-1.6,17.4,9.0,0,.5)+(p.n3-.5)*.12))
for a in((-4.6,-4.2,6.0,2.6),(4.7,-3.7,6.6,3.8),(-5.4,.4,5.0,2.4),(4.4,1.2,5.4,1.8)):p.beton(*a,0,(170,167,160),1.,.95)
p.aspal([(-9.8,3.6),(9.8,3.6)],.28,True,True,0);p.aspal([(.2,3.6),(.2,-6.2)],.22,False,True,0);p.aspal([(-8.8,-2.0),(8.8,-2.0)],.18,False,True,0)
# koridor pipa: tanah galian yang ditimbun kembali
for z,w in((5.55,.62),):p.lap(p.tex('dirt_aerial_02',3.,srgb(170,144,108),kon=.8)*(.85+.3*p.n2)[...,None],ss(w+.18,w-.1,np.abs(p.Z-z)+(p.n2-.5)*.4)*.85)
p.tepi()
# tangki bola LPG
for x,z,r in((3.1,-4.0,.92),(5.3,-4.0,.92),(7.3,-3.6,.82)):
    y=r+.42;m.dome(x,y,z,r,r,26,7,CAT,0xf2f2ec,True);m.cyl(x,y-.05,z,r+.012,r+.012,.10,26,CAT,0x2f8f6f,False,nv=1)
    for i in range(8):a=i/8*2*pi;m.cyl(x+cos(a)*r*.97,0,z+sin(a)*r*.97,.045,.045,y,7,CAT,0xe4e4de,False,nv=2);a2=(i+1)/8*2*pi;m.rod((x+cos(a)*r*.97,.15,z+sin(a)*r*.97),(x+cos(a2)*r*.97,y*.8,z+sin(a2)*r*.97),.012,CAT,0xb9bdbf,3)
    m.tangga((x+r+.35,0,z+.55),(x+.10,y+r*.92,z+.30),.10,0xe0b020);m.cyl(x,y+r-.02,z,.16,.16,.06,10,GRT,0x8d959b,nv=1);m.rail([(x-.18,y+r+.03,z-.18),(x+.18,y+r+.03,z-.18),(x+.18,y+r+.03,z+.18)],.10,.005,0xe0b020,.12)
# rumah kompresor: tiga unit dengan cerobong, saringan udara, dan pendingin kipas
for i in range(3):
    x=-6.6+i*2.0;gudang(m,x,-4.2,1.25,1.7,.78,0,0xe6eae8,0x2f8f6f,.26,.12,1);cerbong2(m,x+.42,-5.35,1.9,.11);m.box(x-.35,.72,-5.3,.42,.42,.36,LVR,0xc9ced1);[m.box(x-.35+a,0,-5.3,.04,.72,.04,CAT,0x7d868c,sub=0) for a in(-.16,.16)];s.asap.append([x+.42,2.0,-5.35,.22,2])
for i in range(3):
    x=-6.6+i*2.0;z=-2.75;m.box(x,.42,z,1.5,.20,.62,LVR,0xc4cacc,top=CAT,tcol=0xb4babd,bot=True);[m.cyl(x-.48+k*.48,.62,z,.21,.21,.07,16,CAT,0xe0e3e4,False,nv=1) for k in range(3)];[m.cyl(x-.48+k*.48,.63,z,.19,.19,.01,14,GRT,0x24282b,nv=1) for k in range(3)];[m.box(x+a,0,z+b,.045,.42,.045,CAT,0x7d868c,sub=0) for a in(-.7,0,.7) for b in(-.27,.27)];m.pipe([(x-.55,.16,-3.25),(x-.55,.16,-2.3),(x-.55,.32,-2.3)],.055,8,CAT,0xf0c030,.08)
# saringan/pemisah tegak dan mendatar
for i in range(4):x=-7.2+i*.72;m.cyl(x,.18,.75,.17,.17,.86,16,CAT,0xeceeee,False);m.dome(x,1.04,.75,.17,.10,16,4,CAT,0xeceeee);m.cyl(x,0,.75,.20,.17,.18,16,CAT,0x8d959b,False,nv=1);m.pipe([(x,.45,.75),(x,.45,1.25),(x,.14,1.25)],.05,8,CAT,0xf0c030,.08)
for i in range(3):bejana(m,(-4.0,.42,-.25+i*.55),(-2.6,.42,-.25+i*.55),.18,CAT,0xeceeee,2)
rakpipa(m,[(-8.6,-1.35),(8.6,-1.35)],.46,.66,7,.040,(0xf0c030,0xc9ced1,0xd9dcdd,0xf0c030,0x8fa3b0,0x3f7f5f));rakpipa(m,[(-1.5,-1.35),(-1.5,2.6)],.40,.52,5,.036,(0xf0c030,0xc9ced1,0x3f7f5f),0,1)
# manifold meter gas: pipa kuning sejajar berkatup
for i in range(6):
    z=.72+i*.20;m.pipe([(2.2,.05,z),(2.2,.24,z),(6.4,.24,z),(6.4,.05,z)],.058,9,CAT,0xf0c030,.12)
    for x in(3.2,5.2):m.cyl(x,.17,z,.085,.085,.14,10,CAT,0x2f6ea8,nv=1);m.cyl(x,.31,z,.012,.012,.10,5,GAL,0x9aa1a5,nv=1);m.push(x,.41,z);m.cyl(0,0,0,.07,.07,.015,12,CAT,0xc8412f,nv=1);m.pop()
    m.box(4.2,.19,z,.26,.11,.11,CAT,0x8fa3b0,sub=0)
m.pipe([(2.05,.16,.5),(2.05,.16,1.95)],.10,12,CAT,0xf0c030);m.pipe([(6.55,.16,.5),(6.55,.16,1.95)],.10,12,CAT,0xf0c030)
# jaringan pipa besar di depan: tersingkap, dengan stasiun katup
for z,r,c,y in((5.30,.17,0xe9e9e2,.24),(5.82,.14,0xf0c030,.21)):
    m.pipe([(-9.7,y,z),(-3.4,y,z),(-3.4+.0,y,z),(9.7,y,z)],r,16,CAT,c)
    for i in range(18):x=-9.3+i*1.09;m.box(x,0,z,.16,y-r+.02,r*2.6,BTN,0xb3b0a8,sub=0);m.pipe([(x+.5,y,z),(x+.56,y,z)],r+.018,16,GAL,0x9aa1a5)
for x in(-4.2,.9,4.6):
    m.cyl(x,.10,5.30,.26,.26,.32,14,CAT,0x2f6ea8);m.cyl(x,.42,5.30,.05,.05,.30,8,CAT,0x2f6ea8,nv=1);m.push(x,.74,5.30,0,1,pi/2);m.cyl(0,-.02,0,.17,.17,.04,16,CAT,0xc8412f,nv=1);m.pop();m.cyl(x+.4,.10,5.82,.21,.21,.26,12,CAT,0x2f6ea8);m.cyl(x+.4,.36,5.82,.04,.04,.22,8,CAT,0xc8412f,nv=1)
for x in(-8,-5,-2,2.4,6,9):m.box(x,0,6.45,.05,.42,.05,CAT,0xf0c030,sub=0);m.box(x,.34,6.45,.20,.14,.03,CAT,0xf0c030,sub=0)
# stasiun induk CNG: kanopi, tabung bertumpuk, truk
m.box(-5.6,.92,8.0,2.6,.10,1.3,CAT,0xeef0ef,bot=True);m.box(-5.6,.90,8.0,2.64,.13,1.34,CAT,0x2f8f6f,top=False);[m.cyl(-5.6+a,0,8.0+b,.05,.05,.92,8,CAT,0xe4e4de,False,nv=2) for a in(-1.05,1.05) for b in(-.42,.42)];[m.box(-6.2+i*1.2,0,8.0,.26,.42,.18,CAT,0xeef0ef) for i in range(2)]
for i,(x,z) in enumerate(((-6.0,7.45),(-4.4,8.55))):
    s.pasang('tangki',x,z,[0,pi][i],.86)
for i in range(4):
    for j in range(3):m.pipe([(-3.3,.14+j*.17,7.55+i*.17),(-2.2,.14+j*.17,7.55+i*.17)],.075,10,CAT,0xdfe3e4)
m.box(-2.75,.02,7.8,1.2,.05,.8,CAT,0x55585c)
# tangki minyak, kantor, suar kecil
tangkim(m,5.2,8.0,.92,.80,0xf0efe8,pita=0x2f8f6f);tangkim(m,7.35,7.65,.78,.74,0xf0efe8,pita=0x2f8f6f);kantor(m,1.6,7.7,1.7,.7,2,0,0xf0eee6);[s.pasang('mobil',.9+i*.33,8.7,pi/2,.9,[0xffffff,0x2f8f6f,0xffffff,0x9aa1a7][i]) for i in range(4)]
m.lattice(8.4,0,-5.3,.16,.09,3.0,8,.010,CAT,None,(0xc8412f,0xf0efe9,0xc8412f,0xf0efe9));m.pipe([(8.4,0,-5.3),(8.4,3.25,-5.3)],.05,8,GAL,0x9aa1a5);s.api.append([8.4,3.25,-5.3,.75]);s.lampu.append([8.4,3.5,-5.3,1.6,7])
s.gerak+=[dict(o='tangki',p=[[-9.6,.05,3.6],[9.6,.05,3.6]],n=4,v=.55,k=.84,w=.13),dict(o='mobil',p=[[-9.6,.05,3.6],[9.6,.05,3.6]],n=3,v=.8,k=.9,c=[0xffffff,0xc8412f,0x9aa1a7],w=.13)]
papan_nama(s,-.2,9.2,0,2.4);[s.tiang(x,z,.9,.8,4.2) for x,z in((-8.6,-5.8),(-4.6,-5.9),(-.8,-5.4),(2.0,-5.6),(6.4,-5.4),(-8.6,-.3),(-.7,.9),(1.5,2.4),(7.4,2.4),(-7.6,3.0),(-3.6,3.0),(4.0,3.0),(-3.8,8.6),(6.3,6.9),(3.2,8.7))]
pagar(m,[(-9.0,-6.0),(9.0,-6.0)]);pohon_acak(s,52,.62,1.0,[lambda x,z:kotak(x,z,-.4,-1.6,18.4,10.4)<0,lambda x,z:abs(z-3.6)<.75,lambda x,z:4.7<z<6.7,lambda x,z:kotak(x,z,-1,8.0,13,2.6)<0,lambda x,z:kotak(x,z,6.3,7.9,4.4,2.4)<0],17,(.8,1.4))
s.ekspor(4.0)
