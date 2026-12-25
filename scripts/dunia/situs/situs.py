from kit import *
from plat import *
import time
class Situs:
    def __init__(s,kode,R=10,seed=1,N=1024,K=161):
        s.kode=kode;s.R=R;s.m=Mesh();s.p=Plat(R,N,seed);s.lampu=[];s.asap=[];s.gerak=[];s.inst={};s.papan=[];s.pohon=[];s.K=K;a=np.linspace(-1,1,K)*s.p.E;s.gx,s.gz=np.meshgrid(a,a);s.H=np.zeros((K,K));s.t=None;s.api=[];s.t0=time.time();s.extra={}
    def tinggi(s,f):s.H=np.asarray(f(s.gx,s.gz),'f8');r=np.hypot(s.gx,s.gz)/s.R;s.H=s.H*ss(1.04,.93,r);return s
    def y(s,x,z):
        u=(np.clip(np.asarray(x,'f8')/s.p.E,-1,1)*.5+.5)*(s.K-1.001);v=(np.clip(np.asarray(z,'f8')/s.p.E,-1,1)*.5+.5)*(s.K-1.001);i=u.astype(int);j=v.astype(int);a=u-i;b=v-j;H=s.H;r=(H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b;return r if np.ndim(x) else float(r)
    def pasang(s,o,x,z,ry=0,k=1.,c=0xffffff,y=None):s.inst.setdefault(o,[]).append([round(float(x),3),round(float(s.y(x,z) if y is None else y),3),round(float(z),3),round(float(ry),3),round(float(k),3),c]);return s
    def tiang(s,x,z,h=1.1,e=1.,r=5.,b=None,arah=0.,tampil=True):
        # tiang lampu dan sumber cahayanya
        y=s.y(x,z)
        if tampil:s.m.cyl(x,y,z,.022,.014,h,5,GAL,0xb8bcbf,False,nv=1);s.m.box(x+cos(arah)*.06,y+h-.01,z-sin(arah)*.06,.14,.02,.06,CAT,0xd8dadb,ry=arah,sub=0)
        s.lampu.append([x+cos(arah)*.08,y+h-.05,z-sin(arah)*.08,e,r]);return s
    def ekspor(s,label_h,q=82,ray=96,ao_t=1.,kota=False):
        if s.p.o is None:s.p.o=np.zeros(s.p.X.shape+(3,),'f4')
        m=s.m.done();K=s.K;P=np.stack([s.gx,s.H,s.gz],-1);i,j=np.meshgrid(np.arange(K-1),np.arange(K-1));a=P[j,i];b=P[j,i+1];c=P[j+1,i+1];d=P[j+1,i];G=np.concatenate([np.concatenate([a,d,b],-1).reshape(-1,9),np.concatenate([b,d,c],-1).reshape(-1,9)])
        if np.abs(s.H).max()<1e-6:e=s.p.E;G=np.array([[-e,0,-e,-e,0,e,e,0,-e],[e,0,-e,-e,0,e,e,0,e]],'f8')
        # instans ikut menaungi: kotak kasar
        KB=[]
        for o,L in s.inst.items():
            b0=KOTAK.get(o)
            if not b0:continue
            for x,y,z,ry,k,_ in L:
                t=Mesh();t.sub=0;t.push(x,y,z,ry,k)
                for w in b0:t.box(*w)
                q0=t.done();KB.append(q0['P'][q0['F']].reshape(-1,9))
        T=np.concatenate([G]+([m['P'][m['F']].reshape(-1,9)] if m else [])+KB);n=256;a=np.linspace(-1,1,n)*s.p.E;gx,gz=np.meshgrid(a,a);gy=s.y(gx.ravel(),gz.ravel()).reshape(n,n);st=a[1]-a[0];dz,dx=np.gradient(gy,st);N=np.stack([-dx,np.ones_like(dx),-dz],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)
        Q=np.concatenate([np.stack([gx,gy,gz],-1),N],-1).reshape(-1,6);ao,lm=panggang(T,Q,s.lampu,ray);ao=np.clip(ao.reshape(n,n),0,1);lm=lm.reshape(n,n);A=cv2.resize(cv2.GaussianBlur(ao.astype('f4'),(0,0),.7),(s.p.N,s.p.N),interpolation=cv2.INTER_CUBIC);s.p.o=s.p.o*np.clip(A,.05,1.05)[...,None]**(.85*ao_t);im=s.p.gambar();f='k_%s.webp'%s.kode;(None if kota else cv2.imwrite(ROOT+f,im[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q]))
        o=dict(R=s.R,E=round(s.p.E,4),h=label_h,img=f,lamp=[[round(float(v),3) for v in l[:4]] for l in s.lampu],asap=s.asap,papan=s.papan,inst=s.inst,gerak=s.gerak,pohon=[[round(float(v),3) for v in p] for p in s.pohon],api=s.api,**s.extra)
        if kota:o['kota']=1;o['img']=None
        if m:
            Q=np.concatenate([m['P'],m['N']],1);ao2,lm2=panggang(T,Q,s.lampu,ray);o['mesh']=kemas(m,np.clip(ao2,0,1),lm2,s.R)
        L=np.clip(np.sqrt(np.clip(lm,0,4)/4)*255,0,255).astype('u1');L=cv2.resize(L,(96,96),interpolation=cv2.INTER_AREA);o['lm']=df(bid(L.reshape(-1,1),1))
        if np.abs(s.H).max()>1e-6:qh=.004;o['tn']=dict(n=K,q=qh,b=df(bid(np.round(s.H/qh).astype('i4').reshape(-1,1),2)));mk=cv2.resize((s.H<-.03).astype('f4'),(64,64),interpolation=cv2.INTER_AREA);o['lob']=df((np.clip(mk,0,1)*255).astype('u1').tobytes()) if mk.max()>.3 else None
        t=json.dumps(o,separators=(',',':'));open(ROOT+'k_%s.json'%s.kode,'w').write(t);print(s.kode,'titik',o['mesh']['n'] if m else 0,'segitiga',o['mesh']['t'] if m else 0,'json',len(t)//1024,'KB gambar',(0 if kota else os.path.getsize(ROOT+f)//1024),'KB',round(time.time()-s.t0,1),'dtk');cv2.imwrite('/tmp/k_%s.jpg'%s.kode,im[...,::-1]);return o
KOTAK={'truk':[(0,.05,0,.95,.42,.55)],'exca':[(-.05,.02,0,.7,.45,.5)],'dozer':[(0,0,0,.42,.26,.3)],'lori':[(0,.03,0,1.25,.32,.22)],'kontainer':[(0,0,0,.75,.27,.25)],'mobil':[(0,.02,0,.4,.14,.17)],'gerbong':[(0,.05,0,1.25,.3,.26)],'lok':[(0,.05,0,1.7,.4,.28)],'tangki':[(0,.03,0,1.05,.32,.22)],'rumah1':[(0,0,0,.92,.6,1.05)],'rumah2':[(0,0,0,1.1,.55,.84)],'rumah3':[(0,0,0,.92,.8,.98)],'ruko':[(0,0,0,1.8,.88,.95)],'musala':[(0,0,0,1.2,.75,1.2)]}
def jenjang(d,hb,wb,n,muka=.30):
    """kedalaman berjenjang dari jarak masuk ke dalam lubang"""
    l=np.clip(d/wb,0,n);b=np.floor(np.minimum(l,n-1e-6));f=l-b;return -(b+ss(0,muka,f))*hb
def jalur(X,Z,H,P,w,bl=.35):
    """badan jalan mengikuti titik [x,y,z]; tinggi diinterpolasi sepanjang jalur"""
    Q=halus([np.array([p[0],p[2],p[1]]) for p in P],3);xy=[q[:2] for q in Q];d,l,s=seg(X,Z,xy);L=np.concatenate([[0],np.cumsum([np.hypot(*(b-a)) for a,b in zip(xy[:-1],xy[1:])])]);y=np.interp(l,L,[q[2] for q in Q]);k=ss(w+bl,w,d);return H*(1-k)+y*k,[(q[0],q[1]) for q in Q],Q
def besar(s,H=None):  # tinggi dan lereng pada resolusi gambar
    h=cv2.resize((s.H if H is None else H).astype('f4'),(s.p.N,s.p.N),interpolation=cv2.INTER_CUBIC);gz,gx=np.gradient(h,1/s.p.px);return h,np.hypot(gx,gz)
def tumpuk(X,Z,x0,z0,x1,z1,w,h,rg=None):
    """tumpukan memanjang (batu bara, bijih): penampang segitiga berujung bulat"""
    d,l,q=seg(X,Z,[(x0,z0),(x1,z1)]);n=fbm(X*1.7,Z*1.7,3)-.5;return np.maximum(0,(1-(d+n*.12*w)/w))*h
def drone(Q,s,step=.6):  # lintasan kendaraan dari jalur halus: titik [x,y,z] menempel tanah
    P=[(q[0],q[1]) for q in Q];o=[];L=0
    for a,b in zip(P[:-1],P[1:]):
        l=np.hypot(b[0]-a[0],b[1]-a[1])
        if l<1e-6:continue
        n=max(1,int(l/step))
        for i in range(n):x=a[0]+(b[0]-a[0])*i/n;z=a[1]+(b[1]-a[1])*i/n;o.append((x,z))
    o.append(P[-1]);k=[o[0]]
    for p in o[1:]:
        if np.hypot(p[0]-k[-1][0],p[1]-k[-1][1])>step*.6:k.append(p)
    y=s.y(np.array([p[0] for p in k]),np.array([p[1] for p in k]));return [[round(float(p[0]),2),round(float(v)+.035,3),round(float(p[1]),2)] for p,v in zip(k,np.ravel(y))]
def pohon_acak(s,n,r0,r1,buang,seed=3,h=(.9,1.7)):
    rg=np.random.default_rng(seed);t=0
    while len(s.pohon)<n and t<n*40:
        t+=1;a=rg.uniform(0,2*np.pi);r=s.R*np.sqrt(rg.uniform(r0*r0,r1*r1));x,z=r*np.cos(a),r*np.sin(a)
        if any(b(x,z) for b in buang) or any(np.hypot(p[0]-x,p[2]-z)<.62 for p in s.pohon):continue
        s.pohon.append([x,s.y(x,z)-.05,z,rg.uniform(*h),int(rg.choice([0,1,2,3,5])),rg.uniform(-1,1)])
# ---------- bagian industri yang dipakai bersama ----------
def gudang(m,x,z,w,d,h,ry=0,dw=0xdfe3e4,at=0xb9c2c8,rf=.35,vent=.12,pintu=3,y=0,alas=0x9a9c9c,lay=DIN):
    """gudang/pabrik beratap pelana memanjang sepanjang d, pintu gulung di muka depan"""
    m.push(x,y,z,ry);m.box(0,0,0,w+.10,.05,d+.10,BTN,alas);m.box(0,.05,0,w,h,d,lay,dw,top=False);m.box(0,.05,0,w+.02,.12,d+.02,BTN,0xb9b6ae,top=False)
    m.atap(0,h+.05,0,w,d,rf*w*.5,ATP,at,vent=vent,wl=lay,wc=dw);k=max(1,int(d/1.1))
    for s in(-1,1):
        for i in range(k):zz=(i+.5)/k*d-d/2;m.box(s*(w/2+.012),h*.72,zz,.012,.10,d/k*.62,GLS,sub=0)
        for i in range(max(1,int(d/1.6))+1):zz=i/max(1,int(d/1.6))*d-d/2;m.box(s*(w/2+.012),.05,zz,.03,h,.03,CAT,0x8f979c,top=False,sub=0)
    for i in range(pintu):xx=(i+.5)/pintu*w-w/2;m.box(xx,.05,d/2+.008,w/pintu*.55,h*.62,.02,LVR,0x7d868c,sub=0);m.box(xx,.05,-d/2-.008,w/pintu*.55,h*.62,.02,LVR,0x7d868c,sub=0)
    return m.pop()
def kantor(m,x,z,w,d,n=2,ry=0,c=0xe9e6de,y=0,at=0x9ba1a4):
    h=n*.36;m.push(x,y,z,ry);m.box(0,0,0,w+.12,.04,d+.12,BTN,0xa9a69e);m.box(0,.04,0,w,h,d,KCA,c,top=BTN,tcol=at,tl=1.44);m.box(0,h+.04,0,w+.03,.06,d+.03,PLS,c,top=False);m.box(-w*.2,h+.04,0,.26,.10,.2,LVR,0xb8bcbf,sub=0);m.box(w*.15,h+.04,d*.12,.18,.09,.18,LVR,0xb8bcbf,sub=0);m.box(0,.04,d/2+.10,.5,.03,.22,CAT,0x5d6a72,sub=0);return m.pop()
def konveyor(m,a,b,w=.20,h=.20,kaki=1.1,col=0xd9dee0,atap=0x7f8b92,tanah=None,ujung=True):
    """galeri konveyor tertutup dari a ke b dengan kaki rangka"""
    a,b=np.asarray(a,'f8'),np.asarray(b,'f8');L=np.linalg.norm(b-a);t=(b-a)/L;q=np.cross(t,(0,1,0.));q/=np.linalg.norm(q);u=np.cross(q,t)
    for s in(-1,1):p=[a+q*s*w/2,b+q*s*w/2,b+q*s*w/2+u*h*.75,a+q*s*w/2+u*h*.75];m.quad(*(p if s>0 else [p[1],p[0],p[3],p[2]]),DIN,col)
    m.quad(a-q*w/2,b-q*w/2,b+q*w/2,a+q*w/2,GRT,0x6a7075);r=[a-q*w*.56+u*h*.75,a+u*h*1.02,a+q*w*.56+u*h*.75];e=[p+b-a for p in r];m.quad(r[1],r[0],e[0],e[1],ATP,atap);m.quad(r[2],r[1],e[1],e[2],ATP,atap)
    if ujung:
        for p,o in((a,-1),(b,1)):c=[p-q*w/2,p+q*w/2,p+q*w/2+u*h*.75,p-q*w/2+u*h*.75];m.quad(*(c if o>0 else [c[1],c[0],c[3],c[2]]),DIN,col,sub=0)
    n=max(1,int(L/kaki))
    for i in range(1,n+1):
        p=a+(b-a)*(i-.35)/n;y0=0 if tanah is None else tanah(p[0],p[2])
        if p[1]-y0<.18:continue
        for s in(-1,1):m.rod((p[0]+q[0]*s*(w*.5+(p[1]-y0)*.10),y0,p[2]+q[2]*s*(w*.5+(p[1]-y0)*.10)),p+q*s*w*.45,.016,CAT,0x8d959b,4)
        k=max(1,int((p[1]-y0)/.45))
        for j in range(k):
            f0,f1=j/k,(j+1)/k;l=lambda s,f:np.array([p[0]+q[0]*s*(w*.5+(p[1]-y0)*.10*(1-f)),y0+(p[1]-y0)*f,p[2]+q[2]*s*(w*.5+(p[1]-y0)*.10*(1-f))]);m.rod(l(-1,f0),l(1,f1),.010,CAT,0x8d959b,3);m.rod(l(1,f0),l(-1,f1),.010,CAT,0x8d959b,3)
def cerobong(m,x,z,h,r=.16,garis=True,y=0,col=0xe6e4de,n=18):
    k=10
    for i in range(k):
        a,b=i/k,(i+1)/k;c=col if not garis or i<k-4 else (0xc0392b if i%2==1 else 0xf0efe9);m.cyl(x,y+h*a,z,r*(1.35-.45*a),r*(1.35-.45*b),h/k,n,BTN if i<k-4 or not garis else CAT,c,i==k-1,GRT,0x222426,1)
    for f in(.45,.72,.96):m.cyl(x,y+h*f,z,r*(1.35-.45*f)+.05,r*(1.35-.45*f)+.05,.02,n,GRT,0x7d858b,nv=1)
    m.rod((x+r*1.36,y,z),(x+r*.92,y+h*.96,z),.008,GAL,0x9aa0a5,3)
def silo(m,x,z,r,h,y=0,col=0xe4e6e5,kaki=0.,atap=.30,n=22,lay=BTN):
    if kaki:
        for i in range(8):a=i/8*2*pi;m.cyl(x+cos(a)*r*.86,y,z+sin(a)*r*.86,.05,.05,kaki,6,BTN,0xb7b4ac,False,nv=1)
    m.cyl(x,y+kaki,z,r,r,h,n,lay,col,False);m.cone(x,y+kaki+h,z,r*1.03,r*atap,n,CAT,0xb9c0c4);m.cyl(x,y+kaki+h+r*atap*.86,z,r*.14,r*.14,.10,8,CAT,0xb9c0c4,nv=1)
    for i in range(1,int(h/.6)+1):m.cyl(x,y+kaki+i*.6-.02,z,r+.012,r+.012,.03,n,lay,col,False,nv=1)
def tangkim(m,x,z,r,h,col=0xf0f0ec,y=0,n=26,pita=None,tangga=True):
    m.cyl(x,y,z,r+.10,r+.10,.04,n,BTN,0xa8a59d,nv=1);m.cyl(x,y+.04,z,r,r,h,n,CAT,col,False);m.cone(x,y+.04+h,z,r*1.01,r*.13,n,CAT,col)
    if pita:m.cyl(x,y+h*.62,z,r+.006,r+.006,h*.10,n,CAT,pita,False,nv=1)
    for f in(.35,.7,.99):m.cyl(x,y+.04+h*f-.012,z,r+.014,r+.014,.018,n,CAT,0xc7cbcc,False,nv=1)
    if tangga:
        k=max(8,int(h/.05));a0=.7;p0=None
        for i in range(k+1):
            a=a0+i/k*min(2.4,h/r*1.1);p=np.array([x+cos(a)*(r+.05),y+.05+h*i/k,z+sin(a)*(r+.05)]);m.box(p[0],p[1]-.006,p[2],.09,.008,.035,GRT,0x9aa0a5,ry=-a,sub=0)
            if p0 is not None and i%3==0:o=np.array([cos(a)*.045,.10,sin(a)*.045]);m.rod(p0,p+o,.005,CAT,0xe0b020,3)
            if i%3==0:p0=p+np.array([cos(a)*.045,.10,sin(a)*.045])
        m.cyl(x,y+.04+h,z,r+.004,r+.004,.001,n,CAT,col,False,nv=1)
def sutet(m,x,z,h=3.2,ry=0,y=0,lw=1.):
    """menara transmisi"""
    m.push(x,y,z,ry,1);m.lattice(0,0,0,.34,.13,h*.62,6,.012,GAL,0xaab0b4);m.lattice(0,h*.62,0,.13,.06,h*.38,5,.010,GAL,0xaab0b4)
    for f,w in((.64,.62),(.80,.52),(.95,.40)):
        for s in(-1,1):m.rod((0,h*f,.07),(s*w,h*f+.03,0),.010,GAL,0xaab0b4,3);m.rod((0,h*f,-.07),(s*w,h*f+.03,0),.010,GAL,0xaab0b4,3);m.rod((0,h*f+.16,0),(s*w,h*f+.03,0),.008,GAL,0xaab0b4,3);m.rod((s*w,h*f+.03,0),(s*w,h*f-.10,0),.012,GAL,0x6b4a3a,4)
    m.pop()
def kabel(m,p,q,sag=.35,n=7,r=.004):
    p,q=np.asarray(p,'f8'),np.asarray(q,'f8');P=[p+(q-p)*i/n-np.array([0,4*sag*(i/n)*(1-i/n),0]) for i in range(n+1)]
    for a,b in zip(P[:-1],P[1:]):m.rod(a,b,r,GAL,0x3d4245,3)
def rel(s,P,w=.075):
    """rel kereta: balas kerikil pada tanah, bantalan, dua batang rel"""
    P=halus(P,3);d,l,q=seg(s.p.X,s.p.Z,P);s.p.lap(s.p.tex('gravel_floor_02',1.6,srgb(140,132,122),kon=1.)*(.8+.4*s.p.n2)[...,None],ss(.24,.17,d+(s.p.n3-.5)*.06));s.p.lap(srgb(96,84,72)*np.ones(3),ss(.125,.115,d)*((l/.075)%1<.46)*.85);L=[(p[0],s.y(p[0],p[1])+.045,p[1]) for p in P]
    for k in(-1,1):
        O=[]
        for i,p in enumerate(L):
            a=np.array(L[max(0,i-1)]);b=np.array(L[min(len(L)-1,i+1)]);t=(b-a)/np.linalg.norm(b-a);O.append(np.array(p)+np.array([-t[2],0,t[0]])*w*k)
        s.m.sweep(O,[(-.010,.012),(.010,.012),(.010,-.02),(-.010,-.02)],GAL,0x8a7a6c,cap=False)
    return [[round(float(p[0]),2),round(float(p[1])+.012,3),round(float(p[2]),2)] for p in L]

def papan_nama(s,x,z,ry=0,w=2.5,h=.30):
    """papan kode emiten di dua tiang beton; tulisannya diisi aplikasi"""
    m=s.m;y=s.y(x,z);m.push(x,y,z,ry)
    for k in(-1,1):m.box(k*w*.36,0,0,.08,h+.05,.08,BTN,0xb9b5ab,sub=0)
    m.box(0,h,-.035,w*1.04,w*.335,.05,CAT,0xe4e5e2,sub=0);m.box(0,0,0,w*1.1,.05,.42,BTN,0xa9a69e,sub=0);m.pop();c,q=cos(ry),sin(ry);s.papan.append([round(x,3),round(y+h+w*.011,3),round(z,3),ry,w])
    for k in(-.3,.3):s.lampu.append([x+c*k*w+q*.35,y+.2,z-q*k*w+c*.35,.25,1.6])
def pagar(m,P,h=.22,col=0x9aa1a5,tanah=None):
    for a,b in zip(P[:-1],P[1:]):
        a,b=np.array(a,'f8'),np.array(b,'f8');L=np.hypot(*(b-a));n=max(1,int(L/.6));y=(lambda p:0) if tanah is None else (lambda p:tanah(p[0],p[1]))
        for i in range(n+1):p=a+(b-a)*i/n;m.box(p[0],y(p),p[1],.018,h,.018,GAL,col,sub=0)
        for f in(.35,.95):m.rod((a[0],y(a)+h*f,a[1]),(b[0],y(b)+h*f,b[1]),.005,GAL,col,3)
def gardu(m,x,z,ry=0,n=3,y=0):
    """gardu induk: gantry baja, trafo, isolator"""
    m.push(x,y,z,ry)
    for i in range(n):
        a=(i-(n-1)/2)*.95
        for k in(-.36,.36):m.lattice(a+k,0,-.55,.045,.03,.95,4,.008,GAL,0xaab0b4)
        m.truss((a-.36,.92,-.55),(a+.36,.92,-.55),.06,.07,5,.006,GAL,0xaab0b4)
        for k in(-.22,0,.22):
            m.rod((a+k,.92,-.55),(a+k,.74,-.55),.014,GAL,0x6b4a3a,5);m.cyl(a+k,0,-.15,.012,.012,.34,5,GAL,0xaab0b4,nv=1);m.cyl(a+k,.34,-.15,.022,.014,.16,6,CAT,0x7a4a36,nv=1);m.rod((a+k,.50,-.15),(a+k,.74,-.55),.004,GAL,0x44494d,3)
        m.box(a,0,.42,.62,.05,.50,BTN,0xa9a69e,sub=0);m.box(a,.05,.42,.36,.30,.26,CAT,0x8d9a92,sub=0);m.box(a,.08,.62,.32,.22,.07,LVR,0x7d8a82,sub=0);m.box(a,.08,.22,.32,.22,.07,LVR,0x7d8a82,sub=0)
        for k in(-.11,0,.11):m.cyl(a+k,.35,.42,.018,.012,.15,6,CAT,0x7a4a36,nv=1)
    m.pop()
def cerbong2(m,x,z,h,r=.09,y=0,col=0xb9c0c4):
    m.cyl(x,y,z,r,r*.85,h,14,GAL,col,True,GRT,0x222426)
    for f in(.4,.8):m.cyl(x,y+h*f,z,r+.02,r+.02,.03,14,GAL,0x8d959a,nv=1)
def bejana(m,a,b,r,lay=CAT,col=0xe6e8e7,kaki=2,y0=0,n=16):
    """bejana tekan mendatar berujung kubah di atas dudukan beton"""
    a,b=np.array(a,'f8'),np.array(b,'f8');t=(b-a)/np.linalg.norm(b-a);m.pipe([a,b],r,n,lay,col)
    for p,o in((a,-1),(b,1)):
        k=[p+t*o*r*.45*sin(q) for q in np.linspace(0,pi/2,5)];rr=[r*cos(q) for q in np.linspace(0,pi/2,5)]
        for (p0,r0),(p1,r1) in zip(zip(k[:-1],rr[:-1]),zip(k[1:],rr[1:])):
            u=np.cross(t,(0,1,0.));u/=np.linalg.norm(u);v=np.cross(u,t);A=np.arange(n+1)/n*2*pi;P=[p0+(u*cos(q)+v*sin(q))*r0 for q in A]+[p1+(u*cos(q)+v*sin(q))*max(r1,1e-3) for q in A];N=[(u*cos(q)+v*sin(q))+t*o*.8 for q in A]*2;F=[]
            for i in range(n):F+=[(i,i+1,i+n+1),(i+1,i+n+2,i+n+1)] if o<0 else [(i,i+n+1,i+1),(i+1,i+n+1,i+n+2)]
            m.raw(P,N,[(i/n*3,0) for i in range(n+1)]+[(i/n*3,.2) for i in range(n+1)],F,lay,col)
    for i in range(kaki):p=a+(b-a)*((i+.5)/kaki);m.box(p[0],y0,p[2],r*.5 if abs(t[0])>.5 else r*1.3,p[1]-y0-r*.6,r*1.3 if abs(t[0])>.5 else r*.5,BTN,0xb3b0a8,sub=0)
def rakpipa(m,P,w=.5,h=.62,n=6,r=.035,cols=(0xc9ced1,0xd9dcdd,0xb8892c,0x8fa3b0,0xc9ced1,0x9a4a34),y=0,tingkat=2,jarak=.9):
    """rak pipa bertingkat sepanjang garis P [(x,z)...]"""
    for a,b in zip(P[:-1],P[1:]):
        a,b=np.array(a,'f8'),np.array(b,'f8');L=np.hypot(*(b-a));t=(b-a)/L;q=np.array([-t[1],t[0]]);k=max(1,int(L/jarak))
        for i in range(k+1):
            p=a+(b-a)*i/k
            for s in(-1,1):o=p+q*s*w/2;m.box(o[0],y,o[1],.035,h+.02,.035,CAT,0x7d868c,sub=0)
            for j in range(tingkat):yy=y+h-j*.22;m.beam((*(p-q*w/2),) [:1]+(yy,)+(float((p-q*w/2)[1]),),(float((p+q*w/2)[0]),yy,float((p+q*w/2)[1])),.03,.035,CAT,0x7d868c)
        for j in range(tingkat):
            for i in range(n):f=((i+.5)/n-.5)*w*.92;o=q*f;rr0=r*(1.25 if (i+j)%3==0 else .8);m.pipe([(a[0]+o[0],y+h-j*.22+.02+rr0,a[1]+o[1]),(b[0]+o[0],y+h-j*.22+.02+rr0,b[1]+o[1])],rr0,7,CAT,cols[(i+j*2)%len(cols)])

def kolam(m,P,y,col=0x3f8f86):
    """permukaan air datar dari daftar titik (x,z) mengelilingi pusat"""
    P=np.asarray(P,'f8');c=P.mean(0);n=len(P);V=np.concatenate([[[c[0],y,c[1]]],np.stack([P[:,0],np.full(n,y),P[:,1]],1)]);a=np.arctan2(P[:,1]-c[1],P[:,0]-c[0]);F=[(0,(i+1)%n+1,i+1) for i in range(n)] if np.sum(np.diff(np.unwrap(a)))>0 else [(0,i+1,(i+1)%n+1) for i in range(n)];m.raw(V,[(0,1,0)]*(n+1),V[:,[0,2]]/4,F,AIR,col)
def lingkar(x,z,r,n=28,ox=1.):return [(x+cos(-a)*r*ox,z+sin(-a)*r) for a in np.arange(n)/n*2*pi]
def radial(X,Z,cx,cz,rx,rz,sd=0,amp=.10):
    """jarak masuk ke lubang berbentuk lonjong tak beraturan"""
    a=np.arctan2((Z-cz)/rz,(X-cx)/rx);k=np.hypot((X-cx)/rx,(Z-cz)/rz);b=1+amp*(np.sin(2*a+sd)+.6*np.sin(3*a+sd*1.7)+.35*np.sin(5*a+sd*2.3));return (b-k)*min(rx,rz)+(fbm(X*.8+sd,Z*.8,3)-.5)*.30
def spiral(cx,cz,rx,rz,y0,y1,a0,put,k0,k1,n=18):
    """lintasan spiral dari bibir ke dasar: sudut awal a0, jumlah putaran, jari-jari pecahan k0->k1"""
    return [(cx+rx*(k0+(k1-k0)*t)*cos(a0+put*2*pi*t),y0+(y1-y0)*t,cz+rz*(k0+(k1-k0)*t)*sin(a0+put*2*pi*t)) for t in np.linspace(0,1,n)]
def catpit(s,d,h,sl,dasar,muka,lapis=(),lantai=None,ltx='dirt_aerial_02',mtx='excavated_soil_wall',gelap=.55):
    """cat dinding dan lantai jenjang; lapis: [(tinggi,tebal,warna)]"""
    p=s.p;p.lap(p.tex(ltx,4.2,srgb(*dasar),kon=.7)*(.76+.44*p.n1)[...,None],ss(-.12,.18,d));w=(p.n2-.5)*.14+(p.n1-.5)*.35;mk=ss(.35,.95,sl)*ss(-.05,.12,d);p.lap(p.tex(mtx,2.6,srgb(*muka),kon=1.,rot=1.57)*(.72+.52*p.n2)[...,None],mk);p.kali(1-.22*ss(.4,.75,vn(s.p.X*9+s.p.Z*3,h*3)),mk)
    for y0,t,c in lapis:p.lap(p.tex('gravel_stones',1.8,srgb(*c),kon=1.)*(.7+.7*p.n3)[...,None],ss(t+.05,t-.03,np.abs(h-y0+w*.3))*ss(.05,.3,d)*(.25+.75*ss(.2,.6,sl)))
    p.kali(np.full(p.X.shape,1-gelap*.35),ss(0,h.min(),h))
    if lantai is not None:p.lap(lantai,ss(h.min()+.20,h.min()+.02,h+w*.2))
