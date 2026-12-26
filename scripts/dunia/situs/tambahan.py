# Bagian bersama situs ADES, AKRA, EMAS, INCO: tekstur cadangan, pekerja, pepohonan, perairan, tangki setengah jadi, derek.
import glob,cv2,plat
from situs import *
if not glob.glob(plat.RP+'*/leafy_grass/1k/*_diff_1k.jpg'):  # tanpa klon tekstur: petak CC0 diambil dari lembar bahan.webp
    _B=cv2.imread(ROOT+'bahan.webp');_P={'leafy_grass':16,'dirt_aerial_03':9,'dirt_aerial_02':9,'dirt':9,'gravel_floor_02':12,'aerial_asphalt_01':1,'concrete_floor_worn_001':0,'gravel_stones':8,
        'excavated_soil_wall':11,'rocks_ground_09':11,'aerial_ground_rock':11,'red_mud_stones':10,'red_laterite_soil_stones':10}
    def _cari(n):
        f='/tmp/tex_%s.png'%n;j,i=divmod(_P[n],6);cv2.imwrite(f,_B[j*512:j*512+512,i*512:i*512+512]);return f
    plat.cari=_cari
PUTIH=0xf4f4ef;KUNING=0xf2b21a;ORANYE=0xf08a1d;MERAH=0xc8412f;BIRU=0x1f5f93
def kt(x,z,cx,cz,w,d):return abs(x-cx)<w/2 and abs(z-cz)<d/2
def dasar(s,tanah=(164,144,112),rumput=(106,118,60),k=.6):
    p=s.p;p.dasar(p.tex('leafy_grass',2.4,srgb(*rumput),kon=.9)*(.74+.5*p.n1)[...,None]);p.lap(p.tex('dirt_aerial_03',4.,srgb(*tanah),kon=.8)*(.82+.36*p.n1)[...,None],ss(.56,.72,p.n1*.6+p.n2*.4)*k);return p
def orang(m,x,z,c=ORANYE,y=0):  # pekerja kecil berompi
    for d in(-.016,.016):m.box(x+d,y,z,.022,.07,.026,CAT,0x2c3540,sub=0)
    m.box(x,y+.07,z,.07,.075,.045,CAT,c,sub=0);m.cyl(x,y+.145,z,.024,.022,.045,7,CAT,0xc89572,nv=1);m.cyl(x,y+.186,z,.028,.012,.02,7,CAT,0xf2c318,nv=1)
def hutan(s,n,ok,rg,h=(.75,1.35),J=(0,1,2,3,5,6),jarak=.62,r1=.99,dekat=.75):
    R=[(a[0],a[2]) for o,L in s.inst.items() if o.startswith('rumah') or o in('ruko','musala') for a in L];k=0
    for t in range(n*90):
        if k>=n:break
        a=rg.uniform(0,2*pi);r=s.R*r1*np.sqrt(rg.uniform(0,1));x,z=r*cos(a),r*sin(a)
        if not ok(x,z) or any(np.hypot(q[0]-x,q[2]-z)<jarak for q in s.pohon) or any(np.hypot(q[0]-x,q[1]-z)<dekat for q in R):continue
        s.pohon.append([x,s.y(x,z)-.05,z,rg.uniform(*h),int(rg.choice(J)),rg.uniform(-1,1)]);k+=1
def jauh_jalan(JL,w=.6):
    H=[halus(P) for P in JL]
    return lambda x,z:all(seg(np.float64(x),np.float64(z),P)[0]>=w for P in H)
def kampung(s,n,ok,rg,jarak=1.12,W=(0xf6e6cc,0xf0d2b0,0xe9c49a,0xf4efe2,0xe8dcc0),x0=-13,x1=13,z0=-13,z1=13):
    RM=[]
    for t in range(12000):
        if len(RM)>=n:break
        x,z=rg.uniform(x0,x1),rg.uniform(z0,z1)
        if np.hypot(x,z)>s.R*.92 or not ok(x,z) or any(np.hypot(x-a,z-b)<jarak for a,b in RM):continue
        RM.append((x,z));s.pasang(['rumah1','rumah2','rumah3','rumah1'][int(rg.integers(0,4))],x,z,rg.integers(0,4)*pi/2+rg.normal(0,.07),rg.uniform(.62,.78),int(W[int(rg.integers(0,len(W)))]))
    return RM
def laut(p,pt,dangkal=(72,162,156),dalam=(18,66,92),pasir=True):
    """pt: jarak bertanda ke garis pantai (positif = air)"""
    if pasir:p.lap(p.tex('dirt',2.2,srgb(214,194,150),kon=.7)*(.9+.2*p.n2)[...,None],ss(-1.1,-.75,pt+(p.n2-.5)*.4))
    dl=ss(-.05,3.6,pt)[...,None];air=srgb(*dangkal)*(1-dl)+srgb(*dalam)*dl;p.lap(air*(.92+.16*p.n2)[...,None],ss(-.05,.12,pt));p.lap(srgb(236,240,232)*np.ones(3),ss(.14,.02,np.abs(pt-.05+(p.n3-.5)*.22))*.8)
def rangka_tangki(m,x,z,r,h,isi=.5,y=0):
    """tangki setengah jadi: fondasi, cincin pelat baru sebagian, perancah"""
    m.cyl(x,y,z,r+.14,r+.14,.08,28,BTN,0xb9b6ad,nv=1);m.cyl(x,y+.08,z,r,r,h*isi,28,CAT,0xa9744f,False);m.cyl(x,y+.08+h*isi,z,r+.01,r+.01,.02,28,CAT,0x8d959b,False,nv=1)
    for i in range(14):
        a=i/14*2*pi;q=(x+cos(a)*(r+.07),z+sin(a)*(r+.07));m.rod((q[0],y,q[1]),(q[0],y+h*1.05,q[1]),.008,GAL,0xaab0b4,3);b=(i+1)/14*2*pi;u=(x+cos(b)*(r+.07),z+sin(b)*(r+.07))
        for f in(.5,.95):m.rod((q[0],y+h*f,q[1]),(u[0],y+h*f,u[1]),.006,GAL,0xe0b020,3)
def derek(m,x,z,h=3.2,l=2.6,ry=0,col=KUNING):
    m.push(x,0,z,ry);m.box(0,0,0,.6,.14,.6,BTN,0xb9b5ab,sub=0);m.lattice(0,.14,0,.14,.14,h,12,.012,CAT,col);m.box(0,h+.14,0,.34,.24,.3,CAT,col,sub=0);m.truss((0,h+.42,0),(l,h+.42,0),.14,.16,10,.008,CAT,col);m.truss((0,h+.42,0),(-l*.34,h+.42,0),.14,.16,4,.008,CAT,col);m.box(-l*.34,h+.2,0,.34,.22,.28,BTN,0x8c8a83,sub=0)
    m.rod((l*.72,h+.38,0),(l*.72,h*.45,0),.005,GAL,0x33363a,3);m.box(l*.72,h*.42,0,.3,.05,.12,CAT,0x6d7a80,sub=0);m.pop()
