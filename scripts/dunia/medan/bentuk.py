import numpy as np,json,subprocess,time,cv2
I=json.load(open('info.json'));nx,nz=I['nx'],I['nz'];st=I['st'];rd=lambda n:np.fromfile(n+'.f32','f4').reshape(nz,nx)
X,Z=np.meshgrid(-200+np.arange(nx)*st,-210+np.arange(nz)*st);X=X.astype('f4');Z=Z.astype('f4')
def h2(x,y):s=np.sin(x*127.1+y*311.7)*43758.5453;return s-np.floor(s)
def vn(x,y):
    i=np.floor(x);j=np.floor(y);u=x-i;v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return (h2(i,j)*(1-u)+h2(i+1,j)*u)*(1-v)+(h2(i,j+1)*(1-u)+h2(i+1,j+1)*u)*v
def fbm(x,y,o=5):
    x=np.asarray(x,'f8');y=np.asarray(y,'f8');a=.5;s=0;n=0
    for _ in range(o):s=s+a*vn(x,y);n+=a;x=x*2.03+17.1;y=y*2.03+9.7;a*=.5
    return (s/n).astype('f4')
clamp=lambda v,a=0,b=1:np.minimum(b,np.maximum(a,v))
def ss(a,b,v):v=clamp((v-a)/(b-a));return v*v*(3-2*v)
mix=lambda a,b,k:a+(b-a)*k
if __name__=='__main__':
    co=rd('co');dr=rd('dr');cd=rd('cd');s=co;t0=time.time()
    # garis pantai sedikit lebih berliku, teluk kecil dan tanjung batu
    s=s+(fbm(X*.11+5,Z*.11+2,3)-.5)*5*ss(-14,0,s)*ss(14,2,s)*ss(3,9,cd)
    land=2.3*(1-np.exp(-np.maximum(s,0)/4.5));f=ss(8,40,s);base=land+(fbm(X*.024+40,Z*.024,4)-.42)*9*f
    m=ss(-54,-108,Z+(fbm(X*.02,np.full_like(X,4.),3)-.5)*34)
    # punggungan: beberapa puncak besar agar siluetnya khas
    P=[(-74,-112,34,24,24),(-104,-96,24,20,20),(-28,-118,34,26,20),(78,-112,36,26,22),(112,-94,26,22,20),(-128,-78,18,18,20),(136,-66,14,16,20),(4,-98,18,20,14),(-52,-92,12,16,14),(100,-126,20,20,16)]
    mt=np.zeros_like(X)
    for a,b,h,sx,sz in P:mt=np.maximum(mt,h*np.exp(-(((X-a)/sx)**2+((Z-b)/sz)**2)*.9))+.18*np.minimum(mt,h*np.exp(-(((X-a)/sx)**2+((Z-b)/sz)**2)*.9))
    base=base+(mt*(.72+.55*fbm(X*.03+9,Z*.03+4,4))+m*(3+7*fbm(X*.035,Z*.035+20,4)))*ss(4,34,s)
    a=ss(112,146,np.abs(X+4))*ss(-6,-44,Z);base=base+a*fbm(X*.03,Z*.03+9,4)*9*ss(4,24,s)
    dv=np.hypot(X-30,Z+142);an=np.arctan2(Z+142,X-30);v=66*np.exp(-dv/25)*(1+.05*(fbm(np.cos(an)*2.2+5,np.sin(an)*2.2+dv*.015,3)-.5)*ss(5,26,dv));base=np.maximum(base,base*.42+v)*np.where(s>0,1,1)
    base=np.where(s>0,np.maximum(base,.02),np.maximum(-10,s*.42)).astype('f4')
    # bobot erosi: penuh di darat, nol di laut
    w=(ss(0,3,s)).astype('f4');k=2
    b2=cv2.resize(base,(801,641),interpolation=cv2.INTER_AREA);w2=cv2.resize(w,(801,641),interpolation=cv2.INTER_AREA);b2.tofile('b2.f32');w2.tofile('w2.f32')
    r=lambda*q:subprocess.run(['./erosi',*map(str,q)],check=True)
    r('a',801,641,.5,'b2.f32','w2.f32','e2.f32',130,.042,.46,.03);print('aliran',round(time.time()-t0,1))
    e=np.fromfile('e2.f32','f4').reshape(641,801);print('tinggi',b2.max(),e.max())
    # skala agar puncak kembali tinggi, lalu naikkan ke kisi halus
    g=cv2.resize(e,(nx,nz),interpolation=cv2.INTER_CUBIC);np.save('e2.npy',g);land3=np.where(s>0,g,np.maximum(-10,s*.42)).astype('f4')
    land3.tofile('l3.f32');w.tofile('w3.f32');r('t',nx,nz,.25,'l3.f32','w3.f32','l4.f32',2600000,4,5,.30);r('l',nx,nz,.25,'l4.f32','w3.f32','l5.f32',14,1.25);print('tetes',round(time.time()-t0,1))
    h=np.fromfile('l5.f32','f4').reshape(nz,nx);np.save('alam.npy',h);np.save('s.npy',s.astype('f4'));print('akhir',h.max(),h.min())
