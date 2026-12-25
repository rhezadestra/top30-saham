# Lembar bahan bangunan 6x4 ubin 512 px: warna (sRGB) dan arah permukaan (abu-abu, x | y)
import cv2,numpy as np,glob,os,subprocess
R='/home/claude/dunia/repo/';OUT='/home/claude/top30-saham/data/dunia/';N=512
def ambil(n):
    g=glob.glob(R+'*/'+n+'/1k/*_diff_1k.jpg')+glob.glob(R+'*/'+n+'/1K-JPG/*_Color.jpg')
    if g:return g[0]
    for r in sorted(os.listdir(R)):
        if not r.startswith('polyhaven-textures'):continue
        L=subprocess.run(['git','-C',R+r,'ls-tree','-r','--name-only','HEAD'],capture_output=True,text=True).stdout.split('\n');F=[f for f in L if f.startswith(n+'/1k/') and ('_diff_' in f or '_nor_gl_' in f)]
        if F:subprocess.run(['git','-C',R+r,'-c','gc.auto=0','checkout','-q','HEAD','--']+F);return ambil(n)
    raise SystemExit('tidak ada '+n)
def foto(n):
    f=ambil(n);a=cv2.resize(cv2.imread(f)[...,::-1],(N,N),interpolation=cv2.INTER_AREA).astype('f4')/255;g=f.replace('_diff_','_nor_gl_').replace('_Color','_NormalGL');m=cv2.resize(cv2.imread(g)[...,::-1],(N,N),interpolation=cv2.INTER_AREA).astype('f4')/255;return a**2.2,m[...,:2]*2-1
def netral(a,t=.62,hue=.12,c=1.):  # rona dibuang, rata-rata terang t; warna akhir dari cat tiap bagian
    l=a@np.array([.3,.59,.11]);l=l[...,None];r=a/np.maximum(l,.01);r=1+np.clip(r-r.mean((0,1)),-hue,hue);q=(l/l.mean());q=1+(q-1)*c;return np.clip(q*r*t,0,1)
def rona(a,c,hue=.25,k=1.):
    m=a.reshape(-1,3).mean(0);r=a/m;l=(r@np.array([.3,.59,.11]))[...,None];q=np.clip(r/np.maximum(l,.02),1-hue,1+hue)*(1+(l-1)*k);return np.clip(q*(np.array(c)/255)**2.2,0,1)
def dari(h,s=1.):  # tinggi -> arah permukaan
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;l=np.sqrt(1+gx*gx+gy*gy);return np.stack([-gx/l,gy/l],-1)
rg=np.random.default_rng(5);y,x=np.mgrid[0:N,0:N]/N
def nz(f,o=4):
    s=0;a=1;t=0
    for k in range(o):
        m=f*2**k;g=rg.random((m,m)).astype('f4');g=np.pad(g,((0,1),(0,1)),'wrap');s=s+a*cv2.resize(cv2.resize(g,None,fx=8,fy=8,interpolation=cv2.INTER_CUBIC),(N,N),interpolation=cv2.INTER_AREA);t+=a;a*=.55
    return s/t
def jendela():  # 4x4 jendela kantor dengan kusen dan tirai
    c=np.ones((N,N,3),'f4')*.60;h=np.ones((N,N),'f4');n=4
    for j in range(n):
        for i in range(n):
            a,b=int((i+.10)*N/n),int((i+.90)*N/n);p,q=int((j+.24)*N/n),int((j+.84)*N/n);v=rg.uniform(.035,.085);c[p:q,a:b]=np.array([.55,.78,1.])*v*1.5;k=rg.random();e=int(p+(q-p)*rg.uniform(.15,.7)) if k<.4 else p;c[p:e,a:b]=np.array([.34,.33,.30])*rg.uniform(.7,1.1);h[p:q,a:b]=.3;m=(a+b)//2;c[p:q,m-2:m+2]=.40;h[p:q,m-2:m+2]=.7
    return c*(.92+.16*nz(8)[...,None]),dari(cv2.GaussianBlur(h,(0,0),1.2),1.6)
def kaca():  # dinding tirai kaca 4x4
    c=np.zeros((N,N,3),'f4');h=np.ones((N,N),'f4');n=4;s=N//n
    for j in range(n):
        for i in range(n):c[j*s:(j+1)*s,i*s:(i+1)*s]=np.array([.42,.66,.85])*rg.uniform(.07,.13)
        c[j*s:j*s+int(s*.2)]*=.55
    for k in range(n):c[k*s:k*s+4]=.32;c[:,k*s:k*s+4]=.32;h[k*s:k*s+4]=1.6;h[:,k*s:k*s+4]=1.6
    return c,dari(cv2.GaussianBlur(h,(0,0),1.),1.2)
def surya():
    c=np.ones((N,N,3),'f4')*np.array([.012,.022,.060]);h=np.ones((N,N),'f4');m=N//4
    for k in range(0,N,m//4):c[k:k+2]=.06;c[:,k:k+2]=.06
    for k in range(0,N,m):c[k:k+5]=.42;c[:,k:k+5]=.42;h[k:k+5]=2;h[:,k:k+5]=2
    return c,dari(cv2.GaussianBlur(h,(0,0),1.),.8)
def bahaya():
    k=(((x+y)*8)%1<.5)[...,None];c=np.where(k,np.array([.62,.40,.02]),np.array([.02,.02,.02]))*(.8+.4*nz(12)[...,None]);return c.astype('f4'),np.zeros((N,N,2),'f4')
F=lambda n,f,*a,**k:(lambda t:(f(t[0],*a,**k),t[1]))(foto(n))
B=[F('concrete_floor_worn_001',rona,(176,172,164)),F('aerial_asphalt_01',rona,(74,74,76),k=.8),F('corrugated_iron',netral,.66,c=.45),F('worn_corrugated_iron',netral,.60,.10,.8),F('blue_metal_plate',netral,.66,.06,.7),F('rusty_metal_05',rona,(122,72,44),k=.9),
   F('metal_plate_02',netral,.42,c=.6),jendela(),F('gravel_stones',rona,(34,33,34),.05),F('dirt_aerial_03',rona,(160,128,94)),F('red_mud_stones',rona,(158,82,46),k=.8),F('rocks_ground_09',rona,(140,134,124)),
   F('gravel_floor_02',rona,(150,146,138),k=.8),F('clay_roof_tiles_02',netral,.52,.22,.9),F('white_plaster_02',netral,.72,.05,.7),F('container_side',netral,.62,.05,.7),F('Grass004',rona,(92,108,46)),surya(),
   F('brown_planks_03',rona,(140,112,80)),bahaya(),F('metal_grate_rusty',netral,.36,.05,.8),F('painted_metal_shutter',netral,.62,.05,.8),F('exterior_wall_cladding_03',netral,.74,.04,.6),kaca()]
assert len(B)==24
srgb=lambda v:np.where(v<.0031308,v*12.92,1.055*np.power(np.maximum(v,1e-7),1/2.4)-.055)
C=np.zeros((4*N,6*N,3),'f4');X=np.zeros((4*N,6*N),'f4');Y=X.copy()
for i,(c,n) in enumerate(B):j,k=divmod(i,6);C[j*N:j*N+N,k*N:k*N+N]=c;X[j*N:j*N+N,k*N:k*N+N]=n[...,0];Y[j*N:j*N+N,k*N:k*N+N]=n[...,1]
im=(np.clip(srgb(C),0,1)*255+.5).astype('u1');nm=(np.clip(np.concatenate([X,Y],1)*.5+.5,0,1)*255+.5).astype('u1')
def simpan(n,a,q):cv2.imwrite(OUT+n,a,[cv2.IMWRITE_WEBP_QUALITY,q]);print(n,a.shape,os.path.getsize(OUT+n)//1024,'KB')
r=lambda a:cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA)
simpan('bahan.webp',im[...,::-1],80);simpan('bahan_n.webp',nm,74);simpan('bahan_k.webp',r(im)[...,::-1],80);simpan('bahan_n_k.webp',r(nm),74);cv2.imwrite('/tmp/bh.jpg',cv2.resize(im[...,::-1],(1536,1024),interpolation=cv2.INTER_AREA),[1,86])
