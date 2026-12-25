# DOID (BUMA): pengupasan tanah penutup skala besar. Pit dalam, armada ekskavator dan truk, timbunan, bengkel, kolam endap.
from situs import *
s=Situs('DOID',10,37);X,Z=s.gx,s.gz;p=s.p;m=s.m
D=lambda x,z:radial(x,z,1.5,-1.6,7.0,5.4,.7,.07);n=8;hb=.40
def H(X,Z):
    h=jenjang(D(X,Z),hb,.55,n,.36);t=np.maximum(tumpuk(X,Z,-7.8,-5.6,-8.2,1.6,2.0,1.9),0);t=np.floor(t/.45+.25)*.45*.55+t*.45;return np.where(h<-.01,h,h+t*ss(.2,1.2,-D(X,Z)))
s.tinggi(H);R1=spiral(1.5,-1.6,7.0,5.4,0,-n*hb,2.25,.86,1.0,.33);R1=[(-3.9,0,4.4)]+R1;s.H,_,Q=jalur(X,Z,s.H,R1,.40,.26);R2=[(8.2,0,2.2),(6.6,-.25,1.9),(4.6,-.95,1.7),(2.8,-1.55,1.4),(1.5,-2.0,1.0)];s.H,_,Q2=jalur(X,Z,s.H,R2,.36,.24)
h,sl=besar(s);d=D(p.X,p.Z)
p.dasar(p.tex('dirt_aerial_03',5.,srgb(166,140,106),kon=.9)*(.80+.40*p.n1)[...,None]);p.rumput(ss(.52,.64,p.n1*.6+p.n2*.4)*ss(.3,1.4,-d)*.85)
hit_=p.tex('gravel_stones',1.9,srgb(25,24,25),kon=1.1)*(.65+.8*p.n2)[...,None];catpit(s,d,h,sl,(178,152,116),(170,136,94),[(-2.02,.09,(30,29,30)),(-2.62,.13,(24,23,24))],hit_)
tb=ss(.25,.6,tumpuk(p.X,p.Z,-7.8,-5.6,-8.2,1.6,2.0,1.9));p.lap(p.tex('dirt_aerial_02',4.,srgb(172,142,104),kon=.9)*(.8+.4*p.n2)[...,None],tb*.9)
for Qi,w in((Q,.38),(Q2,.34)):p.jalantanah([(q[0],q[1]) for q in Qi],w,(168,144,112),7,.92,0)
p.jalantanah([(-3.9,4.4),(-1,5.2),(4,4.7),(8.2,2.2),(9.6,.8)],.52,(170,146,114),9);p.jalantanah([(-3.9,4.4),(-6.0,3.2),(-7.2,.4),(-7.6,-3)],.44,(170,146,114),7);p.jalantanah([(-1,5.2),(.6,7.4),(.8,9.8)],.36,(164,142,112),5)
p.beton(-5.2,7.0,5.2,2.8,.0,(154,148,138),1.,.92);p.beton(5.4,7.2,5.0,2.6,.0,(160,140,112),0,.0);p.lap(p.tex('dirt_aerial_03',3.,srgb(172,150,120),kon=.8),ss(.2,-.2,kotak(p.X,p.Z,5.2,7.0,5.4,2.6,0,.4))*.9);p.tepi()
# armada menggali
for x,z,r,k in((-1.6,-4.4,.4,1.0),(4.6,-4.6,2.6,1.0),(6.0,-1.2,2.0,.9),(1.2,-2.4,-.6,.86),(-2.2,-.6,3.6,.86)):s.pasang('exca',x,z,r,k,0xf0b41c if (x*7)%2<1 else 0xd9622b)
for x,z,r in((-.6,-4.9,.9),(3.7,-4.9,3.0),(5.3,-.6,1.2),(2.3,-2.3,.4),(-1.4,.0,2.6),(5.0,-1.9,4.0)):s.pasang('trukt',x,z,r,.80,0xf0b41c)
for x,z,r in((-3.2,-3.4,.6),(3.0,-3.6,2.),(-7.8,-2.6,1.2),(-7.9,.2,.4),(6.8,.8,.3)):s.pasang('dozer',x,z,r,1.0)
Lk=drone(Q[::-1]+[np.array([-6.0,3.2,0]),np.array([-7.0,.8,0]),np.array([-7.5,-1.6,0])],s);s.gerak.append(dict(o='trukt',p=Lk,n=11,v=.55,k=.80,c=0xf0b41c,w=.17));s.gerak.append(dict(o='trukb',p=drone(Q2[::-1]+[np.array([9.4,1.0,0])],s),n=3,v=.5,k=.72,c=0xf0b41c,w=.15))
# bengkel alat berat, barisan unit siap, tangki solar, kantor
gudang(m,-6.0,6.7,1.8,2.6,1.05,pi/2,0xe9ebe6,0x2f6f9f,.24,.14,2);gudang(m,-3.75,6.5,1.2,1.4,.8,pi/2,0xe9ebe6,0x2f6f9f,.24,0,1);kantor(m,-6.6,8.2,1.7,.6,2,0,0xefece2)
for i in range(6):s.pasang('truk0',3.1+i*.86,6.75,pi/2,.80,0xf0b41c)
for i in range(3):s.pasang('exca',3.4+i*1.6,7.85,.2+i*.1,.70,[0xf0b41c,0xd9622b,0xf0b41c][i])
for i in range(3):tangkim(m,-2.55,7.6+i*.0-.0+i*.62-.6,.25,.46,pita=0xc8412f)
for x,z,c in((-4.9,8.2,0xffffff),(-4.5,8.2,0xffffff),(-4.1,8.2,0xc8412f)):s.pasang('mobil',x,z,pi/2,1.,c)
s.pasang('tangki',-1.6,5.05,.2,.8);s.pasang('bis',-3.4,8.1,0,.7,0xe9e6de)
# kolam endap
for x,z,r,c in((7.6,4.6,.95,0x9a8a5c),(8.7,3.1,.6,0x7f9a7c)):kolam(m,lingkar(x,z,r,24,1.25),.03,c)
papan_nama(s,2.9,9.0);[s.tiang(x,z,1.0,.9,4.6) for x,z in((-3.4,4.9),(0,5.9),(4.2,5.4),(7.2,3.2),(-6.6,2.2),(-7.4,5.4),(-3.0,8.6),(2.4,6.2),(8.2,7.2),(-5.6,-7.2))];s.lampu+=[[-1.6,-2.0,-3.8,1.2,5],[4.6,-2.0,-4.0,1.2,5],[1.4,-2.2,-1.6,1.2,5],[5.6,-1.,-.6,.9,4]]
pohon_acak(s,58,.80,1.0,[lambda x,z:D(np.float64(x),np.float64(z))>-1.2,lambda x,z:kotak(x,z,-5.2,7,5.6,3.4)<0,lambda x,z:kotak(x,z,5.2,7.0,6.4,5.0)<0,lambda x,z:kotak(x,z,-7.9,-2,4.4,9.)<0,lambda x,z:kotak(x,z,8,4,3.4,4)<0],8)
s.ekspor(5.0)
