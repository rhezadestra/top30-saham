# TOTL: gedung tinggi dalam pembangunan (inti, pelat, kolom, bekisting, derek menara) dan pusat data yang hampir rampung.
from situs import *
s=Situs('TOTL',3.6,223,N=64,K=2);m=s.m;rg=np.random.default_rng(4)
m.box(0,0,0,6.7,.06,5.7,TNH,0xe6d8c4,sub=1.2,tl=3.);cx,cz,w,d,fl,n=-1.05,-.35,3.1,3.1,.62,17
sisi=lambda o:[(cx-w/2-o,cz+d/2+o,cx+w/2+o,cz+d/2+o),(cx+w/2+o,cz+d/2+o,cx+w/2+o,cz-d/2-o),(cx+w/2+o,cz-d/2-o,cx-w/2-o,cz-d/2-o),(cx-w/2-o,cz-d/2-o,cx-w/2-o,cz+d/2+o)]
for k in range(n+1):
    y=.06+k*fl;m.box(cx,y,cz,w+(.1 if k<11 else 0),.085,d+(.1 if k<11 else 0),BTN,0xbdb8ac,bot=True,sub=1.1)
    if k<n:
        for i in range(4):
            for j in range(4):m.box(cx-w/2+.12+i*(w-.24)/3,y+.085,cz-d/2+.12+j*(d-.24)/3,.13,fl-.085,.13,BTN,0xb3aea2,top=False,sub=0)
    if k<7:  # lantai bawah sudah berkaca
        for q in sisi(.03):m.quad((q[0],y+.05,q[1]),(q[2],y+.05,q[3]),(q[2],y+fl+.05,q[3]),(q[0],y+fl+.05,q[1]),GLS,0xdfeef6,uv=(0,0,w/1.24,fl/1.24),sub=0)
    elif k<11:  # jaring pengaman
        for a,q in enumerate(sisi(.10)):
            if (k+a)%4==0:continue
            c=0x3f8f5f if k%2 else 0x3a7fb0;m.quad((q[0],y+.05,q[1]),(q[2],y+.05,q[3]),(q[2],y+fl-.02,q[3]),(q[0],y+fl-.02,q[1]),PLS,c,sub=0,tl=.4);m.quad((q[2],y+.05,q[3]),(q[0],y+.05,q[1]),(q[0],y+fl-.02,q[1]),(q[2],y+fl-.02,q[3]),PLS,c,sub=0,tl=.4)
    else:m.rail([(cx-w/2,y+.085,cz+d/2),(cx+w/2,y+.085,cz+d/2),(cx+w/2,y+.085,cz-d/2),(cx-w/2,y+.085,cz-d/2),(cx-w/2,y+.085,cz+d/2)],.14,.008,0xe0781c,.45)
top=.06+n*fl;m.box(cx,.06,cz,1.15,top+1.5,1.15,BTN,0xa8a397,sub=1.4)
for q in(-1,1):m.box(cx+q*.62,top+.55,cz,.06,.95,1.36,CAT,0xe0781c,sub=0);m.box(cx,top+.55,cz+q*.62,1.36,.95,.06,CAT,0xe0781c,sub=0)
for i in range(4):  # besi tulangan mencuat dan bekisting
    for j in range(4):
        x,z=cx-w/2+.12+i*(w-.24)/3,cz-d/2+.12+j*(d-.24)/3
        for a,b in((-.04,-.04),(.04,-.04),(.04,.04),(-.04,.04)):m.rod((x+a,top+.08,z+b),(x+a,top+.40,z+b),.007,KRT,0xffffff,3)
        if (i+j)%3==0:m.box(x,top+.085,z,.20,.42,.20,KYU,0xc9a46a,sub=0)
for i in range(6):m.box(cx-w/2+.3+i*.5,top+.085,cz+d/2-.35,.36,.05,.24,KYU,0xc9a46a,sub=0)
# hoist di muka gedung
m.lattice(cx-.3,.06,cz+d/2+.26,.09,.09,top-.6,22,.010,GAL,0xb9bdbf);m.box(cx-.52,4.6,cz+d/2+.26,.24,.34,.24,CAT,0xe0a322,sub=0);m.box(cx-.08,1.2,cz+d/2+.26,.24,.34,.24,CAT,0xe0a322,sub=0)
# derek menara: tiang rangka, putarannya digerakkan aplikasi
DM=[(.95,-1.9,top+3.4,0),(-2.95,1.35,top+1.2,1)]
for x,z,h,i in DM:
    m.box(x,0,z,.7,.12,.7,BTN,0xa9a69e,sub=0);m.lattice(x,.12,z,.12,.12,h,int(h/.42),.013,CAT,0xe0a322)
    for f in(.35,.68):m.beam((x,h*f,z),(cx+(w/2 if x>cx else -w/2),h*f,cz-(.9 if z<cz else -.9)),.05,.05,CAT,0xe0a322)
s.extra['derek']=[[x,round(h+.12,3),z,[4.6,3.8][i],i] for x,z,h,i in DM]
# pusat data hampir rampung
X0,Z0=1.95,.55;m.box(X0,.06,Z0,2.3,1.75,2.7,PNL,0xeef0f1,top=BTN,tcol=0xb9bcbd,sub=1.1);m.box(X0,1.81,Z0,2.34,.14,2.74,PNL,0xe4e7e8,top=False,sub=0);m.box(X0,.06,Z0+1.36,2.0,.22,.03,CAT,0x2f8fd0,sub=0)
for i in range(6):m.box(X0-.95+i*.38,.5,Z0+1.362,.08,1.05,.02,GLS,sub=0)
for i in range(3):
    for j in range(3):
        if i==2 and j==2:continue
        a,b=X0-.68+i*.68,Z0-.8+j*.72;m.box(a,1.84,b,.52,.20,.44,LVR,0xd4d8da,top=CAT,tcol=0xc6cbce,sub=0);[m.cyl(a+k,2.04,b,.10,.10,.03,10,GRT,0x2b2f32,nv=1) for k in(-.13,.13)]
for k in range(7):m.rod((X0+1.24,.06,Z0-1.3+k*.43),(X0+1.24,1.7,Z0-1.3+k*.43),.012,GAL,0xb9bdbf,4)
for y in(.55,1.05,1.55):m.rod((X0+1.24,y,Z0-1.3),(X0+1.24,y,Z0+1.3),.010,GAL,0xb9bdbf,3);m.box(X0+1.20,y,Z0,.10,.02,2.6,KYU,0xc9a46a,sub=0)
# pagar proyek, direksi keet, material, truk
for a,b in(((-3.3,2.75),(-.9,2.75)),((.1,2.75),(3.3,2.75)),((3.3,2.75),(3.3,-2.75)),((3.3,-2.75),(-3.3,-2.75)),((-3.3,-2.75),(-3.3,2.75))):
    a,b=np.array(a),np.array(b);L=np.hypot(*(b-a));c=(a+b)/2;m.box(c[0],.06,c[1],L,.36,.03,ATP,0xe9ebe6,ry=-np.arctan2(b[1]-a[1],b[0]-a[0]),sub=0)
for i,c in enumerate((0xe9ebe6,0x2f6ea8,0xe9ebe6)):s.pasang('kont40',2.55,-1.62,0,.95,c,.06+i*.225)
s.pasang('kontainer',1.5,-2.3,0,.95,0xe0781c,.06)
for i in range(4):m.pipe([(-2.9+i*.09,.10,1.95),(-2.9+i*.09,.10,2.6)],.036,5,KRT,0xffffff)
m.cone(-.35,.06,2.25,.30,.26,14,KRK,0xffffff);s.pasang('exca',-1.6,2.15,2.9,.62,0xf0b41c,.06);s.pasang('trukt',.55,2.15,.1,.62,0xf0b41c,.06);s.pasang('mobil',1.5,2.45,.1,.9,0xffffff,.06);s.pasang('mobil',2.1,2.45,.1,.9,0xc8412f,.06)
s.papan.append([1.7,.46,2.80,0,1.9]);m.box(1.7,.42,2.76,2.0,.66,.04,CAT,0xe4e5e2,sub=0);s.lampu+=[[-1.0,1.6,1.9,1.0,3.4],[1.9,2.6,2.2,.9,3.2],[cx,top+1.2,cz+.9,1.4,3.5],[1.0,3,-1.6,.7,3],[-2.6,2.2,2.0,.7,3]];s.ekspor(top+3.6,kota=True)
