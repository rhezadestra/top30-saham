# Awan kumulus dilihat dari ketinggian 27 derajat: medan kerapatan 3D dalam rangka pandang, cahaya dihitung dari enam arah rangka itu.
import numpy as np,cv2,os,sys
from scipy.ndimage import zoom,gaussian_filter,map_coordinates
OUT='/home/claude/top30-saham/data/dunia/';NX,NY,NZ=384,240,248;E=np.radians(27)
X,Y,Z=np.meshgrid(np.linspace(-1.66,1.66,NX,dtype='f4'),np.linspace(-1.02,1.055,NY,dtype='f4'),np.linspace(-1.1,1.1,NZ,dtype='f4'),indexing='ij')
wy=Y*np.cos(E)+Z*np.sin(E)+.30;wz=-Y*np.sin(E)+Z*np.cos(E);wx=X   # koordinat dunia awan
def nz(rg,f,o=5,g=.5,bil=False):
    # derau nilai 3D di koordinat dunia (interpolasi kubik lalu linear)
    s=0;a=1;t=0
    for k in range(o):
        fr=f*2**k;m=(int(3.6*fr)+4,int(2.6*fr)+4,int(3.2*fr)+4)
        q=rg.random(m).astype('f4');c=[(wx+1.8)*fr+.5+(k*.37),(wy+1.1)*fr+.5,(wz+1.6)*fr+.5]
        if k<2:z=map_coordinates(q,[u.ravel() for u in c],order=2 if k<1 else 1,mode='nearest').reshape(X.shape)
        else:z=map_coordinates(q,[u.ravel() for u in c],order=1,mode='nearest').reshape(X.shape)
        if bil:z=1-np.abs(np.clip(z,0,1)*2-1)
        s=s+a*z;t+=a;a*=g
    return s/t
def awan(seed,pj,dl,nb,tg,tip=0.):
    rg=np.random.default_rng(seed);d=np.full(X.shape,-9.,'f4')
    for i in range(nb):
        a=rg.uniform(0,2*np.pi);r0=np.sqrt(rg.random());cx=np.cos(a)*r0*pj;cz=np.sin(a)*r0*dl;k=1-.55*r0;r=rg.uniform(.17,.36)*k*tg;cy=r*.35+rg.uniform(0,.42)*k*tg
        q=1-np.sqrt(((wx-cx)/r)**2+((wy-cy)/(r*.92))**2+((wz-cz)/r)**2);d=np.maximum(d,q*r)
    n=nz(rg,2.2,4);b=nz(rg,4.2,5,.60,True);d=d+(n-.5)*.42+(b-.56)*.50-tip
    d=np.where(wy<0,d-(-wy)*3.2,d);ed=np.minimum(np.minimum((1.60-np.abs(X))*2.2,(.96-np.abs(Y))*2.6),(1.04-np.abs(Z))*2.6)
    return (np.clip(d*4.6,0,1)**1.35*np.clip(ed,0,1)*(1-.55*tip*4)).astype('f4')
def sinar(rho,sg):
    ds=3.32/NX;t=rho*sg*ds;L=[]
    for ax in(0,1,2):
        for s in(1,-1):
            q=np.flip(t,ax) if s>0 else t;c=np.cumsum(q,ax)-q*.5;c=np.flip(c,ax) if s>0 else c;c=gaussian_filter(c,.8);L.append((.56*np.exp(-c)+.29*np.exp(-c*.30)+.17*np.exp(-c*.09)).astype('f4'))
    a=np.flip(t,2);T=np.exp(-(np.cumsum(a,2)-a*.5));w=(1-np.exp(-a))*T;al=np.clip(w.sum(2),0,1);R=[np.where(al>1e-3,(np.flip(q,2)*w).sum(2)/np.maximum(al,1e-3),.6) for q in L];f=lambda q:np.flipud(q.T);return [f(q) for q in R],f(al)
# benih, panjang, dalam, jumlah gumpal, tinggi, kerapatan
S=[(3,1.10,.66,24,1.,34,0),(19,.95,.62,18,1.1,34,0),(27,1.15,.55,26,.80,30,0),(36,.80,.55,14,.95,34,0),(44,1.10,.42,17,.72,26,.02),(52,1.22,.36,20,.50,15,.05)]
W,H=512,320;A=np.zeros((2*H,3*W,3),'f4');B=A.copy();M=np.zeros((2*H,3*W),'f4')
for i,(sd,pj,dl,nb,tg,sg,tp) in enumerate(S):
    R,al=sinar(awan(sd,pj,dl,nb,tg,tp),sg);j,k=divmod(i,3);yy,xx=np.where(cv2.GaussianBlur(al.astype('f4'),(0,0),1.5)>.02);x0,x1,y0,y1=xx.min()-3,xx.max()+4,yy.min()-3,yy.max()+4;cx,cy=(x0+x1)/2,(y0+y1)/2;w=max(x1-x0,(y1-y0)*1.6);rs=lambda q:cv2.warpAffine(q.astype('f4'),np.array([[W/w,0,W/2-cx*W/w],[0,W/w,H/2-cy*W/w]],'f4'),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT);A[j*H:j*H+H,k*W:k*W+W]=np.stack([rs(R[0]),rs(R[2]),rs(R[4])],-1);B[j*H:j*H+H,k*W:k*W+W]=np.stack([rs(R[1]),rs(R[3]),rs(R[5])],-1);M[j*H:j*H+H,k*W:k*W+W]=rs(al);print(i,round(float(al.mean()),3),round(w/NX,2),flush=True)
im=np.concatenate([A,B,np.repeat(M[...,None],3,2)],0);im=(np.clip(im,0,1)**(1/1.6)*255+.5).astype('u1');im[4*H:]=(np.clip(M,0,1)*255+.5).astype('u1')[...,None];cv2.imwrite(OUT+'awan.webp',im[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,86]);print(im.shape,os.path.getsize(OUT+'awan.webp')//1024,'KB')
# pratinjau dengan matahari kiri atas
s=np.array([-.62,.70,.36]);q=s*s;P=(A if 0 else B)[...,0]*q[0]+A[...,1]*q[1]+A[...,2]*q[2];c=P[...,None]*np.array([1.55,1.42,1.22])*1.5+A[...,1:2]*np.array([.28,.36,.50])*.9+np.array([.12,.16,.22]);bg=np.array([.045,.12,.20]);c=c*M[...,None]+bg*(1-M[...,None]);c=c/(1+c*.55);cv2.imwrite('/tmp/aw.jpg',(np.clip(c,0,1)**(1/2.2)*255).astype('u1')[...,::-1],[1,92])
