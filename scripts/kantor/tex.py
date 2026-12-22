import numpy as np,os
from PIL import Image
os.makedirs('/home/claude/mk/tex',exist_ok=True);N=1024
def noise(seed,ax=1,ay=1,beta=2.0,lo=0,n=N):
    r=np.random.default_rng(seed);f=np.fft.fftfreq(n)*n;fx,fy=np.meshgrid(f,f);k=np.sqrt((fx*ax)**2+(fy*ay)**2);k[0,0]=1e9;k[k<lo]=1e9
    a=np.fft.ifft2(np.fft.fft2(r.standard_normal((n,n)))*k**(-beta/2)).real;a-=a.mean();a/=a.std();return a
def sv(n,rgb): Image.fromarray(np.clip(rgb*255,0,255).astype('uint8')).save(f'/home/claude/mk/tex/{n}.jpg',quality=88)
def nrm(n,h,s):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;l=np.sqrt(dx*dx+dy*dy+1);sv(n,np.dstack([-dx/l*.5+.5,dy/l*.5+.5,1/l*.5+.5]))
def lerp(a,b,t): return np.array(a)[None,None]*(1-t[...,None])+np.array(b)[None,None]*t[...,None]
def planks(name,A,B,cols,rows,seed,dark=.55):  # serat memanjang sumbu u
    r=np.random.default_rng(seed);g=noise(seed+1,9,1.0,2.1)*.55+noise(seed+2,26,1,1.5)*.45;out=np.zeros((N,N,3));H=np.zeros((N,N));yy,xx=np.mgrid[0:N,0:N];ph=N//rows
    for i in range(rows):
        off=int(r.random()*N);pl=N//cols
        for j in range(cols):
            m=((yy//ph)==i)&((((xx+off)%N)//pl)==j);sh=(int(r.integers(N)),int(r.integers(N)));q=np.roll(g,sh,(0,1));t=np.clip(.5+q*.17+(r.random()-.5)*.42,0,1);c=lerp(A,B,t);out[m]=c[m]
        gap=((yy%ph)<2)&((yy//ph)==i);e=((((xx+off)%N)%pl)<2)&((yy//ph)==i);out[gap|e]*=dark;H[gap|e]=-1.2
    sv(name,out);nrm(name+'_n',H+g*.12,1.0)
planks('oak',(.36,.235,.135),(.62,.45,.29),2,14,3)
planks('walnut',(.115,.062,.036),(.27,.155,.09),1,6,9)
c=noise(21,1,1,2.4)*.5+noise(22,1,1,1.3)*.5;sv('concrete',lerp((.30,.315,.335),(.46,.475,.495),np.clip(.5+c*.2,0,1)));nrm('concrete_n',noise(23,1,1,1.6),.12)
v=np.abs(noise(31,1,1.6,3.0));w=np.clip(1-v*3.2,0,1)**3+.5*np.clip(1-np.abs(noise(33,1,1.3,2.8))*6,0,1)**2;sv('marble',lerp((.90,.89,.875),(.42,.42,.44),np.clip(w*.75+noise(34)*.03,0,1)))
yy,xx=np.mgrid[0:N,0:N];wv=np.sin(xx/N*np.pi*2*96)*np.sign(np.sin(yy/N*np.pi*2*48))+np.sin(yy/N*np.pi*2*96);n1=noise(41,1,1,.6)
sv('fabric',np.repeat((np.clip(.80+wv*.045+n1*.05,0,1))[...,None],3,2));nrm('fabric_n',wv*.5+n1*.35,1.2)
sv('carpet',np.repeat((np.clip(.78+noise(51,1,1,.3)*.10+noise(52,1,1,2)*.04,0,1))[...,None],3,2));nrm('carpet_n',noise(51,1,1,.3),1.0)
# rak server
im=np.zeros((1024,512,3))+.018;r=np.random.default_rng(5);em=np.zeros((1024,512,3));y=20
while y<990:
    h=int(r.choice([24,24,48,72]));im[y:y+h-3,16:496]=.05+.03*r.random()
    for x in range(30,480,9): im[y+5:y+h-8,x:x+5]*=.45
    for q in range(int(r.integers(2,9))):
        x=40+q*14;c=[(.1,1,.55),(.1,1,.55),(.2,.6,1),(1,.62,.12)][int(r.integers(4))];em[y+4:y+9,x:x+6]=c
    if h>=48: em[y+h-14:y+h-11,300:300+int(r.integers(40,170))]=(.15,.65,1)
    y+=h
sv('rack',im);sv('rack_e',em)
