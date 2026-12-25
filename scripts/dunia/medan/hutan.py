from tutupan import *
t0=time.time();sr=ss(.2,3,s0);rg=np.random.default_rng(12)
# tinggi dasar pohon dan kerapatan
hl=h;hut=fbm(X*.030+7,Z*.030+2,4);hut2=fbm(X*.11+3,Z*.11+8,3)
SW=[(62,30,24,16,.3),(64,8,18,20,-.1),(-4,-24,14,18,.2),(-60,-12,18,18,.35),(116,2,16,14,.1),(-112,4,22,14,-.2),(12,20,16,14,.2),(-58,8,12,18,.1),(70,-28,14,18,.25),(16,-44,16,14,-.3),(116,24,12,16,.5),(-58,-34,12,14,.1)]
sawah=np.zeros_like(h)
for (a,b,w,d,ry) in SW:
    c,q=np.cos(ry),np.sin(ry);u=(X-a)*c+(Z-b)*q;v=-(X-a)*q+(Z-b)*c;r=np.hypot(u/(w/2),v/(d/2))*(1+1.5*(fbm(X*.11+a,Z*.11+b,4)-.5))+.10*np.sin(np.arctan2(v,u)*3+a);sawah=np.maximum(sawah,ss(1.0,.95,r))
sawah*=(hl>1.15)*(sl<.42)*ss(3.4,4.6,dr)*ss(1.35,1.7,dj)*ss(.9,1.8,cd)
for q in SL:
    if q.get('sea') or q.get('city'):continue
    sawah*=ss(q['r']-.4,q['r']+1.2,np.hypot(X-q['x'],Z-q['z']))
DS=[(-60,-22,8),(64,24,9),(-110,6,7),(116,6,8),(-8,-14,7),(12,34,6),(-104,-4,6),(66,-14,6)]
desa=np.zeros_like(h)
for a,b,n in DS:desa=np.maximum(desa,ss(1.1,.75,np.hypot((X-a)/(n*.82),(Z-b)/(n*.62))))
np.save('sawah.npy',sawah.astype('f4'));np.save('desa.npy',desa.astype('f4'))
batas=29+7*(fbm(X*.08,Z*.08+3,3)-.5)*2;gunung=np.hypot(X-30,Z+142)
pantai=1.05+.9*fbm(X*.06+1,Z*.06,3)
hd=np.clip(ss(.40,.55,hut)*.95+ss(5.5,11,hl)*1.0+ss(30,60,np.abs(Z+40))*0,0,1)
hd=np.maximum(hd,.05+.10*ss(.5,.65,hut2))
hd*=ss(pantai-.15,pantai+.35,hl)*(1-ss(1.55,2.5,sl+(hut2-.5)*1.1))*np.where(gunung<48,ss(batas+3,batas-3,hl),1)*ss(3.0,4.2,dr)*ss(1.35,1.75,dj)*ss(1.1,2.0,cd)
hd*=(1-sawah)*(1-.88*desa);lepas=hd.copy()
for q in SL:
    if q.get('sea') or q.get('city'):continue
    hd*=ss(q['r']-1.0,q['r']-.2,np.hypot(X-q['x'],Z-q['z'])-1.6*(fbm(X*.16+q['x'],Z*.16,3)-.35).clip(0,1)*2)
tt=np.clip(1.30+.95*fbm(X*.05+20,Z*.05,3)*ss(3,10,hl)+.35*ss(.5,.7,hut),1.1,2.4)*ss(batas+7,batas-9,np.where(gunung<48,hl,0)).clip(.5,1)*(1-.50*ss(.45,1.2,sl))*(1-.34*ss(13,32,hl))
tt=np.maximum(tt,.62)
def sebar(d,t,M,T,sd,k,n='o.bin'):
    d.astype('f4').tofile('_d.f32');t.astype('f4').tofile('_t.f32');subprocess.run(['./sebar',str(nx),str(nz),'.25','_d.f32','_t.f32',str(M),str(T),str(sd),str(k),n],check=True,stdout=subprocess.DEVNULL);a=np.fromfile(n,'f4').reshape(-1,3);a[:,0]-=200;a[:,1]-=210;return a
def g(a,x,z):
    a=a.astype('f4');u=np.clip((x+200)/ST,0,a.shape[1]-1.001);v=np.clip((z+210)/ST,0,a.shape[0]-1.001);i=u.astype('i4');j=v.astype('i4');p=u-i;q=v-j;return ((a[j,i]*(1-p)+a[j,i+1]*p)*(1-q)+(a[j+1,i]*(1-p)+a[j+1,i+1]*p)*q).astype('f4')
pr0=np.hypot(X+30,Z-77.5)<9;hd=np.where(pr0,ss(1.0,1.25,hl)*.55,hd);tt=np.where(pr0,.85,tt)
A=sebar(hd,tt,60000,9000000,3,.66);print('hutan',len(A),round(time.time()-t0,1))
# jenis: kubah gelap, kubah rapat, lebar, terang, menjulang, payung
n=len(A);y=g(hl,A[:,0],A[:,1]);u=rg.random(n);kl=g(hut2,A[:,0],A[:,1]);V=np.select([u<.33,u<.60,u<.76,u<.86,u<.94],[0,1,2,3,4],5);V=np.where((V==4)&(y<5),2,V);A[:,2]*=np.where(V==4,1.22,np.where(V==5,1.05,1))
# kelapa di tepi pantai dan sekitar desa
pk=ss(.55,.95,hl)*ss(3.0,1.9,hl)*(s0<17)*(Z>-46)*ss(2.6,4,dr)*ss(1.3,1.7,dj)*ss(.6,1.3,cd)*(sl<.6)*(.12+.88*ss(.42,.58,fbm(X*.07+4,Z*.07+9,3)))*(1-sawah);pk=np.maximum(pk,.22*desa*(1-ss(.5,1,sl))*ss(1.3,1.7,dj)*ss(.6,1.3,cd))
for q in SL:
    if q.get('sea') or q.get('city'):continue
    pk*=ss(q['r']-1.0,q['r']-.2,np.hypot(X-q['x'],Z-q['z']))
# PULAU kecil: kelapa dan semak
pr=np.hypot(X+30,Z-77.5)<9;pk=np.where(pr,ss(.62,.95,hl)*.85,pk)
B=sebar(pk*.9,np.full_like(h,1.75),2600,1500000,5,.40);VB=6+(rg.random(len(B))<.45)
# kebun sawit berbaris segitiga
KS=[(-128,-44,13,10,.4),(112,-22,9,8,-.2)];K=[]
for a,b,w,d,ry in KS:
    for i in range(-20,21):
        for j in range(-20,21):
            u=(i+.5*(j%2))*1.12;v=j*.97
            if abs(u)>w or abs(v)>d or i%11==0 or j%13==0:continue
            x=a+u*np.cos(ry)-v*np.sin(ry);z=b+u*np.sin(ry)+v*np.cos(ry);K.append((x,z))
K=np.array(K,'f4');y=g(hl,K[:,0],K[:,1]);ok=(y>1.4)&(g(sl,K[:,0],K[:,1])<.6)&(g(dj,K[:,0],K[:,1])>1.6)&(g(pad,K[:,0],K[:,1])<.02)&(g(dr,K[:,0],K[:,1])>4);K=K[ok];kb=np.zeros(n,bool)
for a,b,w,d,ry in KS:
    u=(A[:,0]-a)*np.cos(ry)+(A[:,1]-b)*np.sin(ry);v=-(A[:,0]-a)*np.sin(ry)+(A[:,1]-b)*np.cos(ry);kb|=(np.abs(u)<w+.4)&(np.abs(v)<d+.4)
A=A[~kb];V=V[~kb];K=np.concatenate([K,np.full((len(K),1),1.0,'f4')*rg.uniform(.9,1.1,(len(K),1))],1).astype('f4');VK=np.where(rg.random(len(K))<.5,6,7)
P=np.concatenate([A,B,K]);J=np.concatenate([V,VB,VK]).astype('u1');jenis=np.concatenate([np.zeros(len(A)),np.ones(len(B)),np.full(len(K),2)]).astype('u1')
# buang yang bertumpuk dengan kelapa
from scipy.spatial import cKDTree
t=cKDTree(P[jenis>0][:,:2]);d,_=t.query(A[:,:2]);keep=np.concatenate([d>.55,np.ones(len(B)+len(K),bool)]);P=P[keep];J=J[keep];jenis=jenis[keep]
o=rg.permutation(len(P));P=P[o];J=J[o];jenis=jenis[o];T=np.clip(rg.normal(0,1,len(P))*.5+(g(fbm(X*.045+60,Z*.045,3),P[:,0],P[:,1])-.5)*5,-1.6,1.6)
# pohon pada lahan yang sedang kosong, dipisah per lahan
L={}
for i,q in enumerate(SL):
    if q.get('sea') or q.get('city'):continue
    d=np.hypot(X-q['x'],Z-q['z']);m=np.clip(.25+.9*ss(.42,.56,fbm(X*.06+i,Z*.06,3)),0,1)*(d<q['r']-.4)*ss(1.35,1.75,dj);a=sebar(m,np.full_like(h,1.55),1500,400000,20+i,.68);L[i]=np.concatenate([a,rg.integers(0,4,(len(a),1)),np.clip(rg.normal(0,.7,(len(a),1)),-1.6,1.6)],1)
np.savez('pohon.npz',P=P,J=J,T=T.astype('f4'),jenis=jenis,**{'L%d'%k:v for k,v in L.items()});print('jumlah',len(P),np.bincount(J),{k:len(v) for k,v in L.items()},round(time.time()-t0,1))
