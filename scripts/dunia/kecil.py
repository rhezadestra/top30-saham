# versi separuh ukuran untuk HP
import cv2,glob,os
O='/home/claude/top30-saham/data/dunia/';t=0
for f in sorted(glob.glob(O+'k_*.webp'))+[O+'rinci.webp',O+'rinci_n.webp']:
    if f.endswith('_k.webp') and not f.endswith('U_K.webp'):continue
    a=cv2.imread(f,cv2.IMREAD_UNCHANGED if 'rinci' in f else cv2.IMREAD_COLOR);a=a if a.ndim==3 and 'rinci' not in f else (cv2.cvtColor(a,cv2.COLOR_BGR2GRAY) if a.ndim==3 else a);b=cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA);g=f[:-5]+'_k.webp';cv2.imwrite(g,b,[cv2.IMWRITE_WEBP_QUALITY,80]);t+=os.path.getsize(g)
print('total',t//1024,'KB')
