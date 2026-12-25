# Tanah situs: bentuk (kisi tinggi) dan foto udara racikan dari tekstur CC0
import numpy as np,cv2,glob,sys
sys.path.insert(0,'/home/claude/dunia/kerja/m')
RP='/home/claude/dunia/repo/'
def h2(x,y):s=np.sin(x*127.1+y*311.7)*43758.5453;return s-np.floor(s)
def vn(x,y):
    i=np.floor(x);j=np.floor(y);u=x-i;v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return (h2(i,j)*(1-u)+h2(i+1,j)*u)*(1-v)+(h2(i,j+1)*(1-u)+h2(i+1,j+1)*u)*v
def fbm(x,y,o=4):
    x=np.asarray(x,'f8');y=np.asarray(y,'f8');a=.5;s=0;n=0
    for _ in range(o):s=s+a*vn(x,y);n+=a;x=x*2.03+17.1;y=y*2.03+9.7;a*=.5
    return s/n
def ss(a,b,v):v=np.clip((v-a)/(b-a),0,1);return v*v*(3-2*v)
srgb=lambda *c:np.array([(v/255)**2.2 for v in c],'f4')
def cari(n):
    g=glob.glob(RP+'*/'+n+'/1k/*_diff_1k.jpg');return g[0]
def seg(X,Z,P,closed=False):
    """jarak ke garis patah, jarak sepanjang garis, sisi"""
    P=[np.asarray(p,'f8')[:2] if len(p)==2 else np.array([p[0],p[2]],'f8') for p in P];P=P+[P[0]] if closed else P;d=np.full(X.shape,1e9);l=np.zeros(X.shape);sd=np.zeros(X.shape);L=0
    for a,b in zip(P[:-1],P[1:]):
        v=b-a;n=np.dot(v,v);t=np.clip(((X-a[0])*v[0]+(Z-a[1])*v[1])/max(n,1e-9),0,1);dx=X-a[0]-t*v[0];dz=Z-a[1]-t*v[1];q=np.hypot(dx,dz);m=q<d;d=np.where(m,q,d);l=np.where(m,L+t*np.sqrt(n),l);sd=np.where(m,np.sign(v[0]*(Z-a[1])-v[1]*(X-a[0])),sd);L+=np.sqrt(n)
    return d,l,sd*d
def halus(P,k=3):  # garis patah dilembutkan (Chaikin)
    P=[np.asarray(p,'f8') for p in P]
    for _ in range(k):
        Q=[P[0]]
        for a,b in zip(P[:-1],P[1:]):Q+=[a*.75+b*.25,a*.25+b*.75]
        P=Q+[P[-1]]
    return P
def kotak(X,Z,x,z,w,d,ry=0,r=0.):
    c,s=np.cos(ry),np.sin(ry);u=np.abs((X-x)*c-(Z-z)*s)-w/2+r;v=np.abs((X-x)*s+(Z-z)*c)-d/2+r;return np.hypot(np.maximum(u,0),np.maximum(v,0))+np.minimum(np.maximum(u,v),0)-r
class Plat:
    def __init__(s,R,N=1024,seed=1,E=1.08):
        s.R=R;s.E=E*R;s.N=N;a=(np.arange(N)+.5)/N*2*s.E-s.E;s.X,s.Z=np.meshgrid(a,a);s.px=N/(2*s.E);s.rg=np.random.default_rng(seed);s.sd=seed;s.o=None;X,Z=s.X,s.Z;s.n1=fbm(X*.22+seed*3.1,Z*.22+seed*1.7);s.n2=fbm(X*.9+seed,Z*.9+9);s.n3=fbm(X*3.7+seed,Z*3.7+3,3);s.n4=cv2.GaussianBlur(s.rg.random((N,N)).astype('f4'),(0,0),.8);s.n4=(s.n4-s.n4.mean())/s.n4.std()
    def tex(s,n,sc,c=None,k=.85,rot=0.,off=0.,hue=.3,kon=1.):
        im=cv2.cvtColor(cv2.imread(cari(n)),cv2.COLOR_BGR2RGB);q=sc*s.px
        while im.shape[0]>q*1.6:im=cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        m=im.shape[0];co,si=np.cos(rot),np.sin(rot);u=((s.X*co-s.Z*si)/sc+off)%1*m;v=((s.X*si+s.Z*co)/sc+off*1.7)%1*m;p=cv2.copyMakeBorder(im,2,2,2,2,cv2.BORDER_WRAP);a=(cv2.remap(p,(u+1.5).astype('f4'),(v+1.5).astype('f4'),cv2.INTER_LINEAR).astype('f4')/255)**2.2
        if c is None:return a
        mm=a.reshape(-1,3).mean(0);r=a/mm;l=(r@np.array([.3,.59,.11],'f4'))[...,None];z=np.clip(r/np.maximum(l,.02),1-hue,1+hue)*(1+(l-1)*kon);return np.clip(z*((1-k)*mm+k*np.asarray(c)),0,1)
    def dasar(s,t):s.o=t.astype('f4');return s
    def lap(s,t,m):m=np.clip(m,0,1)[...,None].astype('f4');s.o=s.o*(1-m)+np.asarray(t,'f4')*m;return s
    def kali(s,k,m=None):
        k=np.asarray(k,'f4');k=k[...,None] if k.ndim==2 else k;m=1 if m is None else np.clip(m,0,1)[...,None];s.o=s.o*(1+(k-1)*m).astype('f4');return s
    def aspal(s,P,w=.42,garis=True,tepi=True,hal=3):
        P=halus(P,hal) if hal else P;d,l,q=seg(s.X,s.Z,P);e=(s.n2-.5)*.05;a=s.tex('aerial_asphalt_01',3.2,srgb(82,82,83),kon=.8)*(.86+.28*s.n1+.10*(s.n3-.5))[...,None];s.lap(s.tex('dirt',2.4,srgb(140,122,96)),ss(w+.30,w+.02,d+e*3)*.75) if tepi else None;s.lap(a,ss(w+.02,w-.02,d+e*.4));s.kali(np.full(s.X.shape,.80),ss(.09,.0,np.abs(d-w*.48))*.55*ss(w+.02,w-.02,d))
        if garis:s.lap(srgb(214,208,190),ss(.022,.008,d)*((l/.8)%1<.5)*(.5+.5*ss(.3,.6,s.n3)));s.lap(srgb(214,210,198),ss(.018,.006,np.abs(d-w+.05))*(.45+.5*ss(.3,.6,s.n3)))
        return s
    def beton(s,x,z,w,d,ry=0,c=(168,164,156),petak=.8,k=1.):
        q=kotak(s.X,s.Z,x,z,w,d,ry,.05);co,si=np.cos(ry),np.sin(ry);u=(s.X-x)*co-(s.Z-z)*si;v=(s.X-x)*si+(s.Z-z)*co;m=ss(.02,-.02,q);t=s.tex('concrete_floor_worn_001',2.2,srgb(*c),kon=.9)*(.84+.32*s.n1+.16*(s.n3-.5))[...,None];s.kali(np.full(s.X.shape,.72),ss(.35,.0,q)*(1-m)*.6);s.lap(t,m*k)
        if petak:g=np.minimum(np.abs(((u/petak)%1)-.5),np.abs(((v/petak)%1)-.5))*petak;g2=petak*.5-np.maximum(np.abs(((u/petak)%1)-.5),np.abs(((v/petak)%1)-.5))*petak;s.kali(np.full(s.X.shape,.66),ss(.022,.006,g2)*m*.7)
        return s
    def jalantanah(s,P,w=.5,c=(172,148,116),jejak=5,k=.95,hal=3,gelap=.72):
        P=halus(P,hal) if hal else P;d,l,q=seg(s.X,s.Z,P);e=(s.n2-.5)*.35*w;s.lap(s.tex('dirt',2.8,srgb(*c),kon=.8)*(.86+.3*s.n1)[...,None],ss(w+.12,w-.10,d+e)*k)
        for i in range(jejak):
            o=(s.rg.random()-.5)*w*1.25;g=.055+.02*s.rg.random();a=o+.12*np.sin(l*.9+i*2.1)*w;m=np.maximum(ss(.030,.010,np.abs(q-a-g)),ss(.030,.010,np.abs(q-a+g)));s.kali(np.full(s.X.shape,gelap),m*(.35+.5*ss(.35,.6,s.n2))*ss(w,w*.8,d))
        return s
    def noda(s,x,z,r,k=.6,c=None):
        d=np.hypot(s.X-x,s.Z-z)/r+(s.n2-.5)*.7;m=ss(1,.35,d)*k
        if c is None:s.kali(np.full(s.X.shape,.35),m)
        else:s.lap(np.broadcast_to(np.asarray(c,'f4'),s.o.shape)*(.8+.4*s.n3)[...,None],m)
        return s
    def rumput(s,m,c=(104,112,58)):return s.lap(s.tex('leafy_grass',2.2,srgb(*c),kon=.9)*(.75+.5*s.n1)[...,None],m)
    def tepi(s,c=(112,112,62)):  # tepi situs menyatu dengan rumput sekitarnya
        r=np.hypot(s.X,s.Z)/s.R;return s.rumput(ss(.80,1.0,r+(s.n1-.5)*.5+(s.n3-.5)*.12)*.92,c)
    def gambar(s):return (np.power(np.clip(s.o,0,1),1/2.2)*255+.5).astype('u1')
