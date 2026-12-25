# Lembar fasad 4x3 petak 512 px dari material fasad ambientCG (CC0): warna (naungan relief sudah dipanggang), lalu dua lembar abu-abu: kaca | tinggi relief.
import cv2,numpy as np,os
R='/home/claude/dunia/repo/ambientcg-materials-facade/';OUT='/home/claude/top30-saham/data/dunia/';N=512
def baca(n,res='1K',crop=None):
    f=R+f'Facade{n}/{res}-JPG/Facade{n}_{res}-JPG_';c=cv2.imread(f+'Color.jpg')[...,::-1].astype('f4')/255;r=cv2.imread(f+'Roughness.jpg',0).astype('f4')/255;h=cv2.imread(f+'Displacement.jpg',0).astype('f4')/255
    if crop:c,r,h=[q[:crop,:crop] for q in(c,r,h)]
    return c**2.2,r,h
def petak(n,gain=1.,rona=(1,1,1),crop=None,relief=1.,kaca=1.,gamma=1.):
    c,r,h=baca(n,crop=crop);m=np.clip((.17-r)/.06,0,1);h=(h-np.percentile(h,2))/max(1e-3,np.percentile(h,98)-np.percentile(h,2));h=np.clip(h,0,1)
    k=c.shape[0]/1024*(1024/N);t=lambda a:np.pad(a,((64,64),(64,64)),'wrap');b=lambda a,s:cv2.GaussianBlur(t(a),(0,0),s)[64:-64,64:-64];ao=1-np.clip((b(h,9*k*.7)-h),0,1)*.55*relief;ao*=1-np.clip(b(h,3)-h,0,1)*.35*relief
    w=(c*gain)**gamma*np.array(rona);g=c*kaca;c=w*(1-m[...,None])+g*m[...,None];c=c*ao[...,None];z=lambda a:cv2.resize(a.astype('f4'),(N,N),interpolation=cv2.INTER_AREA);return z(c),z(m),z(h)
B=[petak('001',2.6),petak('005',2.2),petak('006',1.),petak('015',1.35,(1.02,1.,.95),512,.8),petak('017',1.25,(1.03,1.,.94)),petak('018A',1.25),petak('020A',1.2),petak('021A',1.25),petak('023A',2.0,(1.,1.,1.02),None,.6),petak('024A',8.6,(1.05,1.,.90)),petak('012',1.3,(1.,1.,1.),512,.8),petak('019A',2.1)]
C=np.zeros((3*N,4*N,3),'f4');M=np.zeros((3*N,4*N),'f4');H=M.copy()
for i,(c,m,h) in enumerate(B):j,k=divmod(i,4);s=(slice(j*N,j*N+N),slice(k*N,k*N+N));C[s]=c;M[s]=m;H[s]=h;print(i,'dinding',np.round((c*(1-m[...,None])).sum((0,1))/max(1,(1-m).sum()),3),'kaca',round(float(m.mean()),2))
im=(np.clip(C,0,1)**(1/2.2)*255+.5).astype('u1');nm=(np.clip(np.concatenate([M,H],1),0,1)*255+.5).astype('u1')
def simpan(n,a,q):cv2.imwrite(OUT+n,a,[cv2.IMWRITE_WEBP_QUALITY,q]);print(n,a.shape,os.path.getsize(OUT+n)//1024,'KB')
r=lambda a:cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA)
simpan('fasad.webp',im[...,::-1],82);simpan('fasad_n.webp',nm,70);simpan('fasad_k.webp',r(im)[...,::-1],80);simpan('fasad_n_k.webp',r(nm),68);cv2.imwrite('/tmp/p/fs.jpg',cv2.resize(im[...,::-1],None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA),[1,90])
