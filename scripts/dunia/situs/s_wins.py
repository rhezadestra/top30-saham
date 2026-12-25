# WINS (Wintermar): pangkalan logistik lepas pantai. Dermaga, lapangan pipa dan peti kemas, gudang; kapalnya dipasang aplikasi di laut.
from situs import *
s=Situs('WINS',13,191,K=2);p=s.p;m=s.m;rg=np.random.default_rng(5)
p.dasar(p.tex('leafy_grass',2.4,srgb(108,116,62),kon=.9)*(.74+.5*p.n1)[...,None]);p.beton(1.6,.8,18.4,13.2,0,(164,161,153),1.4,.96);p.aspal([(-13.4,2.0),(-7.6,2.0),(9.8,2.0)],.34,True,True,0);p.aspal([(-7.4,-5.8),(-7.4,7.4)],.26,False,True,0);p.aspal([(3.4,-5.6),(3.4,7.2)],.26,False,False,0);p.noda(5.8,-1,1.4,.35);p.noda(-3,4.6,1.2,.35);p.tepi((112,114,62))
# dermaga di atas tiang pancang, menjorok ke laut
m.box(14.0,-.34,.6,7.4,.36,13.0,BTN,0xb9b5aa,sub=2.);m.box(17.72,-.42,.6,.12,.46,13.0,BTN,0x8f8b80,sub=2.)
for x in(12.4,14.4,16.4,17.4):
    for z in np.arange(-5.4,6.7,1.5):m.cyl(x,-5.2,z,.16,.16,4.9,8,BTN,0x8b867a,False,nv=2)
for z in np.arange(-5.2,6.6,1.18):m.box(17.86,-.62,z,.16,.62,.34,GRT,0x232426,sub=0);m.cyl(17.4,.02,z+.5,.07,.10,.16,10,CAT,0xe0b020,nv=1)
for x in(14.7,16.9):m.beam((x,.035,-5.6),(x,.035,6.8),.05,.03,GAL,0x7d7466)
for z in(-3.4,2.6):s.pasang('rtg',15.8,z,pi/2,1.05,0xffffff,.02)
# lapangan peti kemas
C=[0x2f6ea8,0xc8412f,0xe9e6de,0x3f8f5f,0xd9702a,0x7a8791,0x8a3a30,0x24405c,0xe0a322]
for bx,bz,nx,nz in((-1.6,-3.4,7,4),(6.0,-3.4,5,4),(6.2,5.2,5,3)):
    for i in range(nx):
        for j in range(nz):
            h=int(rg.integers(1,5))
            for k in range(h):
                if rg.random()<.03:break
                s.pasang('kont40',bx-nx*.53+.53+i*1.06,bz-nz*.13+j*.25,0,1.,int(rg.choice(C)),k*.24)
# lapangan pipa pengeboran
for q in range(4):
    x0=-4.8+q*1.95
    for k in(-.6,.6):m.box(x0+k,0,5.0,.06,.62,1.5,CAT,0x7d868c,sub=0)
    for r_ in range(4):
        for i in range(9):m.pipe([(x0-.85,.10+r_*.115,4.4+i*.145),(x0+.85,.10+r_*.115,4.4+i*.145)],.054,6,GAL,[0x9a7a5c,0x8d9599,0xb0a08a,0x7a6a58][q])
gudang(m,-4.6,-.4,2.2,4.2,1.05,pi/2,0xe9ebe6,0x2f6ea8,.24,.14,3);gudang(m,.6,.25,1.5,2.6,.85,pi/2,0xe9ebe6,0x2f6ea8,.24,.12,2);kantor(m,-9.6,-1.6,2.2,.9,3,0,0xf0eee6);[tangkim(m,-9.9+i*1.05,-4.4,.44,.72,pita=0x2f6ea8) for i in range(3)];kantor(m,-9.8,5.2,1.8,.8,2,0,0xefece2)
for i in range(6):s.pasang('mobil',-10.6+i*.34,.2,pi/2,.95,[0xffffff,0x9aa1a7,0xc8412f,0xffffff,0x24282d,0xffffff][i])
m.lattice(10.2,.02,5.9,.42,.30,3.2,7,.022,CAT,0xe0a322);m.truss((10.2,3.1,5.9),(14.6,4.9,5.0),.24,.26,14,.014,CAT,0xe0a322);m.box(10.2,0,5.9,1.3,.42,1.1,CAT,0xe0a322);m.rod((14.6,4.9,5.0),(14.6,1.0,5.0),.010,GAL,0x33363a,3)
for x,z,r in((9.4,-.6,.2),(8.6,.3,3.3),(1.4,3.1,1.2)):s.pasang('forklif',x,z,r,1.5)
s.gerak+=[dict(o='lori',p=[[-13.2,.05,2.0],[9.6,.05,2.0]],n=5,v=.6,k=.9,c=C[:5],w=.16),dict(o='lori',p=[[3.4,.05,-5.4],[3.4,.05,7.0]],n=2,v=.5,k=.9,c=C[2:5],w=.12)]
papan_nama(s,-9.9,8.2,0,2.6);[s.tiang(x,z,1.5,1.4,7.) for x,z in((-6.4,-5.0),(-1.6,2.8),(4.2,-5.4),(4.2,6.8),(9.8,-1.6),(-10.8,2.8),(-6.6,6.8))];s.lampu+=[[15.8,3.6,-3.4,2.2,8],[15.8,3.6,2.6,2.2,8]]
pohon_acak(s,40,.70,1.0,[lambda x,z:kotak(x,z,1.6,.8,19.6,14.4)<0,lambda x,z:abs(z-2)<.8,lambda x,z:kotak(x,z,-9.6,-.5,3.4,10)<0,lambda x,z:x>8,lambda x,z:-11.8<x<-8 and z>7],23,(1.0,1.8));s.ekspor(5.6)
