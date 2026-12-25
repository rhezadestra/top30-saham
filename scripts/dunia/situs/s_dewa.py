# DEWA (Darma Henwa): kontraktor tambang KPC Bengalon dan Arutmin. Pit memanjang, lapisan batu bara tersingkap, tumpukan ROM, armada.
from situs import *
s=Situs('DEWA',10,53);X,Z=s.gx,s.gz;p=s.p;m=s.m
c,q=cos(.22),sin(.22);U=lambda x,z:((x+.6)*c-(z+2.2)*q,(x+.6)*q+(z+2.2)*c)
def D(x,z):u,v=U(x,z);return 3.7+.35*np.sin(u*.7+1.)-np.hypot(np.maximum(np.abs(u)-4.2,0)*1.0,v*1.0)+(fbm(x*.8,z*.8,3)-.5)*.35
n=7;hb=.42
def H(X,Z):
    u,v=U(X,Z);h=jenjang(D(X,Z),hb,.46,n,.38);sp=(np.maximum(tumpuk(X,Z,-8.4,-7.2,7.6,-8.2,1.25,1.25),tumpuk(X,Z,-7.0,4.9,-1.8,5.4,.0001+.9,.0)));return np.where(h<-.01,h,sp*ss(.1,1.,-D(X,Z)))
s.tinggi(H);R1=[(6.9,0,4.3),(5.6,-.35,2.7),(4.4,-1.2,1.2),(2.6,-2.0,.3),(.4,-2.6,-.4),(-1.8,-2.94,-1.4)];s.H,_,Q=jalur(X,Z,s.H,R1,.40,.26)
h,sl=besar(s);d=D(p.X,p.Z);p.dasar(p.tex('dirt_aerial_03',5.,srgb(150,134,112),kon=.9)*(.80+.40*p.n1)[...,None]);p.rumput(ss(.50,.62,p.n1*.6+p.n2*.4)*ss(.3,1.4,-d)*.85)
hit_=p.tex('gravel_stones',1.9,srgb(23,22,23),kon=1.1)*(.65+.8*p.n2)[...,None];catpit(s,d,h,sl,(158,146,126),(150,136,114),[(-1.05,.12,(28,27,28)),(-1.75,.18,(25,24,25)),(-2.45,.22,(22,21,22))],hit_,'aerial_ground_rock')
p.lap(p.tex('dirt_aerial_02',4.,srgb(154,138,114),kon=.9)*(.8+.4*p.n2)[...,None],ss(.1,.5,tumpuk(p.X,p.Z,-8.4,-7.2,7.6,-8.2,1.25,1.25))*.9);p.jalantanah([(a[0],a[1]) for a in Q],.38,(134,122,104),7,.9,0,.66);p.jalantanah([(6.9,4.3),(3.6,5.0),(-.6,4.6),(-5,4.9),(-9.6,5.6)],.5,(152,136,112),9);p.jalantanah([(6.9,4.3),(8.6,5.4),(9.6,7.2)],.46,(152,136,112),6);p.jalantanah([(8.0,3.4),(8.3,-1),(7.6,-6.4),(3,-6.9),(-6,-6.2)],.40,(156,140,116),6)
q0=kotak(p.X,p.Z,-4.8,7.0,5.6,2.6,.05,.6);p.lap(hit_,ss(.35,-.35,q0+(p.n2-.5)*.9)*.95);T_=np.maximum(tumpuk(X,Z,-6.6,6.9,-3.2,7.0,.85,.9),0);s.H=np.where(T_>0,np.maximum(s.H,T_),s.H);p.beton(4.0,7.4,5.6,2.6,0,(156,150,140),1.,.92);p.tepi()
Pk=[U_ for U_ in[(-3.6,-1.0),(-2.7,-1.75),(-1.4,-1.9),(-.9,-1.2),(-1.8,-.6),(-3.0,-.4)]]
kolam(m,[(-4.6+.95*cos(-a)*(1+.15*sin(3*a)),-1.35+.55*sin(-a)) for a in np.arange(26)/26*2*pi],-n*hb+.07,0x3f8a7a)
for x,z,r,k,cl in((-2.6,-3.4,.8,.92,0xf0b41c),(1.8,-3.6,2.2,.92,0xf0b41c),(.4,-1.5,-.4,.76,0xd9622b),(4.0,-2.6,2.0,.84,0xf0b41c)):s.pasang('exca',x,z,r,k,cl)
for x,z,r,o in((-1.7,-3.9,1.1,'trukt'),(.8,-3.9,3.0,'trukt'),(1.35,-1.2,.3,'trukb'),(3.2,-2.0,1.1,'trukt')):s.pasang(o,x,z,r,.78,0xf2f2ec)
for x,z,r in((-.6,-2.4,.6),(-3.4,-2.2,2.),(-4.8,-7.6,1.2),(2.4,-7.9,.4),(-3.0,7.9,.3)):s.pasang('dozer',x,z,r,1.0)
s.gerak.append(dict(o='trukb',p=drone(Q[::-1]+[np.array([3.6,5.0,0]),np.array([-.6,4.8,0]),np.array([-3.0,5.4,0]),np.array([-3.4,5.9,0])],s),n=7,v=.55,k=.76,c=0xf2f2ec,w=.17));s.gerak.append(dict(o='trukt',p=drone([np.array([8.0,3.4,0]),np.array([8.3,-1,0]),np.array([7.6,-6.4,0]),np.array([3,-6.9,0]),np.array([-6,-6.2,0])],s),n=5,v=.55,k=.78,c=0xf2f2ec,w=.16))
# penghancur dan pemuat ROM
m.box(-1.6,0,7.1,.9,.9,.8,DIN,0xd6dadb,top=ATP,tcol=0xb06a2c);m.quad((-2.1,.75,6.8),(-2.1,.75,7.4),(-2.6,1.05,7.5),(-2.6,1.05,6.7),CAT,0x7a6a50);konveyor(m,(-1.2,.6,7.1),(1.0,1.6,8.2),.16,.14,1.1,0xe4e7e8,0xb06a2c,s.y);m.cone(1.25,0,8.35,1.0,1.05,22,BBR,0xffffff,tl=1.4)
gudang(m,3.4,7.0,1.6,2.4,.95,pi/2,0xe9ebe6,0xb06a2c,.24,.14,2);kantor(m,5.9,6.7,1.5,.65,2,0,0xefece2);[s.pasang('truk0',2.4+i*.8,8.35,pi/2,.76,0xf2f2ec) for i in range(3)];[s.pasang('mobil',5.3+i*.34,7.6,pi/2,1.,[0xffffff,0xc8412f,0xffffff,0x9aa1a7][i]) for i in range(4)];[tangkim(m,5.6+i*.6,8.5,.24,.44,pita=0xb06a2c) for i in range(3)]
papan_nama(s,-1.2,9.1);[s.tiang(x,z,1.0,.9,4.6) for x,z in((6.2,5.2),(1.6,5.6),(-3.0,4.6),(-7.2,5.0),(8.8,1.0),(8.0,-4.6),(-2.2,8.3),(4.6,8.6))];s.lampu+=[[-2.2,-2.0,-2.8,1.2,5],[1.6,-2.0,-3.0,1.2,5],[.6,-2.2,-.8,1.,5]]
pohon_acak(s,56,.80,1.0,[lambda x,z:D(np.float64(x),np.float64(z))>-1.2,lambda x,z:kotak(x,z,-1.,7.2,15,4.0)<0,lambda x,z:kotak(x,z,-.4,-7.6,17,2.8)<0,lambda x,z:abs(z-5)<1.0,lambda x,z:kotak(x,z,8.1,-1,1.6,13)<0],9)
s.ekspor(4.8)
