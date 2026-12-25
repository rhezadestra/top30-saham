from bentuk import *
from lihat import warna
import sys
t0=time.time();SL=I['SL'];CT=I['CT']
# ---- 1) pegunungan hasil erosi aliran
b2=np.fromfile('b2.f32','f4').reshape(641,801);x,z=X[::2,::2],Z[::2,::2];rg=np.random.default_rng(4)
n=fbm(x*.09,z*.09,5)*1.6+fbm(x*.02+3,z*.02,3)*2+rg.random(x.shape).astype('f4')*.25
np.where(b2>0,np.minimum(b2,.05+n*np.minimum(b2,1)*.8),b2).astype('f4').tofile('awal.f32');(np.exp((fbm(x*.045+8,z*.045+1,4)-.5)*2.6)*mix(1,.16,ss(62,14,np.hypot(x-30,z+142)))).astype('f4').tofile('keras.f32')
r=lambda*q:subprocess.run(['./erosi',*map(str,q)],check=True)
r('a',801,641,.5,'b2.f32','w2.f32','e2.f32',280,.050,.46,.030);e=np.fromfile('e2.f32','f4').reshape(641,801);h=cv2.resize(e,(nx,nz),interpolation=cv2.INTER_CUBIC)
s=np.load('s.npy');dr=rd('dr');cd=rd('cd');wb=1-np.exp(-((Z-12)/10)**2);dr=np.where(dr<60,np.maximum(0,dr+(fbm(X*.055+2,Z*.055+7,3)-.5)*15*wb+(fbm(X*.3,Z*.3,3)-.5)*1.2),dr).astype('f4');np.save('dr2.npy',dr)
# kawah gunung api
dv=np.hypot(X-30,Z+142);an=np.arctan2(Z+142,X-30);rim=5.4+1.1*(fbm(np.cos(an)*1.6+4,np.sin(an)*1.6+4,3)-.5)*2;top=float(h[dv<9].max());print('puncak',top);h=np.where(dv<11,mix(np.minimum(h,top-1.2+1.6*(fbm(X*.5,Z*.5,3)-.5)),h,ss(rim*.98,rim*1.35,dv)),h);h=np.where(dv<rim,h-9*(1-(dv/rim)**2.2),h)
# dataran rendah: bukit dilunakkan
low=ss(-34,-62,Z);h=np.where(s>0,h*mix(.62,1,np.maximum(low,ss(9,20,h)))+.35*(1-low),h)
land=2.3*(1-np.exp(-np.maximum(s,0)/4.5));h=np.where(s>0,mix(land,np.maximum(h,land*.8),ss(2,16,s)),0)
# ---- 2) dasar laut: pantai landai, dataran karang, lalu tubir
reef=fbm(X*.09+4,Z*.09,4);rz=np.interp(s,[-60,-34,-22,-15,-9,-5,-2,0],[-10,-9.5,-6.2,-2.6,-1.7,-1.35,-.62,0]);dp=np.maximum(-10,s*.42);kr=clamp((fbm(X*.02+9,Z*.02+1,3)-.36)/.16);sea=mix(dp,rz-(reef-.5)*2.2*ss(-2,-7,s)*ss(-30,-15,s),kr)
for q,rr in(((-84,30),30),((82,60),22),((60,92),22),((-30,84),24),((-58,58),20)):sea=mix(sea,np.minimum(sea,dp-1.5),ss(rr+10,rr-6,np.hypot(X-q[0],Z-q[1]))*ss(-3,-8,s))
tp=np.maximum(np.maximum(ss(150,168,np.abs(X)),ss(73,87,Z)),ss(-160,-177,Z));sea=mix(sea,-11,tp);h=np.where(s>0,h,np.minimum(sea,-.02)).astype('f4')
nat=h.copy()
# ---- 3) sungai, lahan, kota
k=(dr<24)&(h>-1.6);h=np.where(k,mix(-1.6,h,ss(1.6,mix(5,23,clamp(h/18)),dr)),h)
nb=fbm(X*.07,Z*.07,2)-.5;pad=np.zeros_like(h)
for q in SL:
    if q.get('sea') or q.get('city'):continue
    d=np.hypot(X-q['x'],Z-q['z'])*(1+.12*nb);wd=13+clamp((h-q['y'])*.9,0,15);h=np.where(d<q['r']+wd,mix(q['y'],h,ss(q['r'],q['r']+wd,d)),h);pad=np.maximum(pad,ss(q['r']+3,q['r']-.5,d))
h=np.where(cd<9,np.where(cd<=0,CT['y'],mix(CT['y'],h,ss(0,mix(1.7,9,clamp(h/2)),cd))),h);h=np.where((dr<6)&(cd>0),np.minimum(h,mix(-1.6,h,ss(1.6,5,dr))),h).astype('f4')
# ---- 4) jalan: badan jalan digali dan ditimbun mengikuti lereng
at=lambda a,px,pz:cv2.remap(a.astype('f4'),((np.asarray(px)+200)/st).astype('f4')[None],((np.asarray(pz)+210)/st).astype('f4')[None],cv2.INTER_LINEAR)[0]
dj=np.full_like(h,99);hj=np.zeros_like(h);from scipy.ndimage import gaussian_filter1d
RP=[]
for R_ in I['roads']:
    p=np.array(R_['p'],'f4');y=at(h,p[:,0],p[:,1]);yb=np.where(y<1.0,np.nan,y);m=np.isnan(yb)
    if m.any():ix=np.arange(len(yb));yb[m]=np.interp(ix[m],ix[~m],yb[~m])
    ys=gaussian_filter1d(yb,7,mode='nearest');ys=np.where(m,-9,ys);RP.append((p,ys,m))
    for (px,pz),yy,mm in zip(p,ys,m):
        if mm:continue
        i0=int((px+200)/st);j0=int((pz+210)/st);R0=22;a=slice(max(0,j0-R0),j0+R0+1);b=slice(max(0,i0-R0),i0+R0+1);d=np.hypot(X[a,b]-px,Z[a,b]-pz);q=d<dj[a,b];dj[a,b]=np.where(q,d,dj[a,b]);hj[a,b]=np.where(q,yy,hj[a,b])
jl=(dj<6)&(cd>.4);h=np.where(jl,mix(hj,h,ss(1.05,4.6,dj)),h).astype('f4')
# ---- 5) alur air halus di lereng, longsoran; lahan, jalan, kota, dan sungai dikunci
w=ss(.3,3,s)*(1-pad)*ss(1.2,3.2,dj)*ss(0,2,cd)*ss(2.2,6,dr);w=w.astype('f4');w.tofile('w3.f32');h.astype('f4').tofile('l3.f32')
h3=h.copy();r('t',nx,nz,.25,'l3.f32','w3.f32','l4.f32',700000,3,.55,.06);dl=np.fromfile('l4.f32','f4').reshape(nz,nx)-h3;print('ukiran',np.percentile(dl,[1,10,50,90,99]));lim=.16+.5*ss(4,16,h3);h=(h3+np.tanh(dl/lim)*lim).astype('f4');h.tofile('l4.f32');r('l',nx,nz,.25,'l4.f32','w3.f32','l5.f32',14,1.35);h=np.fromfile('l5.f32','f4').reshape(nz,nx)
h=np.where((h>-.35)&(h<.10)&(w>0)&(s>1.2),.10,h);np.save('tinggi.npy',h.astype('f4'));np.save('dj.npy',dj.astype('f4'));np.save('pad.npy',pad.astype('f4'));np.save('nat.npy',nat)
a=cv2.resize(h,(1600,1280),interpolation=cv2.INTER_AREA);cv2.imwrite('/tmp/h1.jpg',warna(a));print('selesai',round(time.time()-t0,1),h.max(),h.min(),'lereng maks',np.hypot(*np.gradient(h,.25)).max())
