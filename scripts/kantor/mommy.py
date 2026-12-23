# Mommy: avatar berhijab Rocketbox Female_Adult_06 yang diolah untuk aplikasi ini.
# bentuk(): wajah lebih ramping, mata sedikit lebih besar, senyum tipis, rumbai kerudung dilepas, kain dipisah dari kulit, permukaan dihaluskan.
# tekstur(): kulit cerah, riasan lembut, hijab merah muda pucat, baju merah muda. Hasil: tx/f202_{head,hijab_body,body,opacity}_*.png
import numpy as np,cv2,os
from people import R
D=R+'Avatars/Adults/Female_Adult_06/Textures/';TX='/home/claude/mk/tx/'
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def pahat(P,face):
    P=P.astype('f8').copy();x,y,z=P.T.copy();f=face
    g=lambda cx,cy,rx,ry:np.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2)) # bobot di bidang depan
    fr=ss(.0,.03,z)
    # mata 9% lebih besar (kelopak, bola mata, bulu mata ikut bersama)
    for s in(-1,1):
        cx,cy=s*.0315,1.6115;r=np.hypot((x-cx)/1.15,y-cy);w=.10*(1-ss(.013,.030,r))*ss(.015,.03,z)*f;P[:,0]+=(x-cx)*w;P[:,1]+=(y-cy)*w*1.15
    # rahang dan dagu lebih ramping, dagu sedikit naik
    w=(1-ss(1.525,1.60,y))*ss(1.47,1.50,y);P[:,0]-=x*.085*w*ss(-.06,.0,z);P[:,1]+=.0045*(1-ss(1.512,1.55,y))*ss(1.48,1.505,y)*fr*f
    # tulang pipi sedikit terisi
    for s in(-1,1): P[:,2]+=.0016*g(s*.036,1.589,.014,.011)*fr*f
    # hidung lebih kecil: sayap merapat, ujung mundur dan naik
    w=g(0,1.578,.026,.013)*ss(.045,.056,z)*f;P[:,0]-=x*.20*w;P[:,2]-=.0042*g(0,1.581,.012,.011)*ss(.055,.07,z)*f;P[:,1]+=.0018*g(0,1.578,.014,.009)*ss(.05,.065,z)*f
    w=g(0,1.60,.012,.016)*ss(.05,.06,z)*f;P[:,0]-=x*.12*w
    # bibir: sudut naik (senyum tipis), sedikit lebih penuh
    for s in(-1,1): w=g(s*.0225,1.5515,.0085,.0075)*fr*f;P[:,1]+=.0030*w;P[:,0]+=s*.0010*w
    w=g(0,1.552,.016,.008)*ss(.03,.045,z)*f;P[:,2]+=.0010*w;P[:,1]+=(y-1.5518)*.12*w
    # kerudung dirapatkan ke bawah dagu
    w=g(0,1.497,.042,.026)*ss(-.01,.03,z)*(1-f);P[:,1]+=.013*w;P[:,2]-=.004*w
    q=(1-ss(1.33,1.45,y))*(1-f);rr=np.hypot(x,z+.02)+1e-6;P[:,0]+=x/rr*.009*q;P[:,2]+=(z+.02)/rr*.009*q # beri jarak dari lengan baju
    return P
def halus(m,a=.72): # bagi empat tiap segitiga, titik tengah dilengkungkan menurut normal (Phong tessellation)
    P,N,U,W,T=m['P'].astype('f8'),m['N'].astype('f8'),m['UV'],m['W'],m['T'];E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);e,iv=np.unique(E,axis=0,return_inverse=True);iv=iv.ravel();i,j=e.T;M=(P[i]+P[j])/2
    pr=lambda q,k:q-((q-P[k])*N[k]).sum(1,keepdims=True)*N[k];Q=(pr(M,i)+pr(M,j))/2;c=((N[i]*N[j]).sum(1,keepdims=True)>.35);M=np.where(c,M+(Q-M)*a,M);n=N[i]+N[j];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    k=len(P);t=len(T);A,B,C=iv[:t]+k,iv[t:2*t]+k,iv[2*t:]+k;F=np.concatenate([np.stack(q,1) for q in((T[:,0],A,C),(A,T[:,1],B),(C,B,T[:,2]),(A,B,C))])
    return dict(P=np.r_[P,M],N=np.r_[N,n],UV=np.r_[U,(U[i]+U[j])/2],W=np.r_[W,(W[i]+W[j])/2],T=F)
def normal(m): # hitung ulang normal setelah dipahat, dilas menurut posisi
    P,T=m['P'],m['T'];_,w=np.unique(np.round(P,5),axis=0,return_inverse=True);w=w.ravel();fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);n=np.zeros((w.max()+1,3));[np.add.at(n,w[T[:,k]],fn) for k in range(3)];n=n[w];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;return n
def pilih(m,t):
    T=m['T'][t];u,i=np.unique(T,return_inverse=True);return dict(P=m['P'][u],N=m['N'][u],UV=m['UV'][u],W=m['W'][u],T=i.reshape(-1,3))
def bentuk(mesh):
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    M=dict(mesh);h=M['f202_head'];T=h['T'];n=len(h['P']);_,l=connected_components(coo_matrix((np.ones(len(T)*2),(T[:,[0,1]].ravel(),T[:,[1,2]].ravel())),(n,n)),False)
    U,P=h['UV'],h['P'];kain=np.zeros(n,bool)
    for c in range(l.max()+1):
        q=l==c;u0,v0=U[q].min(0);kain[q]=not((u0>.22 and v0>.38 and U[q][:,0].max()<.77 and P[q][:,2].max()>.07) or P[q][:,1].min()>1.53) # selain wajah, mata, dan mulut
    o=M['f202_opacity'];lash=(o['P'][:,1]>1.59);out=[]
    def ubah(m,face):
        a=normal(m);m=dict(m,P=pahat(m['P'],face));b=normal(m);N=m['N']+(b-a);m['N']=N/np.linalg.norm(N,axis=1,keepdims=True);return m
    kulit=ubah(pilih(h,~kain[T[:,0]]),1.);cl=ubah(pilih(h,kain[T[:,0]]),0.);op=ubah(pilih(o,lash[o['T']].all(1)),1.)
    return [('f202_body',M['f202_body']),('f202_head',halus(kulit)),('f202_hijab_body',halus(cl)),('f202_opacity',op)]
lab=lambda rgb:cv2.cvtColor(np.float32([[rgb]])/255,cv2.COLOR_RGB2LAB)[0,0]
def buka(n):
    from PIL import Image;a=np.array(Image.open(D+n+'.tga'));return a[...,[2,1,0]+([3] if a.shape[2]==4 else [])].copy()
def ke(l): return np.clip(cv2.cvtColor(l,cv2.COLOR_LAB2BGR)*255,0,255).astype('u1')
bl=lambda a,s:cv2.GaussianBlur(a,(0,0),s) if s<20 else cv2.resize(cv2.GaussianBlur(cv2.resize(a,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),s/8),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)
def isi(lb,m): # sebar warna di dalam masker ke luar supaya tepi UV tidak berpinggiran gelap
    k=m.astype('f4');w=0;s=0
    for g,a in((3,1.),(12,.05),(60,.002)): b=bl(k,g);s=s+a*bl(lb*k[...,None],g);w=w+a*b
    return np.where(m[...,None],lb,s/np.maximum(w,1e-7)[...,None])
KULIT=(243,203,189);HIJAB=(240,206,208);BAJU=(231,158,174)
def tekstur():
    c=buka('f202_head_color')[...,:3];H=c.shape[0];L=cv2.cvtColor(c.astype('f4')/255,cv2.COLOR_BGR2LAB);yy,xx=np.mgrid[0:H,0:H].astype('f4');mx=np.abs(xx-1024) # wajah simetris terhadap x=1024
    b,g,r=[c[...,i].astype('f4') for i in range(3)];pol=np.zeros((H,H),'u1');cv2.fillPoly(pol,[np.int32([[1024,210],[1230,240],[1372,390],[1470,640],[1540,840],[1605,935],[1560,1010],[1480,1050],[1385,1200],[1290,1262],[1000,1248],[700,1220],[590,1160],[540,1080],[430,965],[530,790],[600,600],[670,400],[760,300],[900,225]])],1)
    sk=(pol>0)&(c.sum(2)>60)
    # masker fitur
    el=lambda cx,cy,rx,ry:np.hypot((mx-cx)/rx,(yy-cy)/ry);eye=1-ss(.95,1.35,el(141,582,78,46));lubang=1-ss(.92,1.06,el(141,584,54,23))
    brow=np.zeros((H,H),'f4');pt=np.float32([[1066,506],[1066,522],[1100,520],[1150,508],[1195,506],[1230,520],[1252,538],[1236,512],[1200,494],[1150,493],[1100,500]]);
    for s in(1,-1): q=pt.copy();q[:,0]=1024+s*(q[:,0]-1024);cv2.fillPoly(brow,[np.int32(q*16)],1.,cv2.LINE_AA,4)
    bw=bl(brow,14);bw=np.clip(bw*2.2,0,1)
    lp=np.zeros((H,H),'f4');cv2.fillPoly(lp,[np.int32(np.float32([[922,832],[960,808],[1000,793],[1024,800],[1048,793],[1088,808],[1130,832],[1100,858],[1062,874],[1024,877],[986,874],[950,858]])*16)],1.,cv2.LINE_AA,4);lips=bl(lp,3)
    nos=np.clip(sum(1-ss(.7,1.5,np.hypot((xx-cx)/20,(yy-725)/17)) for cx in(995,1053)),0,1)
    fit=np.clip(eye+bw+lips+nos,0,1);ok=(sk&(fit<.05)).astype('f4')
    # kulit: warna dasar rata dan cerah, pori halus tetap ada
    def rendah(s): return bl(L*ok[...,None],s)/np.maximum(bl(ok,s),1e-4)[...,None]
    lo=rendah(64);mi=rendah(7);T=lab(KULIT);mean=lo[ok>0].mean(0);fine=np.where((ok>0)[...,None],L-mi,0);mid=mi-lo
    S=T+(lo-mean)*np.float32([.34,.26,.16])+np.clip(mid,-9,9)*np.float32([.38,.30,.25])+np.clip(fine,-5,5)*np.float32([.55,.35,.35])
    feat=lambda kL,kc:T+(L-mean)*np.float32([kL,kc,kc])
    # kelopak: garis mata atas tetap, bayangan bawah dilembutkan
    E=L.copy();up=ss(612,560,yy) if 0 else 1-ss(566,606,yy);E=T+(L-mean)*(np.float32([.34,.25,.25])+up[...,None]*np.float32([.52,.08,.08]));E[...,1]+=2*eye
    I=S*(1-eye[...,None])+E*eye[...,None];I=np.where((lubang>.5)[...,None],L*np.float32([1.05,.8,.8]),I)
    N_=feat(.55,.6);I=I*(1-nos[...,None])+N_*nos[...,None]
    # alis cokelat lembut, sedikit lebih tebal, helai asli dipertahankan
    hair=np.clip((bl(L[...,0],9)-L[...,0])/28,0,1)*bw;a=np.clip(bl(brow,3.6)*.72+hair*.75,0,.92);I=I*(1-a[...,None])+lab((96,68,60))*a[...,None]
    # bibir
    LP=lab((205,104,112))+(L-np.float32([54,30,18]))*np.float32([.75,.3,.3]);gl=np.exp(-((xx-1024)/36)**2-((yy-853)/8)**2)*5;LP[...,0]+=gl;I=I*(1-.86*lips[...,None])+LP*.86*lips[...,None]
    # pipi merona, sorot halus di dahi, hidung, dan dagu
    pk=np.exp(-((mx-205)/78)**2-((yy-700)/62)**2);I[...,1]+=9.5*pk;I[...,0]-=2.4*pk;I[...,2]+=1.*pk;I[...,1]+=2.*np.exp(-((mx)/26)**2-((yy-700)/22)**2)
    I[...,0]+=1.6*np.exp(-(mx/16)**2-((yy-640)/70)**2)+1.2*np.exp(-(mx/90)**2-((yy-400)/60)**2)
    A=isi(I.astype('f4'),sk);A=np.where(pol[...,None]>0,A,L);face=ke(A.astype('f4'));lain=(xx<720)&(yy>1230);M=np.where((bl((pol>0).astype('f4'),2)>.02)[...,None],ke(isi(I.astype('f4'),sk).astype('f4')),0);
    q=c.copy();ew=(np.hypot(xx-540,yy-1908)<130);e=cv2.cvtColor(q.astype('f4')/255,cv2.COLOR_BGR2LAB);wh=1-ss(40,48,np.hypot(xx-540,yy-1908));e[...,0]+=np.where(ew,(1-wh)*5,wh*5);e[...,1:]*=np.where(ew&(wh<.5),.62,1.)[...,None];q=np.where(ew[...,None],ke(e),q) # putih mata lebih jernih
    out=np.where((pol>0)[...,None],face,np.where(lain[...,None],q,M));cv2.imwrite(TX+'f202_head_color.png',cv2.resize(out,(1024,1024),interpolation=cv2.INTER_AREA))
    # kain hijab: lipatan asli, warna baru
    ka=(~(pol>0))&(c.sum(2)>200)&(np.abs(r-b)<40)&~lain|((~(pol>0))&(c.sum(2)>200)&(np.abs(r-b)<40)&(xx>330)&(yy>1540)&~ew);t=lab(HIJAB);K=np.empty_like(L);d=L[...,0]-86;K[...,0]=t[0]+np.where(d<0,d*1.7,d*.9);K[...,1]=t[1]-d*.12;K[...,2]=t[2]-d*.03;cl=ke(isi(K.astype('f4'),ka).astype('f4'));cv2.imwrite(TX+'f202_hijab_body_color.png',cv2.resize(cl,(1024,1024),interpolation=cv2.INTER_AREA))
    # badan: baju merah muda, tangan dan punggung kaki secerah wajah
    c=buka('f202_body_color')[...,:3];L=cv2.cvtColor(c.astype('f4')/255,cv2.COLOR_BGR2LAB);h=(yy<620)&((xx<740)|(xx>1360));sh=L[...,0]<34;kl=(h&(L[...,1]>9)&~sh);kw=bl(kl.astype('f4'),2);ms=L[kl].mean(0);S=T+(L-ms)*np.float32([.62,.5,.45]);S[...,1]+=1.5
    t=lab(BAJU);lum=L[...,0];rf=46.;K=np.empty_like(L);d=lum-rf;K[...,0]=t[0]+d*np.where(d<0,1.05,.85);sat=np.clip(1+d*.006,.7,1.1);K[...,1]=t[1]*sat;K[...,2]=t[2]*sat;sep=np.float32([24,8,2])+(L-np.float32([12,0,0]))*np.float32([.8,.3,.3]);sepatu=h&~kl
    O=np.where(sepatu[...,None],sep,K);O=O*(1-kw[...,None])+S*kw[...,None];hit=c.sum(2)<6;O=isi(O.astype('f4'),~hit);cv2.imwrite(TX+'f202_body_color.png',cv2.resize(ke(O.astype('f4')),(1024,1024),interpolation=cv2.INTER_AREA))
    for a,b in(('head','head'),('head','hijab_body'),('body','body')): cv2.imwrite(TX+f'f202_{b}_normal.png',cv2.resize(buka(f'f202_{a}_normal')[...,:3],(1024,1024),interpolation=cv2.INTER_AREA))
    o=buka('f202_opacity_color');o=o.copy();o[:,:1300,3]=0;cv2.imwrite(TX+'f202_opacity_color.png',o)
if __name__=='__main__': tekstur()
