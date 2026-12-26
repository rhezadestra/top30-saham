# ADES (Akasha Wira): pabrik air minum kemasan dengan mata air di kaki bukit, pabrik kosmetik rambut, pabrik makanan-minuman,
# sawah, kampung, dan lahan properti yang belum dipakai. Ilustrasi, bukan lokasi asli.
from tambahan import *
s=Situs('ADES',14,401,N=1536);X,Z=s.gx,s.gz;m=s.m;p=s.p;rg=np.random.default_rng(11)
s.tinggi(lambda X,Z:(3.3*np.exp(-((X+8.4)/3.9)**2-((Z+9.6)/3.3)**2)+1.7*np.exp(-((X-2.0)/4.6)**2-((Z+12.4)/2.4)**2))*(1+.18*(fbm(X*.6,Z*.6,3)-.5)))
X,Z=p.X,p.Z;dasar(s,(166,142,108),(100,122,58),.4)
JL=[[(-14,3.4),(-5,3.0),(3,3.3),(14,2.8)],[(-1.0,3.2),(-1.3,-1),(-.9,-6),(-1.2,-9.6)],[(-1.0,3.2),(-.6,8),(-.9,14)],[(-9.6,3.1),(-9.8,-1.6),(-8.6,-4.6)]]
for i,P in enumerate(JL):p.aspal(P,.34 if i<3 else .22,i<3,True,3)
p.beton(-5.2,-1.2,7.0,6.8,0,(170,170,166),.9,.96);p.beton(3.9,-1.0,7.4,6.4,0,(176,170,166),.9,.96);p.beton(4.4,-7.0,6.4,3.8,0,(168,160,148),.9,.96)
# sawah di sisi kiri depan
for i in range(4):
    for j in range(3):
        cx,cz=-10.9+i*2.05,6.0+j*1.75;q=kotak(X,Z,cx,cz,1.86,1.55,0,.12);air=(j*5+i*3)%4==0
        p.lap(srgb(128,104,76)*np.ones(3),ss(.14,.0,q));p.lap(srgb(*((104,138,132) if air else (122,162,62)))*(.86+.3*p.n2)[...,None],ss(.0,-.04,q))
        p.kali(np.full(X.shape,.70),ss(.0,-.05,q)*(((X-cx)/.13)%1<.35)*(.35 if air else .9))
# lahan properti: tanah rata, pagar, patok, papan polos
p.lap(p.tex('dirt_aerial_02',3.,srgb(186,150,104),kon=.9)*(.84+.3*p.n2)[...,None],ss(.14,-.14,kotak(X,Z,7.0,7.6,6.2,4.6,0,.3)+(p.n3-.5)*.12));p.tepi((104,116,56))
pagar(m,[(3.9,5.3),(10.1,5.3),(10.1,9.9),(3.9,9.9),(3.9,5.3)],.22)
for i in range(5):
    for j in range(4):x,z=4.6+i*1.25,5.9+j*1.18;m.box(x,0,z,.035,.22,.035,KYU,0xd8c7a0,sub=0);m.box(x,.17,z,.05,.06,.05,CAT,MERAH,sub=0)
for k in(-.5,.5):m.box(7.0+k,0,5.15,.05,.62,.05,GAL,0x9aa1a5,sub=0)
m.box(7.0,.42,5.15,1.3,.55,.05,CAT,0xf0f0ea,sub=0);s.pasang('dozer',8.6,8.6,2.3,.9)
# mata air di lereng, rumah pompa, pipa menuju pabrik air
MA=(-7.4,-8.0);ym=s.y(*MA);kolam(m,lingkar(MA[0],MA[1],.72,22,1.2),ym+.09,0x4fb8c4)
for i in range(16):a=i/16*2*pi;x,z=MA[0]+cos(a)*.92,MA[1]+sin(a)*.76;m.cone(x,s.y(x,z)-.03,z,rg.uniform(.14,.24),rg.uniform(.12,.22),7,BTN,0x8d8a80)
m.box(-6.2,s.y(-6.2,-7.2)-.05,-7.2,.62,.46,.5,PLS,PUTIH,top=ATP,tcol=0x2f7fb0)
PP=[(-6.3,-6.9),(-6.0,-5.8),(-6.1,-4.6),(-6.6,-3.6)];PY=[(x,s.y(x,z)+.11,z) for x,z in PP];m.pipe(PY,.075,10,CAT,0x2f7fb0,.2)
for x,z in((-6.0,-5.8),(-6.1,-4.8)):m.box(x,s.y(x,z)-.05,z,.12,.12,.12,BTN,0xb3b0a8,sub=0)
# pabrik air minum: tangki baja, aula pengisian, palet galon, truk galon
for i in range(4):x=-7.7+i*.78;m.cyl(x,0,-3.4,.33,.33,1.15,20,GAL,0xdfe5e8,False);m.dome(x,1.15,-3.4,.33,.16,20,4,GAL,0xdfe5e8);m.cyl(x,.62,-3.4,.345,.345,.07,20,CAT,0x2f8fd0,False,nv=1)
m.pipe([(-7.7,1.36,-3.4),(-5.36,1.36,-3.4),(-4.6,1.0,-2.6)],.05,8,CAT,0x2f8fd0,.1)
gudang(m,-4.9,-1.6,2.3,4.6,1.0,pi/2,0xeef2f3,0x2f7fb0,.24,.14,0)
for i in range(6):m.box(-6.9+i*.8,.62,-.43,.5,.22,.02,GLS,sub=0)
def galon(x,z,nx,nz,ny,y=0):
    for i in range(nx):
        for k in range(ny):
            for j in range(nz):
                if k==ny-1 and rg.random()<.25:continue
                a,b,c=x+i*.11,y+k*.15,z+j*.11;m.cyl(a,b,c,.047,.047,.10,8,CAT,0x3aa6dd,nv=1);m.cyl(a,b+.10,c,.047,.018,.03,8,CAT,0x3aa6dd,nv=1)
for i in range(4):
    for j in range(2):galon(-7.7+i*.66,.15+j*.62,4,3,2)
def truk_galon(x,z):
    m.box(x,.06,z,.95,.05,.40,CAT,0x33383d,sub=0);galon(x-.42,z-.13,6,3,2,.11);m.box(x+.66,.08,z,.30,.34,.40,CAT,PUTIH,sub=0);m.box(x+.74,.30,z,.16,.12,.41,GLS,sub=0)
    for a in(-.3,.1,.66):
        for b in(-.2,.2):m.push(x+a,.06,z+b,0,1,pi/2);m.cyl(0,-.03,0,.065,.065,.06,9,CAT,0x17191c,nv=1);m.pop()
truk_galon(-4.6,1.1);truk_galon(-2.9,1.1);[orang(m,x,z,BIRU) for x,z in((-5.2,.9),(-3.7,.8),(-6.0,1.5),(-2.4,.4))]
# pabrik kosmetik rambut: gedung putih beraksen merah muda, tangki pencampur, patung botol
MJ=0xd9437a;gudang(m,3.0,-1.9,2.4,3.8,1.15,pi/2,0xfaf6f4,MJ,.2,.1,0);m.box(3.0,.82,-.68,3.8,.11,.03,CAT,MJ,sub=0,g=.35)
for i in range(6):m.box(1.45+i*.62,.28,-.685,.36,.42,.02,GLS,sub=0)
for i in range(3):x=5.6+i*.66;m.cyl(x,0,-3.1,.05,.05,.3,6,GAL,0x9aa1a5,nv=1);m.cyl(x,.3,-3.1,.27,.27,.72,18,GAL,0xe3e7e9,False);m.cone(x,.04,-3.1,.27,.26,18,GAL,0xc9ced1);m.dome(x,1.02,-3.1,.27,.13,18,4,GAL,0xe3e7e9)
rakpipa(m,[(5.3,-2.55),(7.3,-2.55)],.3,.5,4,.026,(0xc9ced1,MJ,0xc9ced1))
def botol(x,z,r,h,c,pompa=True):
    m.cyl(x,0,z,r+.06,r+.06,.06,18,BTN,0xd9d5c9,nv=1);m.cyl(x,.06,z,r,r,h,18,CAT,c,False);m.cyl(x,.06+h*.28,z,r+.004,r+.004,h*.34,18,CAT,0xf6e9e2,False,nv=1);m.dome(x,.06+h,z,r,r*.45,18,4,CAT,c);m.cyl(x,.06+h+r*.38,z,r*.3,r*.3,r*.45,10,CAT,0xf2efe8,nv=1)
    if pompa:m.cyl(x,.06+h+r*.8,z,r*.1,r*.1,r*.5,6,CAT,0x2c3035,nv=1);m.box(x+r*.22,.06+h+r*1.28,z,r*.7,r*.16,r*.2,CAT,0x2c3035,sub=0)
botol(5.0,.75,.24,.78,MJ);botol(5.7,.95,.20,.56,0x3f8f86);botol(6.25,.7,.17,.42,0xe0a322,False)
kantor(m,6.9,-.4,1.5,.85,3,0,0xf4eee6);[s.pasang('mobil',1.3+i*.36,1.3,pi/2,.86,int([0xf4f2ec,MERAH,0x24282d,0xf4f2ec,0x9aa1a7,0x2c5f96][i])) for i in range(6)];[orang(m,x,z,0xd9437a) for x,z in((3.6,-.2),(3.9,-.1),(2.2,0))]
# pabrik makanan dan minuman: silo bahan, gudang beraksen oranye
gudang(m,5.2,-7.2,2.0,3.4,.92,pi/2,0xf0ede4,ORANYE,.24,.12,0);[silo(m,2.3,-7.9+i*.66,.27,1.1,0,0xe4e6e5,.35) for i in range(3)];konveyor(m,(2.6,1.2,-6.9),(3.6,.8,-7.0),.14,.14,.7,0xe4e7e8,ORANYE)
for i in range(5):
    for j in range(3):
        for k in range(1+(i+j)%3):m.box(3.6+i*.3,k*.14,-5.75+j*.26,.24,.13,.2,CAT,[0xc79b66,0xb98a55,0xd8b078][(i+k)%3],sub=0)
s.pasang('forklif',5.4,-5.4,pi,1.4);[s.pasang('trukt',x,z,r,.6,0xe9e6de) for x,z,r in((7.2,-5.6,0),(1.4,-5.4,pi/2))]
# hidup: kendaraan, papan, lampu, kampung, pohon
s.gerak+=[dict(o='mobil',p=[[-13.6,.04,3.3],[13.6,.04,2.9]],n=7,v=.85,k=.86,c=[0xf4f2ec,0x2f8fd0,0x24282d,0xd9437a],w=.16),dict(o='lori',p=[[-.9,.04,13.6],[-1.1,.04,3.2],[-1.0,.04,-8.8]],n=3,v=.6,k=.8,c=[0x2f8fd0,0xf4f2ec,0xf08a1d],w=.16)]
papan_nama(s,1.6,9.4,0,2.9)
[s.tiang(x,z,1.0,1.0,5.0) for x,z in((-8.6,2.4),(-4.6,2.3),(-2.2,-3.6),(.2,-3.4),(.2,1.8),(4.4,1.9),(8.4,1.6),(1.6,-4.6),(7.6,-4.4),(-8.4,-3.0),(10.0,4.6))]
s.lampu+=[[-4.9,1.4,.4,1.3,4.0],[3.0,1.4,.2,1.3,4.0],[5.2,1.2,-5.6,.9,3.5]]
jj=jauh_jalan(JL,.95)
def bebas(x,z):return jj(x,z) and s.y(x,z)<.12 and not(kt(x,z,-5.2,-1.2,7.8,7.6) or kt(x,z,3.9,-1.0,8.2,7.2) or kt(x,z,4.4,-7.0,7.2,4.6) or kt(x,z,-7.8,7.8,8.8,6.2) or kt(x,z,7.0,7.6,7.0,5.6) or kt(x,z,1.6,9.6,3.8,1.6) or np.hypot(x-MA[0],z-MA[1])<1.8 or kt(x,z,-6.2,-5.6,1.4,4.0))
kampung(s,54,bebas,rg)
jh=jauh_jalan(JL,.6)
hutan(s,330,lambda x,z:jh(x,z) and not(kt(x,z,-5.2,-1.2,7.2,7.0) or kt(x,z,3.9,-1.0,7.6,6.6) or kt(x,z,4.4,-7.0,6.6,4.0) or kt(x,z,-7.8,7.8,8.6,5.8) or kt(x,z,7.0,7.6,6.6,5.0) or kt(x,z,1.6,9.6,3.6,1.4) or np.hypot(x-MA[0],z-MA[1])<1.25 or kt(x,z,-6.15,-5.6,.9,3.6)),rg)
s.ekspor(5.0)
