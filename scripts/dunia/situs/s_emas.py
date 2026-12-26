# EMAS (Merdeka Gold Resources): tambang emas Pani, Pohuwato: pit terbuka berjenjang di perbukitan hutan, pelindian tumpuk (tahap 1) dengan
# kolam larutan dan pabrik ADR, pabrik CIL tahap 2 yang baru mulai dibangun, penghancur bijih, dan mes. Ilustrasi, bukan lokasi asli.
from tambahan import *
s=Situs('EMAS',14,441,N=1536);X,Z=s.gx,s.gz;p=s.p;m=s.m;rg=np.random.default_rng(13);CX,CZ,RX,RZ=-4.4,-3.6,4.6,4.2
D=lambda x,z:radial(x,z,CX,CZ,RX,RZ,2.6,.09);n=9;hb=.36
def bukit(X,Z):
    g=3.2*np.exp(-((X+9.8)/3.4)**2-((Z+8.6)/3.2)**2)+3.6*np.exp(-((X+.6)/4.2)**2-((Z+11.6)/2.4)**2)+2.0*np.exp(-((X+11.6)/2.2)**2-((Z-3.0)/3.6)**2)+1.6*np.exp(-((X-9.6)/2.8)**2-((Z+9.8)/2.4)**2)
    return g*(1+.3*(fbm(X*.7,Z*.7,3)-.5))
PAD=[(2.9,-6.8,7.9,-6.8),(2.9,-4.1,7.9,-4.1)]
def tumpukan(X,Z):  # bantalan pelindian: undak rata
    h=np.zeros(np.shape(X))
    for x0,z0,x1,z1 in PAD:
        q=np.maximum(np.abs(X-(x0+x1)/2)-(x1-x0)/2,np.abs(Z-z0)-.55);h=np.maximum(h,np.where(q<0,.60,np.where(q<.14,.60-(q/.14)*.25,np.where(q<.42,.35,np.maximum(0,.35-(q-.42)/.20*.35)))))
    return h
def H(X,Z):
    d=D(X,Z);h=jenjang(d,hb,.40,n,.42);luar=bukit(X,Z)*ss(.1,1.4,-d);return np.where(h<-.01,h,np.maximum(luar,tumpukan(X,Z)))
s.tinggi(H);R1=[(1.2,0,-.4)]+spiral(CX,CZ,RX,RZ,0,-n*hb*.86,.55,-1.5,.99,.34,32);s.H,_,Q=jalur(X,Z,s.H,R1,.22,.15);h,sl=besar(s);d=D(p.X,p.Z)
dasar(s,(158,128,92),(70,100,46),.35)
p.lap(p.tex('dirt_aerial_02',4.,srgb(186,146,96),kon=.8)*(.82+.36*p.n2)[...,None],ss(.14,-.14,kotak(p.X,p.Z,3.4,1.2,13.6,13.2,0,.8)+(p.n1-.5)*1.4))
catpit(s,d,h,sl,(190,164,116),(172,132,86),[(-1.0,.20,(216,180,104)),(-2.2,.16,(150,136,116))],None,'aerial_ground_rock','rocks_ground_09',.5)
# pelindian tumpuk: lapisan kedap di kaki, bijih abu keemasan, pipa siram
for x0,z0,x1,z1 in PAD:
    q=kotak(p.X,p.Z,(x0+x1)/2,z0,x1-x0+1.5,2.6,0,.2);p.lap(srgb(30,32,34)*np.ones(3),ss(.03,-.03,q))
    q2=np.maximum(np.abs(p.X-(x0+x1)/2)-(x1-x0)/2,np.abs(p.Z-z0)-.55)
    p.lap(p.tex('gravel_stones',2.0,srgb(168,150,118),kon=1.)*(.75+.5*p.n3)[...,None],ss(.66,.56,q2));p.kali(np.full(p.X.shape,.55),ss(.02,-.02,q2+.05)*(((p.Z-z0)/.16)%1<.18))
p.beton(5.2,.4,6.4,3.4,0,(166,160,148),1.0,.95);p.beton(4.6,5.7,8.4,4.8,0,(176,164,142),1.0,.9);p.beton(-5.4,6.6,6.6,3.6,0,(160,148,122),1.0,.85)
p.jalantanah([(a[0],a[1]) for a in Q],.22,(204,178,130),4,.9,0,.76);JL=[[(1.2,-.4),(1.6,2.8),(1.2,8),(1.4,14)],[(1.6,2.8),(9.2,2.8),(10.4,-2),(9.4,-9.0),(5,-8.6),(1.2,-7.2),(1.2,-.4)],[(1.6,2.8),(-3.4,3.2),(-8.8,4.7),(-10.8,8.2)],[(1.2,-.4),(.2,-1.6),(-.4,-2.6)]]
for P in JL:p.jalantanah(P,.34,(192,160,112),5)
p.tepi((72,100,48))
yd=float(s.H.min());kolam(m,lingkar(CX,CZ,1.0,32,1.1),yd+.40,0x3b9a8c)
# kolam larutan kaya dan larutan kosong, pipa, pabrik ADR
def kolam_lapis(x,z,w,d_,col):
    for a,b,ww,dd in((0,-d_/2,w+.16,.16),(0,d_/2,w+.16,.16),(-w/2,0,.16,d_),(w/2,0,.16,d_)):m.box(x+a,0,z+b,ww,.09,dd,BTN,0x2a2c2f,sub=1.)
    kolam(m,[(x-w/2,z-d_/2),(x+w/2,z-d_/2),(x+w/2,z+d_/2),(x-w/2,z+d_/2)],.055,col)
kolam_lapis(3.6,-1.5,1.9,1.3,0x2fb6a8);kolam_lapis(6.0,-1.5,1.9,1.3,0x5c9fb4);kolam_lapis(8.2,-1.5,1.5,1.3,0x3a6f80)
for k,(x0,z0,x1,z1) in enumerate(PAD):
    zt=z0+.0;m.pipe([(x0+.2,.66,zt),(x1-.2,.66,zt)],.035,6,CAT,[0x2c2f33,0x2c2f33][k])
m.pipe([(3.0,.1,-3.3),(3.0,.1,-2.6),(3.4,.1,-2.2)],.05,8,CAT,0x2f8fd0);m.pipe([(6.0,.1,-.8),(6.0,.16,-.3),(5.2,.2,.1)],.05,8,CAT,0x2fb6a8)
for i in range(5):x=3.0+i*.5;m.cyl(x,0,.35,.17,.17,.9,16,GAL,0xd9dfe2,False);m.dome(x,.9,.35,.17,.09,16,4,GAL,0xd9dfe2);m.cyl(x,.5,.35,.185,.185,.04,16,CAT,0xd9a520,nv=1)
m.pipe([(3.0,1.05,.35),(5.0,1.05,.35)],.035,6,CAT,0xc9ced1);gudang(m,6.6,.6,1.3,2.0,.8,pi/2,0xe6e9ea,0xb88a2a,.22,.14,1);gudang(m,4.0,1.5,.9,1.7,.55,pi/2,0xe6e9ea,0x3f8f86,.2,.1,0);tangkim(m,7.9,.3,.34,.7);orang(m,5.6,1.5);orang(m,5.8,1.6,KUNING)
# penghancur dan konveyor ke bantalan
m.box(1.9,0,-2.0,.8,.9,.8,DIN,0xd9dedd,top=ATP,tcol=0xb88a2a);m.cone(1.9,0,-3.4,.62,.62,20,BTU,0xc9b27c,tl=1.6);konveyor(m,(1.9,.8,-2.3),(1.9,1.0,-3.3),.16,.15,.9,0xe4e7e8,0xb88a2a);konveyor(m,(2.1,.3,-3.6),(3.2,.95,-5.4),.16,.15,.9,0xe4e7e8,0xb88a2a)
# CIL tahap 2: tangki belum selesai, fondasi kosong, rangka baja, dua derek
for i,isi in enumerate((.9,.65,.42,.18)):rangka_tangki(m,2.6+i*1.45,4.6,.55,1.15,isi)
for i in range(4):
    x=2.6+i*1.45;m.cyl(x,0,6.15,.66,.66,.08,28,BTN,0xb9b6ad,nv=1)
    for a in range(12):b=a/12*2*pi;m.box(x+cos(b)*.5,.08,6.15+sin(b)*.5,.025,.16,.025,GAL,0x8a4a2c,sub=0)
for i in range(5):
    for z in(7.0,7.7):m.box(2.4+i*.55,0,z,.05,.9 if i<3 else .5,.05,CAT,0xa9532f,sub=0)
for z in(7.0,7.7):m.beam((2.4,.9,z),(3.5,.9,z),.05,.05,CAT,0xa9532f)
derek(m,8.3,5.4,3.0,2.6,pi,KUNING);derek(m,5.4,7.8,2.4,2.0,pi/2,0xe06a1d)
for i in range(3):
    for j in range(4):m.pipe([(6.2+j*.02,.06+i*.09,6.9+j*.11+i*.03),(7.6,.06+i*.09,6.9+j*.11+i*.03)],.045,8,CAT,0x8c8f93)
s.pasang('forklif',6.9,8.0,.6,1.3);[orang(m,x,z) for x,z in((2.0,5.6),(4.4,5.4),(6.0,5.6),(7.8,6.4),(3.6,7.4),(8.0,7.6))]
# mes pekerja dan kantor
for i in range(5):
    for j in range(2):
        x,z=-7.6+i*1.05,5.9+j*1.15;m.box(x,0,z,.84,.34,.5,PLS,0xeef0ea,top=ATP,tcol=0x2f6ea8,g=0)
        for k in(-.22,.12):m.box(x+k,.09,z+.255,.14,.16,.008,GLS,sub=0)
kantor(m,-2.0,6.6,1.6,.75,2,0,0xf0ece2);[s.pasang('mobil',-2.7+i*.36,7.7,pi/2,.9,int([0xf4f2ec,MERAH,0xf4f2ec,0x9aa1a7,0xf4f2ec][i])) for i in range(5)];gardu(m,8.6,8.3,0,2)
# alat di pit
for a,f,k in((.8,.62,.5),(2.6,.42,.5),(4.1,.70,.5),(5.3,.30,.48)):x,z=CX+RX*f*cos(a),CZ+RZ*f*sin(a);s.pasang('exca',x,z,a,k,KUNING)
for a,f in((1.3,.55),(3.4,.6),(4.7,.5)):x,z=CX+RX*f*cos(a),CZ+RZ*f*sin(a);s.pasang('trukk',x,z,a+1.6,.48,0xf0b41c)
s.pasang('dozer',5.2,-6.8,.0,.8,y=.62);s.pasang('dozer',-.2,-1.2,1.2,.8)
s.gerak.append(dict(o='trukk',p=drone(Q[::-1]+[np.array([1.3,-.3,0]),np.array([1.9,-1.1,0])],s,.45),n=10,v=.4,k=.46,c=0xf0b41c,w=.10));s.gerak.append(dict(o='trukl',p=[[1.4,.04,13.6],[1.2,.04,8],[1.6,.04,2.9],[9.2,.04,2.8]],n=4,v=.5,k=.56,c=0xf2f2ec,w=.12))
papan_nama(s,-1.2,9.0,0,2.9)
[s.tiang(x,z,.95,.9,4.6) for x,z in((2.2,2.2),(5.6,2.2),(8.8,2.2),(2.2,8.6),(8.6,4.2),(9.6,-4.0),(2.0,-7.8),(-3.4,4.0),(-7.8,4.6),(.6,6.0),(.4,-1.4))];s.lampu+=[[4.4,1.8,.6,1.3,4.6],[5.4,2.6,6.0,1.2,4.6],[CX,.0,CZ,1.4,6.0]]
jj=jauh_jalan(JL,.55)
def bebas(x,z):
    if D(np.float64(x),np.float64(z))>-.55 or not jj(x,z):return False
    return not(kt(x,z,5.4,-5.45,7.2,5.2) or kt(x,z,5.6,-.5,6.6,4.8) or kt(x,z,5.2,5.9,8.4,5.6) or kt(x,z,-5.4,6.6,7.2,4.2) or kt(x,z,-1.2,9.2,3.6,1.6) or kt(x,z,1.9,-2.9,1.6,2.6))
hutan(s,520,bebas,rg,(.7,1.35),(0,1,2,3,0,1,6,7),.55,.99,.5)
s.ekspor(6.0)
