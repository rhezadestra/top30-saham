import cv2,numpy as np,glob,sys,math,os
R='/home/claude/dunia/repo/polyhaven-hdris-pure-skies/';OUT='/home/claude/top30-saham/data/dunia/'
def baca(n):return cv2.imread(glob.glob(R+n+'/*_2k.hdr')[0],cv2.IMREAD_UNCHANGED)[...,::-1].astype('f4')
if __name__=='__main__':
    for n in('kloofendal_48d_partly_cloudy_puresky','kloofendal_38d_partly_cloudy_puresky','qwantani_moonrise_puresky','table_mountain_2_puresky'):
        a=baca(n);l=a@np.array([.3,.6,.1]);b=cv2.GaussianBlur(np.minimum(l,2000),(0,0),6);y,x=np.unravel_index(b.argmax(),b.shape);print(n,a.shape,'matahari: elev',round(90-y/a.shape[0]*180,1),'az',round(x/a.shape[1]*360,1),'persentil atas',np.percentile(l[:512],[5,50,95]).round(2),'zenit',a[20:60].mean((0,1)).round(2),'ufuk',a[490:510].mean((0,1)).round(2))
    a=baca('kloofendal_48d_partly_cloudy_puresky')[:512];az=214.1/360;tj=math.degrees(math.atan2(.24,-.70))/360;a=np.roll(a,int(round((tj-az)*2048)),1);x=a*.86;x=np.where(x<.6,x,.6+.4*(1-np.exp(-(x-.6)/.4)));s=np.where(x<.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-6),1/2.4)-.055);im=(np.clip(s,0,1)*255+.5).astype('u1')
    for n,w in(('langit.webp',2048),('langit_k.webp',1024)):b=cv2.resize(im,(w,w//4),interpolation=cv2.INTER_AREA);cv2.imwrite(OUT+n,b[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,86]);print(n,os.path.getsize(OUT+n)//1024,'KB')
    lin=np.power(im.astype('f4')/255,2.2)*1.25;y=(np.arange(512)+.5)/1024*np.pi;w=np.sin(y)*np.cos(y);print('iradiasi/pi',(lin.mean(1)*w[:,None]).sum(0)/w.sum());cv2.imwrite('/tmp/l.jpg',im[...,::-1])
