# menyusun atlas pohon dari hasil panggang: 4x2 jenis, tiap jenis 8x8 pandangan
import numpy as np,cv2,os,sys
OUT='/home/claude/top30-saham/data/dunia/';D='/home/claude/dunia/out/';srgb=lambda x:np.where(x<.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-7),1/2.4)-.055)
def isi(c,a):  # warna dilebarkan ke daerah tembus supaya tepi daun tidak gelap
    w=a.copy();o=c*a[...,None];r,q=o.copy(),w.copy()
    for s in(1.2,2.5,5,10):
        g=cv2.GaussianBlur(o,(0,0),s);h=cv2.GaussianBlur(w,(0,0),s);m=(q<.35)[...,None];r=np.where(m,r+g*(1-q[...,None])*2,r);q=np.where(q<.35,q+h*2*(1-q),q)
    return r/np.maximum(q,1e-3)[...,None]
def lapis(n):
    d=np.load(D+'ph_%d.npz'%n);F=d['sun'].shape[1];S=[];L=[];A=[];Z=[]
    for i in range(64):
        s=d['sun'][i].astype('f4');k=d['sky'][i].astype('f4');a=np.clip((s[...,3]+k[...,3])/2,0,1);u=lambda q:q[...,:3]/np.maximum(q[...,3:],1e-3)*(q[...,3:]>.02);S.append(isi(u(s),a));L.append(isi(u(k),a));A.append(a);z=d['z'][i].astype('f4');z=np.where(a>.3,z,.5);Z.append(cv2.medianBlur(z.astype('f4'),3))
    g=lambda V:np.concatenate([np.concatenate(V[j*8:j*8+8],1) for j in range(8)],0);return g(S),g(L),g(A),g(Z)
if __name__=='__main__':
    ada=[n for n in range(8) if os.path.exists(D+'ph_%d.npz'%n)];X=[]
    for n in range(8):
        m=n if n in ada else (6 if n>5 else ada[0] if ada[0]<6 else 0);X.append(lapis(m))
    G=lambda k:np.concatenate([np.concatenate([X[c][k] for c in range(4)],1),np.concatenate([X[c][k] for c in range(4,8)],1)],0)
    s,l,a,z=[G(k) for k in range(4)];print('matahari rata',(s*a[...,None]).sum((0,1))/a.sum(),'langit',(l*a[...,None]).sum((0,1))/a.sum(),'p99',np.percentile(s[a>.5],99),np.percentile(l[a>.5],99))
    def simpan(n,im,q):cv2.imwrite(OUT+n,im,[cv2.IMWRITE_WEBP_QUALITY,q]);print(n,im.shape,os.path.getsize(OUT+n)//1024,'KB')
    for suf,F in(('',128),('_k',64)):
        W=F*32;H=F*16;r=lambda v,w=W,h=H:cv2.resize(v.astype('f4'),(w,h),interpolation=cv2.INTER_AREA);aa=r(a);pm=lambda c:r(c*a[...,None]+c*.02)/(aa[...,None]+.02)
        u8=lambda v:(np.clip(srgb(np.clip(v*2,0,1)),0,1)*255+.5).astype('u1')
        simpan('pohon_s%s.webp'%suf,u8(pm(s))[...,::-1],80);simpan('pohon_l%s.webp'%suf,cv2.resize(u8(pm(l)),(W//2,H//2),interpolation=cv2.INTER_AREA)[...,::-1],80)
        simpan('pohon_m%s.webp'%suf,(np.clip(np.concatenate([aa,cv2.GaussianBlur(r(z),(0,0),1.0)],1),0,1)*255+.5).astype('u1'),84 if not suf else 86)
