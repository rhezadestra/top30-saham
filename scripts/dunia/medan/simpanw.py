import numpy as np,cv2,os
a=np.load('/home/claude/dunia/kerja/m/warna.npy');O='/home/claude/top30-saham/data/dunia/'
for n,w,q in(('tanah.webp',4096,88),('tanah_k.webp',2048,82)):
    b=a if w==a.shape[1] else cv2.resize(a,(w,round(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA);cv2.imwrite(O+n,b[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q]);print(n,b.shape,os.path.getsize(O+n)//1024,'KB')
