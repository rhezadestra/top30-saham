# pulau pasir kecil di laut selatan (tempat tombol buat folder): gosong pasir, dataran karang, lalu tubir
from tutupan import *
if not os.path.exists('tinggi0.npy'):np.save('tinggi0.npy',h)
h=np.load('tinggi0.npy');cx,cz=-30.,77.5;u=(X-cx);v=(Z-cz)-.018*u*u+.6;c,q=np.cos(.22),np.sin(.22);a=u*c+v*q;b=-u*q+v*c
r=np.hypot(a/1.62,b)*(1+.55*(fbm(X*.16+3,Z*.16+1,4)-.5));p=np.interp(r,[0,1.0,2.0,3.0,3.7,4.6,6.0,7.4,8.8,10.2,12],[1.62,1.5,1.05,.42,.0,-.42,-.75,-1.35,-3.2,-6.5,-11]);p+=(fbm(X*.35+9,Z*.35,3)-.5)*.35*ss(6.5,2,r)+(fbm(X*.3+2,Z*.3+8,4)-.5)*1.1*ss(3.8,5.2,r)*ss(9,7,r)
m=r<12;h=np.where(m,np.maximum(h,p),h).astype('f4');np.save('tinggi.npy',h);print('pulau',h[m].max(),(h[m]>0).sum()*.0625)
