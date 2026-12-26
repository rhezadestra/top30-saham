# INET (Sinergy Networks): pusat jaringan dan menara backhaul, kabel laut (kapal gelar dan stasiun pendaratan), galian serat optik,
# kampung bergaya Bali yang baru sebagian tersambung, lapangan gulungan kabel yang menunggu, dan pusat sortir paket (alih daya). Ilustrasi, bukan lokasi asli.
import os,sys,cv2
import plat
from situs import *
import glob
if not glob.glob(plat.RP+'*/leafy_grass/1k/*_diff_1k.jpg'):  # tanpa klon tekstur: petak CC0 diambil dari lembar bahan.webp
    _B=cv2.imread(ROOT+'bahan.webp');_P={'leafy_grass':16,'dirt_aerial_03':9,'dirt_aerial_02':9,'dirt':9,'gravel_floor_02':12,'aerial_asphalt_01':1,'concrete_floor_worn_001':0,'gravel_stones':8}
    def _cari(n):
        f='/tmp/tex_%s.png'%n;j,i=divmod(_P[n],6);cv2.imwrite(f,_B[j*512:j*512+512,i*512:i*512+512]);return f
    plat.cari=_cari
s=Situs('INET',14,271,N=1536,K=2);p=s.p;m=s.m;X,Z=p.X,p.Z;rg=np.random.default_rng(33)
pantai=lambda z:6.9+.55*np.sin(z*.42+.6)+.25*np.sin(z*1.13)
p.dasar(p.tex('leafy_grass',2.4,srgb(106,118,60),kon=.9)*(.74+.5*p.n1)[...,None]);p.lap(p.tex('dirt_aerial_03',4.,srgb(166,144,112),kon=.8)*(.82+.36*p.n1)[...,None],ss(.56,.72,p.n1*.6+p.n2*.4)*.6)
# pasir dan teluk di sisi timur
pt=X-pantai(Z);p.lap(p.tex('dirt',2.2,srgb(214,194,150),kon=.7)*(.9+.2*p.n2)[...,None],ss(-1.25,-.85,pt+(p.n2-.5)*.4))
dl=ss(-.05,3.6,pt)[...,None];air=srgb(72,162,156)*(1-dl)+srgb(18,66,92)*dl;p.lap(air*(.92+.16*p.n2)[...,None],ss(-.05,.12,pt))
p.lap(srgb(236,240,232)*np.ones(3),ss(.14,.02,np.abs(pt-.05+(p.n3-.5)*.22))*.8)
# jalan
JL=[[(-14.2,2.1),(-6,1.7),(0,2.0),(4.3,2.0)],[(-2.2,14.2),(-2.4,8),(-2.0,2),(-2.2,-6),(-1.8,-13.8)],[(-12.8,-4.4),(-7,-4.0),(-2.2,-4.2)],[(-2.2,7.6),(2.5,7.8),(5.0,7.6)]]
for i,P in enumerate(JL):p.aspal(P,.36 if i<2 else .24,i<2,True,3)
p.beton(2.1,-6.2,6.6,5.6,0,(170,168,161),.9,.96);p.beton(2.2,4.9,6.0,4.0,0,(166,163,155),.9,.96);p.beton(4.5,.0,2.5,2.4,0,(172,170,163),.7,.96)
p.lap(p.tex('gravel_floor_02',1.7,srgb(168,160,146),kon=1.)*(.84+.3*p.n1)[...,None],ss(.12,-.12,kotak(X,Z,-7.0,7.6,6.0,4.6,0,.5)+(p.n3-.5)*.14))
p.tepi((106,116,58))
ORANYE=0xf08a1d;PUTIH=0xf4f4ef;BIRU=0x1f5f93;TOSKA=0x2fb6a8;KAYU=0x9a6b3c
def orang(x,z,c=ORANYE,y=0):  # pekerja kecil berompi
    for d in(-.016,.016):m.box(x+d,y,z,.022,.07,.026,CAT,0x2c3540,sub=0)
    m.box(x,y+.07,z,.07,.075,.045,CAT,c,sub=0);m.cyl(x,y+.145,z,.024,.022,.045,7,CAT,0xc89572,nv=1);m.cyl(x,y+.186,z,.028,.012,.02,7,CAT,0xf2c318,nv=1)
def gulung(x,z,r=.30,w=.30,ry=0,y=0,isi=0x23272b):  # gulungan kabel kayu berdiri
    m.push(x,y+r,z,ry,1,pi/2)
    for k in(-w/2,w/2-.04):m.cyl(0,k,0,r,r,.04,18,KYU,KAYU,True,KYU,0xb8864f,1)
    m.cyl(0,-w/2,0,r*.62,r*.62,w,16,CAT,isi,False,nv=1);m.cyl(0,w/2-.005,0,r*.16,r*.16,.012,8,CAT,0x4a3522,True,CAT,0x4a3522,1);m.pop()
def motor(x,z,ry=0,c=ORANYE):
    m.push(x,0,z,ry)
    for k in(-.075,.075):m.push(k,.035,0,0,1,pi/2);m.cyl(0,-.012,0,.035,.035,.024,9,CAT,0x17191c,nv=1);m.pop()
    m.box(0,.04,0,.15,.04,.04,CAT,c,sub=0);m.box(-.055,.085,0,.07,.065,.075,CAT,c,sub=0);m.box(.065,.075,0,.018,.06,.06,CAT,0x2c3035,sub=0);m.pop()
# ---------- pusat jaringan (POP/NOC): gedung server tanpa jendela, pendingin atap, garis cahaya ----------
m.box(1.4,0,-6.6,3.8,.10,2.7,BTN,0xaaa79f);m.box(1.4,.10,-6.6,3.6,1.15,2.5,PNL,0xeef1f2,top=BTN,tcol=0xb6babd,sub=1.3);m.box(1.4,1.25,-6.6,3.66,.09,2.56,PLS,0xdfe3e4,top=False)
m.box(1.4,.92,-5.34,3.62,.07,.02,CAT,TOSKA,sub=0,g=.9);m.box(1.4,.92,-7.86,3.62,.07,.02,CAT,TOSKA,sub=0,g=.9)
for i in range(9):m.box(-.1+i*.37,.28,-5.335,.045,.48,.015,CAT,TOSKA,sub=0,g=.55 if i%3 else 1.)
m.box(2.9,.10,-5.33,.36,.52,.03,GLS,sub=0);m.box(2.9,.64,-5.26,.55,.05,.20,CAT,0x46525a,sub=0)
for i in range(4):
    for j in range(2):
        x=.05+i*.90;z=-7.2+j*1.15;m.box(x,1.25,z,.66,.24,.72,LVR,0xc4cacc,top=CAT,tcol=0xb4babd)
        for k in(-.18,.18):m.cyl(x,1.49,z+k,.15,.15,.05,14,CAT,0xe0e3e4,False,nv=1);m.cyl(x,1.50,z+k,.135,.135,.008,12,GRT,0x24282b,nv=1)
rakpipa(m,[(-.3,-5.0),(4.2,-5.0)],.22,.30,3,.028,(0x23272b,ORANYE,0x23272b),0,1)
for i in range(3):m.box(4.55,0,-7.6+i*.72,.55,.42,.56,DIN,0xd9dedf,top=ATP,tcol=0x9aa3a8);cerbong2(m,4.62,-7.6+i*.72,.92,.045)
tangkim(m,4.5,-5.2,.34,.52,0xeef0ec,0,18,TOSKA,False);gardu(m,-.3,-9.4,0,3)
kantor(m,4.7,-3.6,1.7,.85,3,0,0xf0eee6);pagar(m,[(-1.0,-3.45),(.9,-3.45)]);pagar(m,[(-1.0,-10.2),(5.6,-10.2),(5.6,-3.0)])
[s.pasang('mobil',-.55+i*.36,-4.0,pi/2,.86,[0xffffff,0x1f5f93,0xffffff,0x9aa1a7,0x24282d][i]) for i in range(5)];[orang(x,z) for x,z in((2.5,-5.0),(2.7,-4.85),(3.3,-5.1),(1.0,-4.6))]
# menara backhaul gelombang mikro
TX,TZ,H=-.7,-6.8,6.4;cols=(0xc8412f,PUTIH)*3+(0xc8412f,);m.box(TX,0,TZ,1.15,.16,1.15,BTN,0xb9b5ab);m.lattice(TX,.16,TZ,.46,.11,H,13,.017,CAT,None,cols)
for y,a,r in((H*.56,.2,.19),(H*.66,2.4,.15),(H*.74,4.3,.19),(H*.83,1.2,.13),(H*.90,5.4,.12)):
    c=np.array([TX+cos(a)*.30,y,TZ+sin(a)*.30]);m.pipe([c,c+np.array([cos(a),0,sin(a)])*.09],r,18,CAT,PUTIH)
for i in range(3):
    a=i/3*2*pi+.6;m.box(TX+cos(a)*.20,H*.94,TZ+sin(a)*.20,.05,.42,.09,CAT,PUTIH,ry=-a,sub=0)
m.cyl(TX,H+.16,TZ,.011,.006,.55,5,GAL,0xb9bdbf,nv=1);m.dome(TX,H+.18,TZ,.045,.06,8,3,CAT,0xff3a24,True);s.lampu.append([TX,H+.5,TZ,.55,2])
# ---------- stasiun pendaratan kabel laut ----------
m.box(4.3,0,-.15,1.5,.06,1.2,BTN,0xa9a69e);m.box(4.3,.06,-.15,1.3,.58,1.0,DIN,0xeef0ef,top=ATP,tcol=0x2f6ea8);m.box(4.3,.52,.36,1.32,.06,.02,CAT,TOSKA,sub=0,g=.9);m.box(4.0,.06,.362,.22,.36,.02,LVR,0x6f7a82,sub=0);[m.box(4.45+i*.24,.64,-.15,.17,.12,.3,LVR,0xc9ced1,sub=0) for i in range(2)]
pagar(m,[(3.35,-1.0),(5.35,-1.0),(5.35,.9),(3.35,.9),(3.35,-1.0)],.20)
BM=(5.95,1.0);m.box(BM[0],0,BM[1],.60,.14,.60,BTN,0xbab6ac);m.box(BM[0],.14,BM[1],.34,.03,.34,HZD,0xffffff,sub=0);orang(5.9,1.5);orang(6.25,1.35,TOSKA);orang(5.6,.55)
# kapal gelar kabel: lambung, tiga tangki gulungan, roda haluan, anjungan
def kapal(x,z,ry):
    m.push(x,0,z,ry);O=[(-2.5,-.62),(1.7,-.66),(2.55,-.34),(2.95,0),(2.55,.34),(1.7,.66),(-2.5,.62)]
    for i,(a,b) in enumerate(O):
        c,d=O[(i+1)%len(O)]
        for y0,y1,col in((-.02,.14,0x8a2b22),(.14,.56,0x1d3f63),(.56,.61,PUTIH)):m.quad((c,y0,d),(a,y0,b),(a,y1,b),(c,y1,d),CAT,col)
    for i in range(1,len(O)-1):m.tri((O[0][0],.56,O[0][1]),(O[i+1][0],.56,O[i+1][1]),(O[i][0],.56,O[i][1]),GRT,0x6f7b80)
    for cx,isi in((-.35,ORANYE),(.75,0x23272b)):
        m.cyl(cx,.56,0,.50,.50,.14,26,CAT,0xc7cbcc,False,nv=1);m.cyl(cx,.56,0,.42,.42,.11,24,CAT,isi,True,CAT,isi,1);m.cyl(cx,.56,0,.11,.11,.26,10,CAT,PUTIH,nv=1)
    m.box(1.9,.56,0,.62,.52,.94,CAT,PUTIH,sub=0);m.box(1.95,1.08,0,.50,.28,1.02,KCA,0xffffff,top=CAT,tcol=PUTIH);m.cyl(1.75,1.38,0,.02,.012,.55,6,GAL,0xb9bdbf,nv=1);m.box(1.75,1.72,0,.05,.04,.34,CAT,PUTIH,sub=0)
    m.box(1.35,.56,-.34,.18,.62,.18,CAT,ORANYE,sub=0);m.rod((1.35,1.18,-.34),(.2,1.45,-.1),.035,CAT,ORANYE,5)
    for k in(-.16,.16):m.push(-2.62,.52,k,0,1,pi/2);m.cyl(0,-.04,0,.17,.17,.08,16,CAT,0xe0b020,True,CAT,0x55585c,1);m.pop()
    m.rail([(-2.45,.62,-.58),(1.6,.62,-.62)],.11,.006,0xe0e3e4,.28);m.rail([(-2.45,.62,.58),(1.6,.62,.62)],.11,.006,0xe0e3e4,.28)
    for a,b in((-1.5,-.3),(-1.3,.25),(-1.9,.05)):orang(a,b,ORANYE,.56)
    for a in(2.35,-2.2):s.lampu.append([x+cos(ry)*a,1.1,z-sin(ry)*a,.8,3.4])
    m.pop()
kapal(10.3,-2.2,-pi/2-.14)
# kabel dari buritan (roda belakang) menyelam lalu naik di pantai
m.pipe([(10.66,.52,.40),(10.75,.26,.95),(10.6,.09,1.7),(9.4,.08,2.3),(8.0,.08,1.7),(pantai(1.2),.09,1.2),(BM[0]+.28,.11,BM[1])],.062,9,CAT,ORANYE,.4)
for x,z in((10.0,2.15),(8.8,2.15),(7.8,1.55),(11.1,3.6),(9.6,5.6),(8.4,8.0)):
    m.cyl(x,.0,z,.10,.09,.09,12,CAT,ORANYE,nv=1);m.dome(x,.09,z,.09,.07,12,4,CAT,ORANYE);m.box(x,.16,z,.03,.05,.03,CAT,0xfff1b0,sub=0,g=1.)
for z in np.arange(-10.6,11,.75):
    if -1<z<3.4:continue
    x=pantai(z)-.12+rg.uniform(-.1,.1)
    if np.hypot(x,z)<13.4:m.cone(x,-.03,z,rg.uniform(.14,.26),rg.uniform(.10,.19),7,BTN,[0x8d8a80,0x77746c,0x9a978c][int(rg.integers(0,3))])
# ---------- galian serat optik dari pantai ke pusat jaringan ----------
RUTE=[(BM[0]-.3,BM[1]),(5.0,1.35),(3.0,1.35),(-.9,1.2),(-1.45,.2),(-1.5,-2.6),(-.9,-3.0),(.9,-3.3),(1.4,-5.2)]
for a,b in zip(RUTE[:-1],RUTE[1:]):
    a,b=np.array(a),np.array(b);v=b-a;L=np.hypot(*v);k=max(1,int(L/.55))
    for i in range(k):q=a+v*(i+.5)/k;m.box(q[0],.012,q[1],.07,.022,.07,CAT,0x7ff0e0,sub=0,g=1.)
d_,_,_=seg(X,Z,[(-1.45,.2),(-1.5,-2.6)]);p.lap(p.tex('dirt_aerial_02',1.6,srgb(132,96,66),kon=.9)*(.8+.4*p.n3)[...,None],ss(.24,.13,d_+(p.n3-.5)*.09));m.pipe([(-1.5,.04,.1),(-1.5,.04,-2.5)],.03,7,CAT,ORANYE)
s.pasang('exca',-.95,-1.0,pi,.9,0xf2b21a);gulung(-.95,.35,.24,.24,pi/2,0,ORANYE);[orang(x,z) for x,z in((-1.2,-.2),(-1.75,-1.6),(-1.2,-2.2))]
for z in(.1,-.7,-1.5,-2.3):m.cone(-1.15,0,z-.2,.035,.10,8,CAT,0xf06020)
# ---------- kampung bergaya Bali: tiang serat baru sampai sebagian kampung ----------
def candi(x,z,ry=0,k=1.):
    m.push(x,0,z,ry,k)
    for sgn in(-1,1):
        for i,(w,h) in enumerate(((.44,.16),(.36,.18),(.28,.18),(.20,.17),(.12,.20))):
            y=sum((.16,.18,.18,.17,.20)[:i]);m.box(sgn*(.22+w/2),y,0,w,h,.30-i*.035,BTU,0xb8714f,sub=0);m.box(sgn*(.22+w/2),y+h-.03,0,w+.06,.035,.34-i*.035,BTN,0x8b8a82,sub=0)
    m.pop()
candi(-4.0,2.75,0,.95);candi(-9.6,-3.3,0,.8)
def meru(x,z):  # pelinggih beratap tumpang
    m.box(x,0,z,.62,.20,.62,BTU,0xb8714f,sub=0);m.box(x,.20,z,.30,.42,.30,KYU,0x7a5030,sub=0)
    for i in range(4):m.cone(x,.62+i*.22,z,.44-i*.075,.20,4,CAT,0x2b2622)
meru(-5.3,-6.0)
RM=[]
def bebas(x,z):
    if np.hypot(x,z)>12.8 or x>-3.0:return False
    for P in JL[:3]:
        d,_,_=seg(np.float64(x),np.float64(z),halus(P))
        if d<.95:return False
    if -10.4<x<-3.8 and 4.7<z<10.4:return False
    if np.hypot(x+5.3,z+6.0)<1.0 or np.hypot(x+4.0,z-2.75)<1.2 or np.hypot(x+9.6,z+3.3)<1.0:return False
    return all(np.hypot(x-a,z-b)>1.12 for a,b in RM)
for t in range(9000):
    if len(RM)>=78:break
    x,z=rg.uniform(-12.8,-3.0),rg.uniform(-11.6,11.0)
    if bebas(x,z):
        RM.append((x,z));s.pasang(['rumah1','rumah2','rumah3','rumah1'][int(rg.integers(0,4))],x,z,rg.integers(0,4)*pi/2+rg.normal(0,.07),rg.uniform(.64,.80),[0xf6e6cc,0xf0d2b0,0xe9c49a,0xf4efe2,0xe8dcc0][int(rg.integers(0,5))])
def deret(P,jarak=1.45,off=.50):
    Q=halus(P);o=[];acc=0
    for a,b in zip(Q[:-1],Q[1:]):
        L=np.hypot(*(b-a));t=(b-a)/max(L,1e-6);u=0
        while u<L:
            if acc<=0:o.append(a+t*u+np.array([-t[1],t[0]])*off);acc=jarak
            u+=.1;acc-=.1
    return o
for tk,sambung in((deret([(-2.2,1.55),(-6,1.25),(-14,1.65)],1.45,.0),-8.6),(deret([(-2.4,-4.2),(-7,-4.0),(-12.6,-4.4)],1.45,-.46),-8.0)):
    tk=[q for q in tk if np.hypot(*q)<13.2]
    for i,q in enumerate(tk):
        m.cyl(q[0],0,q[1],.022,.015,.92,6,BTN,0xb3b0a8,nv=1)
        if q[0]>sambung:  # sudah tersambung: kabel, kotak pembagi menyala, sambungan ke rumah
            if i:kabel(m,(tk[i-1][0],.86,tk[i-1][1]),(q[0],.86,q[1]),.07,4,.007)
            m.box(q[0],.62,q[1]+.035,.08,.11,.05,CAT,0x23272b,sub=0);m.box(q[0],.68,q[1]+.064,.035,.025,.006,CAT,0x7ff0e0,sub=0,g=1.)
            for a,b in sorted(RM,key=lambda r:np.hypot(r[0]-q[0],r[1]-q[1]))[:2]:
                if np.hypot(a-q[0],b-q[1])<2.6:kabel(m,(q[0],.84,q[1]),(a,.46,b),.05,4,.004);s.lampu.append([a+.3,.5,b+.3,.4,2.4])
# ---------- lapangan gulungan kabel yang menunggu dipasang ----------
for j,zz in enumerate((6.2,7.1,8.0,8.9)):
    for i in range(7):
        if (i*3+j)%11==5:continue
        gulung(-9.3+i*.74,zz,.31,.34,0,0,0x23272b if (i+j)%4 else ORANYE)
for i in range(6):gulung(-9.0+i*.74,6.65,.26,.30,0,.55) if i%2==0 else None
for i in range(12):m.pipe([(-9.5,.05+(i//4)*.075,9.55+(i%4)*.085),(-7.0,.05+(i//4)*.075,9.55+(i%4)*.085)],.036,7,CAT,ORANYE if i%3 else 0x23272b)
for i in range(10):
    x=-4.6-(i%5)*.3;z=9.7+(i//5)*.28;m.cyl(x,0,z,.02,.015,.0001,4,CAT,0,nv=1) if False else m.pipe([(x-.12,.04,z),(x+.12,.9,z)],.016,5,BTN,0xb3b0a8) if False else m.pipe([(-6.6,.03+(i//5)*.05,9.5+(i%5)*.09),(-4.2,.03+(i//5)*.05,9.5+(i%5)*.09)],.022,6,BTN,0xb9b5ab)
pagar(m,[(-10.1,5.5),(-3.7,5.5),(-3.7,10.1),(-10.1,10.1),(-10.1,5.5)],.20);s.pasang('forklif',-4.3,6.5,pi,1.4);orang(-4.4,7.4);orang(-4.2,7.5,TOSKA)
# ---------- pusat sortir paket (jasa alih daya) ----------
gudang(m,2.0,4.3,1.9,4.6,.95,pi/2,0xeef0ea,0x3f7fa0,.28,.14,0)
for i in range(5):
    x=.2+i*.90;m.box(x,0,5.28,.58,.56,.02,LVR,0x78838a,sub=0);m.box(x,.60,5.42,.66,.035,.30,CAT,ORANYE,sub=0)
    if i<4:s.pasang('mobil',x+.05,5.95,pi/2,1.22,[0xffffff,ORANYE,0xffffff,ORANYE][i])
for i in range(16):
    x,z=.0+rg.uniform(0,4.3),5.42+rg.uniform(0,.16);m.box(x,0,z,.09,.08,.09,CAT,[0xb98a55,0xa8773f,0xc79b66][i%3],ry=rg.uniform(0,3),sub=0)
for x,z in((.5,5.62),(1.35,5.7),(2.2,5.55),(3.1,5.68),(3.75,5.6),(.9,6.45),(2.7,6.5),(4.4,5.9)):orang(x,z,ORANYE if x<3 else TOSKA)
for j in range(3):
    for i in range(12):
        if rg.random()<.9:motor(.1+i*.27,6.65+j*.24,pi/2+rg.normal(0,.05),ORANYE if (i+j)%5 else 0x2c5f96)
kantor(m,4.6,4.0,.95,1.6,2,0,0xf0ece2);[s.pasang('trukt',x,z,r,.6,0xe9e6de) for x,z,r in((4.5,6.4,pi/2),(-.6,3.2,0))]
# ---------- hidup: kendaraan, papan, lampu, pohon ----------
s.gerak+=[dict(o='mobil',p=[[-14,.04,2.0],[4.0,.04,2.0]],n=6,v=.85,k=.86,c=[0xf4f2ec,0xf08a1d,0x24282d,0x1f5f93,0xf4f2ec],w=.17),dict(o='lori',p=[[-2.2,.04,13.8],[-2.2,.04,-13.4]],n=3,v=.65,k=.8,c=[0xf4f2ec,0xf08a1d,0x1f5f93],w=.17),dict(o='mobil',p=[[-2.1,.04,7.7],[4.8,.04,7.7]],n=2,v=.7,k=1.1,c=[0xf08a1d,0xffffff],w=.11)]
papan_nama(s,1.6,9.7,0,2.9)
[s.tiang(x,z,1.0,1.0,5.0) for x,z in((-1.2,-3.6),(3.6,-4.3),(5.2,-7.0),(2.0,-9.0),(3.5,1.0),(.2,2.6),(5.2,3.0),(-.6,7.2),(4.9,7.2),(-3.9,5.8),(-9.9,8.0),(-5.6,2.5),(-11.0,2.6))]
s.lampu+=[[1.4,1.5,-4.6,1.3,4.5],[4.3,1.0,.9,.8,3.0],[2.0,1.4,6.0,1.4,4.5]]
def jauh(x,z):
    if x>pantai(z)-.55:return False
    if any(seg(np.float64(x),np.float64(z),halus(P))[0]<.6 for P in JL):return False
    if kotak(np.float64(x),np.float64(z),1.9,-6.8,8.2,7.4)<0 or kotak(np.float64(x),np.float64(z),2.3,5.2,6.6,5.6)<0 or kotak(np.float64(x),np.float64(z),4.4,0,3.4,3.2)<0:return False
    if kotak(np.float64(x),np.float64(z),-6.9,7.8,6.8,5.2)<0 or kotak(np.float64(x),np.float64(z),1.6,9.8,3.8,1.6)<0 or kotak(np.float64(x),np.float64(z),-1.3,-1.4,1.8,4.4)<0:return False
    if seg(np.float64(x),np.float64(z),RUTE)[0]<.8:return False
    return all(np.hypot(x-a,z-b)>.72 for a,b in RM)
n=0
for t in range(20000):
    if n>=230:break
    a=rg.uniform(0,2*pi);r=13.9*np.sqrt(rg.uniform(0,1));x,z=r*cos(a),r*sin(a);tepi=x>pantai(z)-2.2
    if jauh(x,z) and all(np.hypot(q[0]-x,q[2]-z)>.62 for q in s.pohon):
        s.pohon.append([x,-.05,z,rg.uniform(.9,1.3) if tepi else rg.uniform(.75,1.35),int(rg.choice([6,7])) if tepi else int(rg.choice([0,1,2,3,6,7])),rg.uniform(-1,1)]);n+=1
print('rumah',len(RM),'pohon',len(s.pohon));s.ekspor(7.2)
