# tekstur rincian jarak dekat: terang-gelap dan arah permukaan (abu-abu, 4 jenis: rumput/semak, batu, pasir, tanah)
import cv2,numpy as np,glob
R='/home/claude/dunia/repo/';OUT='/home/claude/top30-saham/data/dunia/'
f=lambda n,k:glob.glob(R+'*/'+n+'/1k/*'+k+'_1k.jpg')[0]
L=[('leafy_grass',1.0,1.),('aerial_rocks_04',1.0,.8),('aerial_beach_01',1.4,1.),('rocks_ground_08',1.0,.8)];A=[];NX=[];NY=[]
for n,k,kn in L:
    a=cv2.cvtColor(cv2.imread(f(n,'diff')),cv2.COLOR_BGR2GRAY).astype('f4')/255;a=a**2.2;a=cv2.resize(a,(512,512),interpolation=cv2.INTER_AREA);p=np.tile(a,(3,3));b=cv2.GaussianBlur(p,(0,0),70)[512:1024,512:1024];r=a/b;s=r.std();r=(r-1)*min(1.6,.30*k/s)+1;A.append(np.clip(r*.5,0,1))
    m=cv2.imread(f(n,'nor_gl')).astype('f4')/255*2-1;m=cv2.resize(m,(512,512),interpolation=cv2.INTER_AREA);x,y=m[...,2]*kn,m[...,1]*kn;NX.append(np.clip(x*.5+.5,0,1));NY.append(np.clip(y*.5+.5,0,1));print(n,'rata',round(float(r.mean()),3),'simp',round(float(r.std()),3),'normal',round(float(x.std()),3))
g=lambda a:(a*255+.5).astype('u1')
def simpan(n,im,q):cv2.imwrite(OUT+n,im,[cv2.IMWRITE_WEBP_QUALITY,q]);import os;print(n,im.shape,os.path.getsize(OUT+n)//1024,'KB')
simpan('rinci.webp',g(np.block([[A[0],A[1]],[A[2],A[3]]])),82);N=np.block([[NX[0],NX[1],NX[2],NX[3]],[NY[0],NY[1],NY[2],NY[3]]]);simpan('rinci_n.webp',g(N),80)
