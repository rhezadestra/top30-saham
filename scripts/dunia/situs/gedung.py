# Gedung kota: 16 model berfasad foto (ambientCG), balkon dan atap nyata, naungan dipanggang. Keluaran data/dunia/gedung.json
from kit import *
import time
F0=25;KG,HJ,PT,KS,BP,BA,BK,SR,HT,PL,MR,AB=range(25,37)   # kaca gelap, kaca hijau, pita, kisi beton, batu pilar, bata terang, bata tua, sirip, hitam, plester, merah kisi, batu abu
UF={KG:(3.0,3.0,16),HJ:(3.6,3.6,32),PT:(2.4,2.4,14),KS:(4.8,4.8,16),BP:(3.6,3.6,12),BA:(1.92,1.92,6),BK:(1.92,1.92,6),SR:(3.6,3.6,16),HT:(2.4,2.4,16),PL:(3.6,3.6,8),MR:(4.8,4.8,16),AB:(1.92,1.92,6)}
TL.update({k:v[0] for k,v in UF.items()})
def seg8(w,d,c,x=0,z=0):
    a,b=w/2,d/2;P=[(-a+c,b),(a-c,b),(a,b-c),(a,-b+c),(a-c,-b),(-a+c,-b),(-a,-b+c),(-a,b-c)] if c>0 else [(-a,b),(a,b),(a,-b),(-a,-b)];return [(x+p,z+q) for p,q in P]
def oval(a,b,n,x=0,z=0,t0=0,t1=2*pi):return [(x+a*cos(-t),z+b*sin(-t)) for t in np.linspace(t0,t1,n,endpoint=abs(t1-t0)<6.28)]
def putar(P,r):c,q=cos(r),sin(r);return [(x*c-z*q,x*q+z*c) for x,z in P]
def dinding(m,P,Q,y0,y1,lay,col=0xffffff,yb=None,cat=0.,sub=2.4,rapat=True,lewat=()):
    """selubung prisma dari denah P (bawah) ke Q (atas), urutan titik berlawanan jarum jam dari atas dilihat ke -y; fasad dibulatkan ke bilangan ruang utuh"""
    n=len(P);yb=y0 if yb is None else yb;ac=0.
    for i in range(n):
        if i in lewat:continue
        a,b,c,d=P[i],P[(i+1)%n],Q[(i+1)%n],Q[i];L=np.hypot(b[0]-a[0],b[1]-a[1])
        if L<1e-5:continue
        if lay>=F0:
            tw,th,k=UF[lay];nb=max(1,round(L/tw*k))/k if rapat else L/tw;m.quad((a[0],y0,a[1]),(b[0],y0,b[1]),(c[0],y1,c[1]),(d[0],y1,d[1]),lay,col,uv=(ac,-(y1-yb)/th,ac+nb,-(y0-yb)/th),sub=sub,cat=1.);ac+=nb
        else:m.quad((a[0],y0,a[1]),(b[0],y0,b[1]),(c[0],y1,c[1]),(d[0],y1,d[1]),lay,col,sub=sub,cat=cat)
def tutup(m,P,y,lay=BTN,col=0xbfc1be,tl=None):
    c=np.mean(P,0);t=tl or TL[lay];V=[(c[0],y,c[1])]+[(q[0],y,q[1]) for q in P];n=len(P);m.raw(V,[(0,1,0)]*(n+1),[(v[0]/t,v[2]/t) for v in V],[(0,i+1,(i+1)%n+1) for i in range(n)],lay,col)
def badan(m,P,y0,y1,lay,col=0xffffff,Q=None,par=.10,pc=0xd6d6d2,atap=0xc2c4c2,cat=0.,yb=None,sub=2.4):
    """badan gedung + sandaran atap + lantai atap"""
    Q=Q or P;dinding(m,P,Q,y0,y1,lay,col,yb,cat,sub)
    if par:
        c=np.mean(Q,0);I=[(c[0]+(x-c[0])*(1-.035),c[1]+(z-c[1])*(1-.035)) for x,z in Q];O=[(c[0]+(x-c[0])*1.012,c[1]+(z-c[1])*1.012) for x,z in Q];dinding(m,O,O,y1-.05,y1+par,CAT,pc,sub=0);n=len(Q)
        for i in range(n):a,b,p,q=O[i],O[(i+1)%n],I[(i+1)%n],I[i];m.quad((a[0],y1+par,a[1]),(b[0],y1+par,b[1]),(p[0],y1+par,p[1]),(q[0],y1+par,q[1]),CAT,pc,sub=0);m.quad((p[0],y1,p[1]),(q[0],y1,q[1]),(q[0],y1+par,q[1]),(p[0],y1+par,p[1]),CAT,pc,sub=0)
        tutup(m,I,y1,BTN,atap)
    else:tutup(m,Q,y1,BTN,atap)
def mesin(m,x,z,w,d,y,rg,n=5,rumah=True):
    """isi atap: rumah lift, pendingin, menara pendingin, tangki, pipa"""
    if rumah:h=rg.uniform(.26,.44);m.box(x,y,z,w*.42,h,d*.36,PNL,0xc9cccc,top=BTN,tcol=0x8b8d8c,sub=0);m.box(x+w*.05,y+h,z,w*.14,.12,d*.14,LVR,0xaab0b3,sub=0);m.rod((x-w*.12,y+h,z),(x-w*.12,y+h+.7,z),.010,GAL,0xb9bdbf,4)
    for i in range(n):
        a,b=rg.uniform(-.40,.40)*w,rg.uniform(-.40,.40)*d
        if rumah and abs(a)<w*.27 and abs(b)<d*.25:b=(d*.34)*(1 if b>0 else -1)
        t=rg.integers(0,3)
        if t==0:m.box(x+a,y,z+b,.30,.16,.20,LVR,0xc4c9cb,top=CAT,tcol=0xb4babc,sub=0);[m.cyl(x+a+k,y+.16,z+b,.06,.06,.02,8,GRT,0x2b2e31,nv=1) for k in(-.075,.075)]
        elif t==1:m.cyl(x+a,y,z+b,.10,.10,.18,10,CAT,0xd4d7d8,nv=1)
        else:m.box(x+a,y,z+b,.22,.10,.34,CAT,0xb9bfc2,sub=0)
    m.box(x-w*.30,y,z+d*.10,.05,.05,d*.5,GAL,0xa5abad,sub=0)
def heli(m,x,z,y,r):
    m.cyl(x,y,z,r*.5,r*.5,.12,10,BTN,0x9a9c9a,False,nv=1);m.cyl(x,y+.12,z,r,r,.05,22,GAL,0x9aa0a3,True,ASP,0x5f7a68,1)
    for k in(-1,1):m.box(x+k*r*.28,y+.172,z,r*.12,.004,r*.9,CAT,0xf4f4ee,sub=0)
    m.box(x,y+.172,z,r*.5,.004,r*.12,CAT,0xf4f4ee,sub=0)
    for i in range(14):a,b=i/14*2*pi,(i+1)/14*2*pi;m.beam((x+cos(a)*r*.86,y+.174,z+sin(a)*r*.86),(x+cos(b)*r*.86,y+.174,z+sin(b)*r*.86),.04,.004,CAT,0xf0c640,cap=False)
def kaki(m,P,h,lay=HT,col=0xffffff,ledge=.10,lc=0xd9d7d0):
    """podium berkaca dengan talang dan kanopi"""
    dinding(m,P,P,0,h,lay,col,sub=1.2);c=np.mean(P,0);O=[(c[0]+(x-c[0])*1.05,c[1]+(z-c[1])*1.05) for x,z in P];dinding(m,O,O,h,h+ledge,PLS,lc,sub=0);tutup(m,O,h+ledge,KRK,0xb9b6ac);n=len(P)
    for i in range(n):a,b,p,q=P[i],P[(i+1)%n],O[(i+1)%n],O[i];m.quad((q[0],h,q[1]),(p[0],h,p[1]),(b[0],h,b[1]),(a[0],h,a[1]),PLS,0x9a9890,sub=0)
def pilar(m,P,y0,y1,w,col=0xe9e8e2,Q=None):
    Q=Q or P
    for (a,b),(c,d) in zip(P,Q):m.sweep([(a,y0,b),(c,y1,d)],[(-w/2,w/2),(w/2,w/2),(w/2,-w/2),(-w/2,-w/2)],PNL,col,cap=True)
def sirip(m,P,y0,y1,step,dep,w=.025,col=0xdfe2e2,Q=None,lay=CAT):
    Q=Q or P;n=len(P)
    for i in range(n):
        a,b,c,d=[np.array(q) for q in(P[i],P[(i+1)%n],Q[(i+1)%n],Q[i])];L=np.hypot(*(b-a));k=max(1,round(L/step));t=(b-a)/max(L,1e-6);o=np.array([-t[1],t[0]])*-1
        mid=np.mean(P,0)
        if np.dot(o,(a+b)/2-mid)<0:o=-o
        for j in range(k+1):
            u=j/k;p=a+(b-a)*u;q=d+(c-d)*u;e=t*w/2;f=o*dep
            m.quad((p[0]-e[0]+f[0],y0,p[1]-e[1]+f[1]),(p[0]+e[0]+f[0],y0,p[1]+e[1]+f[1]),(q[0]+e[0]+f[0],y1,q[1]+e[1]+f[1]),(q[0]-e[0]+f[0],y1,q[1]-e[1]+f[1]),lay,col,sub=0)
            m.quad((p[0]+e[0]+f[0],y0,p[1]+e[1]+f[1]),(p[0]+e[0],y0,p[1]+e[1]),(q[0]+e[0],y1,q[1]+e[1]),(q[0]+e[0]+f[0],y1,q[1]+e[1]+f[1]),lay,col,sub=0);m.quad((p[0]-e[0],y0,p[1]-e[1]),(p[0]-e[0]+f[0],y0,p[1]-e[1]+f[1]),(q[0]-e[0]+f[0],y1,q[1]-e[1]+f[1]),(q[0]-e[0],y1,q[1]-e[1]),lay,col,sub=0)
def jidar(m,P,y,h=.30,col=0x8d9498,k=1.004):c=np.mean(P,0);O=[(c[0]+(x-c[0])*k,c[1]+(z-c[1])*k) for x,z in P];dinding(m,O,O,y,y+h,LVR,col,sub=0)
def suar(m,x,y,z):m.dome(x,y,z,.035,.035,8,3,CAT,0xff3a24,True)
def pusat(P,k):c=np.mean(P,0);return [(c[0]+(x-c[0])*k,c[1]+(z-c[1])*k) for x,z in P]
# ---------- menara ----------
def kaca1():   # menara kaca sudut terpotong, layar mahkota, dua lantai mesin
    m=Mesh();rg=np.random.default_rng(1);B=seg8(4.7,4.7,.5);kaki(m,B,1.2);P=seg8(3.6,3.6,.55);y0,h=1.3,17.
    for a,b in((y0,6.7),(7.0,12.4),(12.7,16.3)):dinding(m,P,P,a,b,KG,0xffffff,y0)
    for y in(6.7,12.4):jidar(m,P,y);
    badan(m,P,16.3,16.31,KG,par=0);dinding(m,P,P,16.3,h+.35,KG,0xe8f0f2,y0);I=pusat(P,.985);dinding(m,I[::-1],I[::-1],16.3,h+.35,CAT,0x9ea6aa,sub=0);mesin(m,0,0,3.0,3.0,16.31,rg,7);sirip(m,P,y0,h+.35,.72,.05,.022,0xc4cacc);suar(m,1.2,h+.42,1.2);return m,(3.6,h,3.6)
def kaca2():   # dua badan kaca bergeser, atap miring
    m=Mesh();rg=np.random.default_rng(2);kaki(m,seg8(4.8,4.6,.3),1.0);y0=1.1
    for x,z,w,d,hh,s,lay in((-.62,-.15,2.2,3.3,17.,1,KG),(1.0,.25,1.5,2.7,14.4,-1,HJ)):
        P=seg8(w,d,0,x,z);t=.95;ys=[hh-(t if s>0 else 0),hh-(0 if s>0 else t)]
        # sisi depan, kanan, belakang, kiri dengan puncak miring sepanjang x
        (a,b,c,e)=P;yl,yr=(hh,hh-t) if s>0 else (hh-t,hh);tw,th,k=UF[lay];L=round(w/tw*k)/k;D=round(d/tw*k)/k;v=lambda y:-(y-y0)/th
        for p,q,yp,yq,l in((a,b,yl,yr,L),(b,c,yr,yr,D),(c,e,yr,yl,L),(e,a,yl,yl,D)):
            n=7
            for i in range(n):f0,f1=i/n,(i+1)/n;A=lambda f,yy:y0+(yy-y0)*f;V=[(p[0],A(f0,yp),p[1]),(q[0],A(f0,yq),q[1]),(q[0],A(f1,yq),q[1]),(p[0],A(f1,yp),p[1])];nn=np.cross(np.subtract(V[1],V[0]),np.subtract(V[3],V[0]));m.raw(V,[nn]*4,[(0,v(V[0][1])),(l,v(V[1][1])),(l,v(V[2][1])),(0,v(V[3][1]))],[(0,1,2),(0,2,3)],lay,0xffffff,0,1.)
        V=[(a[0],yl-.12,a[1]),(b[0],yr-.12,b[1]),(c[0],yr-.12,c[1]),(e[0],yl-.12,e[1])];nn=np.cross(np.subtract(V[1],V[0]),np.subtract(V[3],V[0]));m.raw(V,[nn]*4,[(0,0),(w/1.3,0),(w/1.3,d/1.3),(0,d/1.3)],[(0,1,2),(0,2,3)],GLS,0xdfe9ec)
        [m.box(x-(w/2+.02)*s,y0,z+k*(d/2-.07),.09,(hh-y0)+.22,.14,PNL,0xe6e6e1,sub=2.4) for k in(-1,1)];m.box(x-(w/2+.02)*s,hh-.10,z,.09,.30,d,PNL,0xe6e6e1,sub=0);sirip(m,seg8(w,d,0,x,z),y0,hh-t-.05,.60,.045,.02,0xb9c2c5);jidar(m,P,y0+(hh-y0)*.52,.28)
    m.box(.02,y0,-.1,.35,15.0,2.2,KG,0xffffff,sub=0,top=BTN,tcol=0x9a9c9a);return m,(3.8,17.,3.5)
def puntir():  # menara berputar
    m=Mesh();rg=np.random.default_rng(3);kaki(m,oval(2.75,2.75,28),1.1,HT);y0,h=1.2,22.;N=34;tw=1.25;f=lambda k:putar(seg8(3.5*(1-.10*(k/N)),3.5*(1-.10*(k/N)),.55*(1-.1*k/N)),k/N*tw)
    for k in range(N):dinding(m,f(k),f(k+1),y0+(h-y0)*k/N,y0+(h-y0)*(k+1)/N,KG,0xffffff,y0,sub=0)
    T=f(N);dinding(m,T,T,h,h+.4,KG,0xffffff,y0,sub=0);dinding(m,pusat(T,.98)[::-1],pusat(T,.98)[::-1],h,h+.4,CAT,0x9ea6aa,sub=0);tutup(m,T,h);mesin(m,0,0,2.3,2.3,h,rg,4);m.rod((0,h+.3,0),(0,h+2.2,0),.03,GAL,0xd0d4d6,6);suar(m,0,h+2.22,0)
    for i in range(0,8):  # rusuk putih mengikuti puntiran
        m.sweep([(f(k)[i][0]*1.006,y0+(h-y0)*k/N,f(k)[i][1]*1.006) for k in range(0,N+1)],[(-.03,.03),(.03,.03),(.03,-.03),(-.03,-.03)],CAT,0xd7dcdd,cap=False)
    return m,(3.6,h,3.6)
def tirus():   # meruncing dengan puncak kisi
    m=Mesh();kaki(m,seg8(4.9,4.9,.9),1.4,PT);y0,h=1.5,18.6;P=seg8(3.7,3.7,.8);Q=seg8(2.5,2.5,.54);L=lambda f:seg8(3.7-1.2*f,3.7-1.2*f,.8-.26*f)
    for k in range(8):dinding(m,L(k/8),L((k+1)/8),y0+(h-y0)*k/8,y0+(h-y0)*(k+1)/8,HJ,0xffffff,y0,sub=0)
    for f in(.33,.66):jidar(m,L(f),y0+(h-y0)*f-.12,.26,k=1.012)
    sirip(m,P,y0,h+1.0,.62,.05,.024,0xe4e6e4,Q=Q);tutup(m,Q,h);C=pusat(Q,.72)
    for k in range(5):R=pusat(Q,.86-.13*k);dinding(m,R,R,h+k*.34,h+(k+1)*.34,GLS if k%2==0 else CAT,0xe9eeee,sub=0);tutup(m,R,h+(k+1)*.34,CAT,0xc9cdce)
    m.cyl(0,h+1.7,0,.09,.012,3.0,8,GAL,0xe2e5e6,nv=2);suar(m,0,h+4.72,0);return m,(3.7,h,3.7)
def bulat():   # silinder berpita
    m=Mesh();rg=np.random.default_rng(5);kaki(m,oval(2.45,2.45,30),1.1,HT);y0,h=1.2,13.;P=oval(1.95,1.95,36);tw,th,k=UF[PT];n=36;U=round(2*pi*1.95/tw*k)/k;N=5
    for j in range(N):
        a,b=y0+(h-y0)*j/N,y0+(h-y0)*(j+1)/N;V=[];Nn=[];W=[];F=[]
        for y in(a,b):
            for i in range(n+1):t=-i/n*2*pi;V.append((cos(t)*1.95,y,sin(t)*1.95));Nn.append((cos(t),0,sin(t)));W.append((i/n*U,-(y-y0)/th))
        for i in range(n):F+=[(i,i+1,n+2+i),(i,n+2+i,n+1+i)]
        m.raw(V,Nn,W,F,PT,0xffffff,0,1.)
    for y in np.arange(y0+.30,h,.30):m.cyl(0,y-.035,0,1.985,1.985,.05,36,CAT,0xe9eae7,False,nv=1)
    m.cyl(0,h,0,2.0,2.0,.35,36,PNL,0xe3e4e0,False,nv=1);m.cyl(0,h,0,1.9,1.9,.02,30,BTN,0x8d8f8d,nv=1);mesin(m,0,0,2.3,2.3,h+.02,rg,5);heli(m,.0,.0,h+.42,.95);return m,(3.9,h,3.9)
def deco():    # bertingkat dengan sirip batu
    m=Mesh();rg=np.random.default_rng(6);kaki(m,seg8(4.4,4.4,0),1.2,BP);y=1.3
    for w,hh in((3.8,8.8),(3.0,13.4),(2.15,16.6)):P=seg8(w,w,.22);badan(m,P,y,hh,SR,yb=1.3,par=.16,pc=0xcfc4a8);pilar(m,seg8(w+.04,w+.04,.0),y,hh+.28,.16,0xd6ccb4);y=hh
    P=seg8(1.4,1.4,.2);badan(m,P,16.6,17.6,LVR,0xb9b09a,par=.12,pc=0xcfc4a8);m.cone(0,17.7,0,.62,1.5,8,CAT,0x6f8f88);m.cyl(0,19.1,0,.05,.01,2.4,6,GAL,0xe2e5e6,nv=1);suar(m,0,21.5,0);return m,(3.9,17.,3.9)
def kisi():    # lempeng beton berkisi
    m=Mesh();rg=np.random.default_rng(7);kaki(m,seg8(4.3,3.4,0),1.0,HT,ledge=.12);P=seg8(3.6,2.5,0);badan(m,P,1.12,13.,KS,yb=1.12,par=.22,pc=0xc9c6bc);pilar(m,[(x*1.0,z) for x,z in seg8(3.66,2.56,0)],1.1,13.22,.13,0xcfccc3)
    for x in(-1.83,1.83):m.box(x,1.12,0,.05,12.1,.9,PNL,0xd4d1c8,sub=2.4)
    mesin(m,0,0,3.0,2.0,13.,rg,7);return m,(3.6,13.,2.5)
def merah():   # menara kisi merah bata
    m=Mesh();rg=np.random.default_rng(8);kaki(m,seg8(4.2,4.2,.2),1.1,HT);P=seg8(3.2,3.2,.35);badan(m,P,1.2,15.,MR,yb=1.2,par=.25,pc=0xb9b4a8);jidar(m,P,8.1,.34);mesin(m,0,0,2.5,2.5,15.,rg,6);heli(m,0,.2,15.5,.8);return m,(3.2,15.,3.2)
def batu():    # kantor bata menengah dengan pelipit
    m=Mesh();rg=np.random.default_rng(9);P=seg8(3.3,2.9,0);dinding(m,P,P,0,.62,BP,0xffffff,sub=1.2);m.box(0,.62,0,3.44,.08,3.04,PLS,0xd8d2c4,sub=0);badan(m,P,.70,7.74,BA,yb=.70+.16,par=.24,pc=0xd8d0c0);m.box(0,7.60,0,3.50,.12,3.10,PLS,0xddd6c8,sub=0,top=False,bot=True);Q=seg8(2.3,2.0,0,.1,-.1);badan(m,Q,7.74,9.02,BK,yb=7.74,par=.16,pc=0xd8d0c0);mesin(m,.1,-.1,1.9,1.6,9.02,rg,4);[m.box(x,.36,1.52,.7,.05,.26,ATP,0x7a3b2f,sub=0) for x in(-1.0,0,1.0)];return m,(3.3,9.,2.9)
def batu2():   # kantor batu tua
    m=Mesh();rg=np.random.default_rng(10);P=seg8(3.0,3.0,0);dinding(m,P,P,0,.75,BP,0xffffff,sub=1.2);m.box(0,.75,0,3.14,.09,3.14,PLS,0xc9c2b4,sub=0);badan(m,P,.84,8.52,AB,yb=1.0,par=.22,pc=0xb9b4a9);m.box(0,8.36,0,3.2,.12,3.2,PLS,0xc4beb1,sub=0,top=False,bot=True);mesin(m,0,0,2.4,2.4,8.52,rg,7);m.cyl(.9,8.52,-.8,.22,.22,.55,12,KYU,0x8a6a4a,nv=1);m.cone(.9,9.07,-.8,.25,.18,12,ATP,0x6f6a62);return m,(3.0,8.5,3.0)
def balkon(m,x,y,z,ry,w,d,cs,cr,kaca=False):
    m.push(x,y,z,ry);m.box(0,-.035,d/2,w,.04,d,PLS,cs,sub=0,bot=True,sides='flr')
    if kaca:m.box(0,.005,d-.012,w-.01,.105,.012,GLS,0xdfeaec,sub=0,sides='fb')
    else:m.box(0,.005,d-.012,w,.10,.022,PLS,cr,sub=0);[m.box(k*(w/2-.011),.005,d/2,.022,.10,d,PLS,cr,sub=0) for k in(-1,1)]
    m.pop()
def jendela(m,x,y,z,ry,L):
    m.push(x,y,z,ry)
    for a,b,w,h in L:m.quad((a-w/2,b,.004),(a+w/2,b,.004),(a+w/2,b+h,.004),(a-w/2,b+h,.004),GLS,0xffffff,sub=0,uv=((a*3.7)%4*.25,(y*3.33)%4*.25,(a*3.7)%4*.25+.25,(y*3.33)%4*.25+.25))
    m.pop()
def apart(w,d,h,sd,cw,cs,cr,gl):   # menara hunian: tiap lantai berbalkon
    m=Mesh();rg=np.random.default_rng(sd);kaki(m,seg8(w+.9,d+.9,0),.85,HT,lc=cw);y0=.95;f=.32;n=int((h-y0)/f);h=y0+n*f;P=seg8(w,d,0);dinding(m,P,P,y0,h,PLS,cw,sub=2.);m.box(0,y0,0,w*.24,h-y0+.55,d+.10,PLS,cs,sub=2.,top=BTN,tcol=0x9a9b98);tutup(m,P,h);dinding(m,pusat(P,1.015),pusat(P,1.015),h-.04,h+.14,PLS,cs,sub=0);dinding(m,pusat(P,.97)[::-1],pusat(P,.97)[::-1],h,h+.14,PLS,cs,sub=0)
    for k in range(n):
        y=y0+k*f+.04
        for s in(0,pi):
            for q in(-1,1):
                bx=q*w*.31;z=d/2;c,e=cos(s),sin(s);balkon(m,bx*c+z*e,y,-bx*e+z*c,s,w*.32,.17,cs,cr,gl)
                if (k+int(q)+2)%1==0:jendela(m,bx*c+z*e,y,-bx*e+z*c,s,[(-w*.085,.01,w*.13,.23),(w*.075,.01,w*.13,.23)])
            jendela(m,(d/2+.05)*sin(s),y,(d/2+.05)*cos(s),s,[(-w*.06,.08,w*.07,.13),(w*.06,.08,w*.07,.13)])
        for s in(pi/2,-pi/2):
            c,e=cos(s),sin(s);z=w/2;jendela(m,z*e,y,z*c,s,[(-d*.30,.07,d*.13,.15),(-d*.10,.07,d*.10,.15),(d*.10,.07,d*.10,.15),(d*.30,.07,d*.13,.15)])
            if rg.random()<.8:a=rg.choice([-.2,.2,0])*d;m.box(z*e*1.03-a*0,y+.02,a,.07,.075,.10,LVR,0xd4d6d6,sub=0) if abs(e)>.5 else None
    mesin(m,0,0,w*.8,d*.7,h,rg,4,False);m.box(0,h,0,w*.5,.42,d*.4,PLS,cs,sub=0,top=BTN,tcol=0x9a9b98);[m.cyl(x,h+.42,0,.13,.13,.24,10,CAT,0xd9dcdc,nv=1) for x in(-.2,.15)];return m,(w,h,d)
apart1=lambda:apart(2.7,2.7,12.6,11,0xe9e2d4,0xf4f1ea,0xe9e2d4,False)
apart2=lambda:apart(2.1,3.6,9.2,12,0xd9c4a6,0xf0ebe0,0xb98f6a,False)
apart3=lambda:apart(3.0,2.5,15.6,13,0xe6e8e8,0xf6f6f3,0xffffff,True)
def hotel():   # bangunan lengkung berbalkon
    m=Mesh();rg=np.random.default_rng(14);n=16;T=np.linspace(pi*.14,pi*.86,n+1);R0,R1=3.3,2.35;cz=-2.6;h=6.8;f=.34;kaki(m,[(x*1.0,z) for x,z in seg8(5.2,3.2,.5,0,.1)],.95,HT)
    O=[(cos(t)*R0*.95,cz+sin(t)*R0) for t in T];I=[(cos(t)*R1*1.02,cz+sin(t)*R1) for t in T];P=O[::-1]+I;y0=1.05;dinding(m,P,P,y0,h,PLS,0xeee8dc,sub=0);tutup_l=[(O[i],O[i+1],I[i+1],I[i]) for i in range(n)]
    for a,b,c,d in tutup_l:m.quad((b[0],h,b[1]),(a[0],h,a[1]),(d[0],h,d[1]),(c[0],h,c[1]),BTN,0x96989a,sub=0)
    k=int((h-y0)/f)
    for j in range(k):
        y=y0+j*f+.03
        for i in range(n):
            a,b=np.array(O[i+1]),np.array(O[i]);c=(a+b)/2;t=b-a;L=np.hypot(*t);ry=-np.arctan2(t[1],t[0]);balkon(m,c[0],y,c[1],ry,L*.97,.15,0xf6f3ec,0xffffff,True);jendela(m,c[0],y,c[1],ry,[(0,.01,L*.78,.25)])
    for a,b in((0,1),):m.box(0,h,cz+(R0+R1)/2+.1,1.6,.55,.6,PNL,0xe4e4df,sub=0,top=BTN,tcol=0x8f9190)
    return m,(5.0,h,3.0)
def kantor2(): # kantor rendah
    m=Mesh();rg=np.random.default_rng(15);P=seg8(3.0,2.4,0);dinding(m,P,P,0,.5,HT,sub=1.2);badan(m,P,.5,3.2,PL,0xf4ecdc,yb=.5,par=.16,pc=0xd9d3c6);Q=seg8(1.4,2.0,0,-.6,0);badan(m,Q,3.2,4.1,PL,0xf4ecdc,yb=3.2,par=.12,pc=0xd9d3c6);mesin(m,.7,0,1.2,1.8,3.2,rg,5,False);m.box(0,.46,1.3,1.4,.05,.34,CAT,0x5d6a72,sub=0);return m,(3.0,3.2,2.4)
def kantor3():
    m=Mesh();rg=np.random.default_rng(16);P=seg8(2.4,3.0,0);badan(m,P,0,4.6,PT,yb=0,par=.18,pc=0xe2e2dd);m.box(-1.0,0,0,.5,5.1,3.06,PNL,0xc9b99a,sub=2.);mesin(m,.2,0,1.5,2.4,4.6,rg,6,False);return m,(2.4,4.6,3.0)
def mal():     # pusat belanja: podium lebar, atrium kaca, parkir atap
    m=Mesh();rg=np.random.default_rng(17);P=seg8(5.4,5.2,.8);dinding(m,P,P,0,.55,HT,sub=1.);dinding(m,P,P,.55,1.75,PNL,0xe9e5da,sub=1.2);O=pusat(P,1.02);dinding(m,O,O,1.70,1.92,CAT,0xd9d6cc,sub=0);dinding(m,pusat(P,.98)[::-1],pusat(P,.98)[::-1],1.75,1.92,CAT,0xd9d6cc,sub=0);tutup(m,O,1.75,ASP,0xb9b9b6)
    for x,c in((-1.6,0x8f3f34),(0,0x2f6f8a),(1.6,0xc9a23c)):m.box(x,.85,2.62,1.1,.62,.05,CAT,c,sub=0)
    m.box(0,1.75,.5,1.2,.10,3.0,PLS,0xe4e2da,sub=0)
    for i in range(10):z=-.9+i*.3;[m.quad((s*.55,1.85,z+(.15 if s>0 else -.15)+.0),(s*.55,1.85,z-(.15 if s>0 else -.15)),(0,2.25,z-(.15 if s>0 else -.15)),(0,2.25,z+(.15 if s>0 else -.15)),GLS,0xffffff,sub=0) for s in(-1,1)]
    for i in range(9):
        for x in(-2.0,-1.35,1.35,2.0):
            if rg.random()<.62:c=[0xf4f2ec,0x24282d,0xb9bfc4,0xb23327,0x2c5f96][rg.integers(0,5)];z=-2.0+i*.42;m.box(x,1.78,z,.30,.07,.14,CAT,c,sub=0);m.box(x-.02,1.85,z,.16,.05,.125,GLS,0x9aa6ac,sub=0)
    m.box(-1.9,1.75,-2.0,1.0,.5,.8,PNL,0xd6d4cb,sub=0,top=BTN);m.box(1.8,1.75,-2.1,1.0,.32,.6,LVR,0xb9bfc1,sub=0);m.box(0,.42,2.86,1.8,.06,.56,CAT,0xe9e8e4,sub=0,bot=True);return m,(5.4,2.0,5.2)
def parkir():  # gedung parkir bertingkat terbuka
    m=Mesh();rg=np.random.default_rng(18);w,d=3.4,2.8
    for k in range(6):
        y=k*.34;m.box(0,y,0,w,.05,d,BTN,0xb9b7b0,sub=0,bot=True);dinding(m,seg8(w,d,0),seg8(w,d,0),y+.05,y+.15,PLS,0xd9d6cc,sub=0)
        if k<5:
            for x in(-1.6,-.55,.55,1.6):
                for z in(-1.3,0,1.3):m.box(x,y+.05,z,.08,.29,.08,BTN,0xa9a69e,sub=0,top=False)
        for i in range(8):
            for z in(-1.05,1.05):
                if rg.random()<.7:c=[0xf4f2ec,0x24282d,0xb9bfc4,0xb23327,0x2c5f96][rg.integers(0,5)];m.box(-1.45+i*.41,y+.05,z,.15,.09,.32,CAT,c,sub=0)
    m.box(1.45,0,0,.5,2.5,.7,PLS,0xd4d0c5,sub=1.2);return m,(w,2.0,d)
G=dict(kaca1=kaca1,kaca2=kaca2,puntir=puntir,tirus=tirus,bulat=bulat,deco=deco,kisi=kisi,merah=merah,batu=batu,batu2=batu2,apart1=apart1,apart2=apart2,apart3=apart3,hotel=hotel,kantor2=kantor2,kantor3=kantor3,mal=mal,parkir=parkir)
if __name__=='__main__':
    from umum import baling;G['baling']=baling;o={};t0=time.time();pil=sys.argv[1:]
    for k,f in G.items():
        if pil and k not in pil:continue
        m,dm=f();m=m.done();T=np.concatenate([m['P'][m['F']].reshape(-1,9),np.array([[-9,0,-9,-9,0,9,9,0,-9],[9,0,-9,-9,0,9,9,0,9]],'f8')]);ao,_=panggang(T,np.concatenate([m['P'],m['N']],1),[],128);R=float(np.abs(m['P']).max())*1.05;o[k]=kemas(m,ao,ao*0,R);o[k]['d']=[round(float(v),3) for v in dm];print(k,o[k]['n'],o[k]['t'],len(o[k]['b'])//1024,'KB',round(time.time()-t0,1),flush=True)
    s=json.dumps(o,separators=(',',':'))
    if not pil:open(ROOT+'gedung.json','w').write(s)
    print('total',len(s)//1024,'KB')
