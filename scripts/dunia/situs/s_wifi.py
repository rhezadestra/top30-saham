# WIFI (Surge): Internet Rakyat. Menara 5G di tengah kampung, menara kecil jaringan FWA, serat optik di tiang dan sepanjang rel, pusat data tepi.
from situs import *
s=Situs('WIFI',16,173,N=1536,K=2);p=s.p;m=s.m;X,Z=p.X,p.Z;rg=np.random.default_rng(21)
p.dasar(p.tex('leafy_grass',2.4,srgb(110,118,62),kon=.9)*(.74+.5*p.n1)[...,None]);p.lap(p.tex('dirt_aerial_03',4.,srgb(168,146,114),kon=.8)*(.82+.36*p.n1)[...,None],ss(.40,.56,p.n1*.5+p.n2*.5)*.8)
JL=[[(-15.8,6.2),(-6,5.4),(0,5.2),(7,5.8),(15.8,4.6)],[(-1.0,5.2),(-1.4,0),(-.6,-5),(-1.6,-10),(-.6,-15.6)],[(-14.8,-1.8),(-8,-1.0),(-1.3,-.4),(6,-1.4),(14.8,-.4)],[(-13.6,-7.2),(-7,-6.6),(-.9,-6.8),(6,-7.4),(13.2,-6.6)],[(-7.6,5.6),(-7.4,-1),(-8.4,-7),(-7.4,-12.6)],[(6.8,5.8),(6.6,-1.4),(7.6,-7.2),(6.4,-13.2)],[(-11,-11.2),(-1.6,-11.0),(10,-11.4)],[(6.8,5.8),(7.4,10.2),(6.4,14)]]
for i,P in enumerate(JL):p.aspal(P,.34 if i<2 else .22,i<2,True,3)
L=rel(s,[(-16.6,9.4),(-8,8.9),(0,8.8),(8,9.2),(16.6,10.0)]);rel(s,[(-16.6,10.0),(-8,9.5),(0,9.4),(8,9.8),(16.6,10.6)]);p.beton(.2,1.9,3.7,3.4,0,(172,168,160),.9,.95);p.tepi()
jd=[seg(X[::8,::8],Z[::8,::8],halus(P))[0] for P in JL];JD=np.min(jd,0);gx=X[0,::8]
def dj(x,z):return JD[int(np.clip(np.searchsorted(gx,z),0,len(gx)-1)),int(np.clip(np.searchsorted(gx,x),0,len(gx)-1))]
dr=lambda x,z:abs(z-(9.2+.0023*x*x*.3+.02*x))
# rumah kampung di sepanjang gang
RM=[]
for P in JL[:7]:
    Q=halus(P);acc=0
    for a,b in zip(Q[:-1],Q[1:]):
        L_=np.hypot(*(b-a));t=(b-a)/max(L_,1e-6);n_=np.array([-t[1],t[0]]);u=0
        while u<L_:
            if acc<=0:
                for sd in(-1,1):
                    k=rg.uniform(.66,.84);o=rg.uniform(.86,1.02);c=a+t*u+n_*sd*o
                    if np.hypot(*c)<14.9 and dj(*c)>.62 and dr(*c)>1.2 and not(abs(c[0]-.2)<2.5 and abs(c[1]-1.9)<2.4) and all(np.hypot(c[0]-r[0],c[1]-r[1])>1.02 for r in RM):RM.append((c[0],c[1],np.arctan2(-(-n_*sd)[1],(-n_*sd)[0])+pi/2,k))
                acc=rg.uniform(.92,1.12)
            u+=.1;acc-=.1
for t in range(5000):  # baris belakang
    if len(RM)>250:break
    c=np.array([rg.uniform(-14.6,14.6),rg.uniform(-14.4,7.4)])
    if np.hypot(*c)<14.6 and .62<dj(*c)<3.0 and dr(*c)>1.3 and not(abs(c[0]-.2)<2.6 and abs(c[1]-1.9)<2.6) and all(np.hypot(c[0]-r[0],c[1]-r[1])>1.12 for r in RM):RM.append((c[0],c[1],rg.integers(0,4)*pi/2+rg.normal(0,.12),rg.uniform(.62,.80)))
WR=[0xf6f1e4,0xeadfc6,0xe6ebe8,0xf4e2c8,0xdfe8ea,0xf0d9c4,0xd9e6d6,0xf6f1e4]
for i,(x,z,r,k) in enumerate(RM):s.pasang(['rumah1','rumah2','rumah3','rumah2','rumah1'][int(rg.integers(0,5))],x,z,r,k,WR[int(rg.integers(0,8))])
for x,z,r in((2.9,6.7,pi),(5.0,6.95,pi),(-3.4,6.55,pi)):s.pasang('ruko',x,z,r,.72,0xf4efe2)
s.pasang('musala',-4.1,-3.6,.1,1.05)
# menara utama 5G
H=9.6;cols=(0xc8412f,0xf2f1ec)*4+(0xc8412f,);m.lattice(.2,.25,1.6,.86,.17,H,17,.020,CAT,None,cols);m.box(.2,.0,1.6,2.1,.25,2.1,BTN,0xb9b5ab)
for y,r in((H*.62,.46),(H*.80,.36),(H*.93,.30)):
    m.cyl(.2,y,1.6,r,r,.03,16,GRT,0x9aa1a5,nv=1);m.cyl(.2,y+.03,1.6,r,r,.14,16,CAT,0xd9dcdd,False,nv=1) if False else None
    for i in range(12):a=i/12*2*pi;m.rod((.2+cos(a)*r,y,1.6+sin(a)*r),(.2+cos(a)*r,y+.17,1.6+sin(a)*r),.006,CAT,0xd9dcdd,3)
def panel(x,y,z,R,n,h,a0=0.):  # antena sektor
    for i in range(n):
        a=a0+i/n*2*pi
        for d in(-.13,.0,.13):q=a+d/R*.9;m.box(x+cos(q)*R,y,z+sin(q)*R,.05,h,.085,CAT,0xf4f4f0,ry=-q,sub=0);m.box(x+cos(q)*(R-.07),y+.05,z+sin(q)*(R-.07),.05,h*.35,.07,CAT,0xb9bdbf,ry=-q,sub=0)
        m.beam((x,y+h*.5,z),(x+cos(a)*R,y+h*.5,z+sin(a)*R),.025,.025,GAL,0x9aa1a5)
panel(.2,H*.90,1.6,.44,3,.62,.5);panel(.2,H*.76,1.6,.50,3,.56,1.5);panel(.2,H*.985,1.6,.36,3,.40,.0)
for y,a in((H*.58,.4),(H*.60,2.6),(H*.69,4.4),(H*.70,1.2)):
    c=np.array([.2+cos(a)*.52,y,1.6+sin(a)*.52]);m.pipe([c,c+np.array([cos(a),0,sin(a)])*.10],.17,16,CAT,0xf2f2ec)
m.cyl(.2,H+.25,1.6,.012,.006,.9,5,GAL,0xb9bdbf,nv=1);m.dome(.2,H+.22,1.6,.05,.07,8,3,CAT,0xff3a24,True);s.lampu.append([.2,H+.4,1.6,.5,2]);m.tangga((1.0,.25,1.1),(.42,H*.62,1.42),.10,0xb9bdbf)
# rumah alat, genset, lemari serat optik, pusat data tepi
m.box(1.45,0,2.9,.62,.46,.46,DIN,0xeef0ef,top=ATP,tcol=0xc9ced1);m.box(-.95,0,2.9,.62,.46,.46,DIN,0xeef0ef,top=ATP,tcol=0xc9ced1);[m.box(-.5+i*.34,0,3.25,.22,.40,.16,CAT,0xd9dedf,sub=0) for i in range(3)];pagar(m,[(-1.5,.3),(-1.5,3.5),(1.9,3.5),(1.9,.3),(-1.5,.3)],.26)
m.box(3.6,0,2.4,1.8,.95,1.5,PNL,0xeceff0,top=BTN,tcol=0xb9bcbd);m.box(3.6,.70,3.16,1.0,.10,.02,CAT,0xc8412f,sub=0,g=.3);[m.box(3.1+i*.5,.95,2.3,.36,.16,.8,LVR,0xd4d8da,top=GRT,tcol=0x33383b,sub=0) for i in range(3)];m.box(3.0,0,3.17,.4,.6,.03,GLS,sub=0)
# menara kecil jaringan dan tiang serat optik di sepanjang jalan
for x,z,h in((-10.6,-3.6,4.4),(10.4,-3.9,4.4),(-4.6,-12.9,4.0),(9.6,8.0,3.8),(-12.0,4.0,3.8)):m.cyl(x,0,z,.085,.045,h,10,GAL,0xd9dcdd,nv=3);panel(x,h*.90,z,.20,3,.40,.3);m.cyl(x,h*.98,z,.012,.006,.4,5,GAL,0xb9bdbf,nv=1);m.box(x+.35,0,z,.26,.34,.20,CAT,0xe4e6e5,sub=0)
for P in JL[:4]:
    Q=halus(P);tk=[];acc=0
    for a,b in zip(Q[:-1],Q[1:]):
        L_=np.hypot(*(b-a));t=(b-a)/max(L_,1e-6);u=0
        while u<L_:
            if acc<=0:tk.append(a+t*u+np.array([-t[1],t[0]])*.46);acc=1.7
            u+=.1;acc-=.1
    for i,q in enumerate(tk):
        m.cyl(q[0],0,q[1],.020,.014,.92,5,BTN,0xb3b0a8,nv=1)
        if i:kabel(m,(tk[i-1][0],.88,tk[i-1][1]),(q[0],.88,q[1]),.07,4,.005);kabel(m,(tk[i-1][0],.80,tk[i-1][1]),(q[0],.80,q[1]),.07,4,.004)
        if i%2:s.lampu.append([q[0],.86,q[1],.45,3.0])
L2=[[a[0],a[1],a[2]] for a in L];s.gerak.append(dict(o='bis',p=L2,n=6,v=1.5,r=1,j=1.02,k=1.04,c=[0xf0f0ea]))
s.gerak+=[dict(o='mobil',p=[[float(a[0]),.05,float(a[1])] for a in halus(JL[0])],n=7,v=.9,k=.86,c=[0xf4f2ec,0x9aa1a7,0x24282d,0xb23327,0x2c5f96,0xe0a322],w=.16),dict(o='mobil',p=[[float(a[0]),.05,float(a[1])] for a in halus(JL[1])],n=5,v=.8,k=.86,c=[0xf4f2ec,0xc8412f,0x24282d],w=.16)]
papan_nama(s,-.6,7.2,0,2.6);s.lampu+=[[.2,2.2,2.6,1.2,5],[3.6,1.4,3.6,.7,3]]
t=0;k=0
while k<190 and t<9000:
    t+=1;a=rg.uniform(0,2*pi);r=15.8*np.sqrt(rg.uniform(.0,1.));x,z=r*cos(a),r*sin(a)
    if dj(x,z)<.42 or dr(x,z)<.95 or (abs(x-1)<3.2 and abs(z-2)<2.6) or any(np.hypot(q[0]-x,q[1]-z)<.72 for q in RM) or any(np.hypot(q[0]-x,q[2]-z)<.62 for q in s.pohon):continue
    s.pohon.append([x,-.05,z,rg.uniform(.75,1.35),int(rg.choice([0,1,2,3,6,7])),rg.uniform(-1,1)]);k+=1
print('rumah',len(RM));s.ekspor(10.4)
