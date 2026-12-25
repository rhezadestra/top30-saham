import numpy as np,cv2,sys
def shade(h,st=.25,sun=(-.70,.62,.24)):
    gz,gx=np.gradient(h,st);n=np.stack([-gx,np.ones_like(h),-gz],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);s=np.array(sun);s=s/np.linalg.norm(s);return np.clip(n@s,0,1)
def warna(h):
    d=shade(h);c=np.where((h<=0)[...,None],np.array([.55,.40,.12]),np.array([.35,.55,.45]));return (np.clip(c*(.25+.9*d[...,None]),0,1)*255).astype('u1')
if __name__=='__main__':
    out=[]
    for f in sys.argv[2:]:
        h=np.load(f) if f.endswith('npy') else np.fromfile(f,'f4').reshape((641,801) if f in('b2.f32','e2.f32') else (1281,1601));a=warna(cv2.resize(h,(1000,800),interpolation=cv2.INTER_AREA) if h.shape[1]!=801 else h);out.append(cv2.resize(a,(1000,800)))
    cv2.imwrite(sys.argv[1],np.concatenate(out,1))
