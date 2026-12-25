# BRIS: menara kantor pusat bank syariah di kawasan bisnis. Kaca dengan sirip vertikal, mahkota dan podium berkisi bintang delapan.
from situs import *
s=Situs('BRIS',3.6,211,N=64,K=2);m=s.m;T0=0x2f8f8a;EM=0xe0b45a;PT=0xf2efe6
def oct(x,z,w,d,c):a,b=w/2,d/2;return [(x-a+c,z-b),(x+a-c,z-b),(x+a,z-b+c),(x+a,z+b-c),(x+a-c,z+b),(x-a+c,z+b),(x-a,z+b-c),(x-a,z-b+c)]
def pris(P,Q,y0,y1,lay,col,top=None,tcol=0x9aa1a5,tl=None,sub=2.2):
    n=len(P)
    for i in range(n):
        a,b=P[i],P[(i+1)%n];c,d=Q[(i+1)%n],Q[i];m.quad((b[0],y0,b[1]),(a[0],y0,a[1]),(d[0],y1,d[1]),(c[0],y1,c[1]),lay,col,sub=sub,tl=tl)
    if top is not None:
        c=np.mean(Q,0);V=[(c[0],y1,c[1])]+[(q[0],y1,q[1]) for q in Q];m.raw(V,[(0,1,0)]*len(V),[(v[0]/2,v[2]/2) for v in V],[(0,(i+1)%n+1,i+1) for i in range(n)],top,tcol)
def bintang(o,u,v,w,h,nx,ny,r,lay,col,dalam=None):
    """kisi bintang delapan (girih) pada bidang o + u*x + v*y"""
    o,u,v=[np.asarray(q,'f8') for q in(o,u,v)];cx,cy=w/nx,h/ny;R=min(cx,cy)*.5;P=lambda a,b:o+u*a+v*b
    for i in range(nx):
        for j in range(ny):
            x,y=(i+.5)*cx,(j+.5)*cy
            for t0 in(0,pi/4):
                k=[(x+cos(t0+pi/4+q*pi/2)*R*.98,y+sin(t0+pi/4+q*pi/2)*R*.98) for q in range(4)]
                for q in range(4):m.rod(P(*k[q]),P(*k[(q+1)%4]),r,lay,col,3)
m.box(0,0,0,6.6,.10,5.6,BTN,0xcfc9bc,sub=1.2);m.box(0,.10,2.35,3.4,.05,.7,BTN,0xe2ddd0,sub=0)
# podium
B0=oct(0,-.1,5.6,4.3,.5);pris(B0,B0,.10,1.75,GLS,0xdff0ee,None);B1=oct(0,-.1,5.86,4.56,.55);pris(B1,B1,1.75,1.98,PLS,PT,RMP,0xffffff);pris(B1,B1,.10,.20,PLS,PT,PLS,PT)
for a,b,n in(((-2.38,2.10),(2.38,2.10),9),((2.86,1.62),(2.86,-1.82),6),((-2.86,-1.82),(-2.86,1.62),6)):
    a,b=np.array(a),np.array(b);L=np.hypot(*(b-a));t=(b-a)/L;bintang((a[0],.24,a[1]),(t[0],0,t[1]),(0,1,0),L,1.48,n,3,.016,PLS,PT)
m.box(0,.10,2.12,1.5,1.35,.36,PLS,PT,sub=0);m.box(0,.10,2.31,1.0,1.02,.02,GLS,0xffffff,sub=0,g=.7);[m.cyl(x,.10,2.62,.05,.05,1.2,10,CAT,EM,False,nv=1) for x in(-.95,.95)];m.box(0,1.28,2.52,2.3,.08,.75,CAT,EM,bot=True,sub=0)
# dua badan menara melengkung mengapit inti
def layar(x0,sg,h,col):
    n=15;N=24
    for k in range(N):
        f=lambda t:1-.16*t**2.2;a,b=k/N,(k+1)/N;y0,y1=1.98+h*a,1.98+h*b
        def garis(t):
            q=f(t);return [(x0+sg*(.10+1.42*q*cos(u)),-.15+1.62*q*sin(u)*1.05) for u in np.linspace(-pi/2,pi/2,n)]+[(x0,-.15+1.62*q*1.05),(x0,-.15-1.62*q*1.05)]
        P,Q=garis(a),garis(b)
        for i in range(len(P)):
            p0,p1,q0,q1=P[i],P[(i+1)%len(P)],Q[i],Q[(i+1)%len(P)]
            if np.hypot(p0[0]-p1[0],p0[1]-p1[1])<1e-4:continue
            A,B_,C_,D_=(p0[0],y0,p0[1]),(p1[0],y0,p1[1]),(q1[0],y1,q1[1]),(q0[0],y1,q0[1]);m.quad(*((B_,A,D_,C_) if sg>0 else (A,B_,C_,D_)),GLS,col,sub=0,uv=(i/3.,a*h/1.44,(i+1)/3.,b*h/1.44))
    q=.84;P=[(x0+sg*(.10+1.42*q*cos(u)),1.98+h,-.15+1.62*q*sin(u)*1.05) for u in np.linspace(-pi/2,pi/2,n)];c=(x0+sg*.4,1.98+h,-.15);m.raw([c]+P,[(0,1,0)]*(n+1),[(0,0)]*(n+1),[(0,i+2,i+1) if sg>0 else (0,i+1,i+2) for i in range(n-1)],BTN,0x9aa1a5)
    for u in np.linspace(-pi/2,pi/2,11):  # sirip vertikal
        R=[]
        for t in np.linspace(0,1.035,9):q=1-.16*min(t,1)**2.2;R.append((x0+sg*(.10+1.46*q*cos(u)),1.98+h*t,-.15+1.66*q*sin(u)*1.05))
        m.sweep(R,[(-.018,.03),(.018,.03),(.018,-.03),(-.018,-.03)],PLS,PT,cap=False)
layar(-.22,-1,12.6,0xbfe6e2);layar(.22,1,15.2,0xbfe6e2);m.box(0,1.98,-.15,.44,15.6,2.4,CAT,0xe9ecec,sub=2.2);m.box(0,2.1,1.06,.30,14.9,.05,GLS,0xffffff,sub=2.,g=.35);m.box(0,2.1,-1.36,.30,14.9,.05,GLS,0xffffff,sub=2.,g=.35)
for y in(5.4,8.8,12.2):pris(oct(0,-.15,3.30,3.52,.6),oct(0,-.15,3.30,3.52,.6),y,y+.10,CAT,EM,None)
# mahkota berkisi bintang
bintang((.30,17.25,1.20),(1,0,0),(0,1,0),1.02,1.3,3,4,.018,CAT,EM);bintang((1.36,17.25,1.0),(0,0,-1),(0,1,0),2.3,1.3,6,4,.018,CAT,EM);bintang((.30,17.25,-1.50),(1,0,0),(0,1,0),1.02,1.3,3,4,.018,CAT,EM);m.cyl(.2,17.6,-.15,.03,.012,2.0,6,GAL,0xe9ecec,nv=1);m.dome(.2,19.6,-.15,.05,.05,8,3,CAT,0xff3a24,True)
# taman podium, kolam, tangga, pohon, mobil
kolam(m,[(-1.9+.8*cos(-a),2.36+.22*sin(-a)) for a in np.arange(22)/22*2*pi],.13,0x3f8f8a);kolam(m,[(1.9+.8*cos(-a),2.36+.22*sin(-a)) for a in np.arange(22)/22*2*pi],.13,0x3f8f8a)
for x,z in((-2.9,2.5),(2.9,2.5),(-3.0,.6),(3.0,.6),(-3.0,-1.2),(3.0,-1.2),(-2.2,-2.6),(0,-2.62),(2.2,-2.6)):s.pohon.append([x,.08,z,rg:=.72,int([0,1,3][int(abs(x*7+z*3))%3]),.2])
for x,z in((-2.0,1.3),(2.1,1.3),(-2.2,-1.5),(2.2,-1.5),(-2.45,0),(2.45,-.2)):s.pohon.append([x,1.98,z,.62,3,.4])
s.papan.append([0,1.52,2.92,0,1.7]);s.papan.append([0,16.2,1.12+.08,0,1.55]) if False else None
s.lampu+=[[0,1.1,2.9,1.0,3],[-2.4,.9,2.7,.6,2.4],[2.4,.9,2.7,.6,2.4],[0,2.6,1.9,.8,3],[-3.1,1,-.4,.5,2.4],[3.1,1,-.4,.5,2.4]];s.ekspor(18.6,kota=True)
