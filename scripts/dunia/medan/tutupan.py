# Tutupan lahan: sebaran pohon + peta warna besar (foto udara CC0 diracik menurut lereng, tinggi, air, dan lahan)
from bentuk import *
import cv2,glob,os,sys
W=int(os.environ.get('LEBAR',4096));MX,MZ,MW,MD=-170.,-180.,340.,270.;Hh=int(round(W*MD/MW));PX=W/MW
ST=.25;h=np.load('tinggi.npy');s0=np.load('s.npy');dj=np.load('dj.npy');pad=np.load('pad.npy');dr=np.load('dr2.npy') if os.path.exists('dr2.npy') else rd('dr');cd=rd('cd')
gz,gx=np.gradient(h,ST);sl=np.hypot(gx,gz);SL=I['SL']
R='/home/claude/dunia/repo/'
def berkas(n):
    f=glob.glob(R+'*/'+n+'/1k/*_diff_1k.jpg') or glob.glob(R+'*/'+n+'/1K-JPG/*_Color.jpg');return f[0]
lin=lambda a:np.power(a.astype('f4')/255,2.2)
def kisi():
    x=(MX+(np.arange(W)+.5)/PX).astype('f4');z=(MZ+(np.arange(Hh)+.5)/PX).astype('f4');return np.meshgrid(x,z)
XX,ZZ=kisi()
def up(a,i=cv2.INTER_CUBIC):return cv2.remap(a.astype('f4'),(XX+200)/ST,(ZZ+210)/ST,i,borderMode=cv2.BORDER_REPLICATE)
def tex(n,sc,rot=0,off=0.,w=None):
    # sc: satuan dunia per ubin; kembalikan warna linear seukuran peta
    im=cv2.cvtColor(cv2.imread(berkas(n)),cv2.COLOR_BGR2RGB);k=sc*PX
    while im.shape[0]>k*1.6:im=cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    m=im.shape[0];c,q=np.cos(rot),np.sin(rot);u=((XX*c-ZZ*q)/sc+off)%1*m;v=((XX*q+ZZ*c)/sc+off*1.7)%1*m;p=cv2.copyMakeBorder(im,2,2,2,2,cv2.BORDER_WRAP);return lin(cv2.remap(p,(u+1.5).astype('f4'),(v+1.5).astype('f4'),cv2.INTER_LINEAR))
def tex2(n,sc,seed=0.):
    # dua ukuran dan arah dicampur derau agar pola ubin tidak terlihat
    a=tex(n,sc,.3+seed,.13+seed);b=tex(n,sc*1.618,1.9+seed,.57+seed);k=ss(.42,.58,nup(.06,31+seed*7))[...,None];return a*(1-k)+b*k
_n={}
def nup(fr,sd,o=4):
    # derau halus dihitung pada kisi seperempat lalu diperbesar
    k=(round(fr,4),round(sd,2),o)
    if k not in _n:
        q=4 if fr<1 else 2;x=XX[::q,::q];z=ZZ[::q,::q];_n[k]=cv2.resize(fbm(x*fr+sd,z*fr+sd*1.3,o),(W,Hh),interpolation=cv2.INTER_CUBIC)
    return _n[k]
def tint(a,c,k=.75,hue=.30):
    # rincian terang-gelap foto dipertahankan, ronanya digeser ke warna sasaran (linear)
    m=a.reshape(-1,3).mean(0);r=a/m;l=(r@np.array([.3,.59,.11],'f4'))[...,None];q=np.clip(r/np.maximum(l,.02),1-hue,1+hue)*l;c=np.array(c,'f4');return q*((1-k)*m+k*c)
srgb=lambda *c:[(v/255)**2.2 for v in c]
