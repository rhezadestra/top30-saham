# Queen, bayi 1 tahun. Bentuk dasar: MakeHuman (CC0). Baju, rambut, pita, kulit, dan gerak dibuat di sini.
import numpy as np,json,math,sys
from mh import *
from PIL import Image,ImageFilter
S=.1; PI=math.pi
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
g3=lambda P,c,s:np.exp(-((P-np.array(c))**2/np.array(s)**2).sum(-1))
V,VT,F,G=baby();V=V*S
j=json.load(open(M+'rigs/default.mhskel'));W0=json.load(open(M+'rigs/default_weights.mhw'))['weights'];JI=j['joints'];RB=j['bones']
def rig(b): # tulang ringkas
    s='L' if b.endswith('.L') else 'R' if b.endswith('.R') else '';n=b.split('.')[0]
    if n in('root','pelvis','spine05'): return 'pel'
    if n in('spine04','spine03'): return 'sp1'
    if n in('spine02','spine01','breast'): return 'sp2'
    if n.startswith('neck'): return 'neck'
    if n in('clavicle','shoulder01'): return 'cl'+s
    if n.startswith('upperarm'): return 'ua'+s
    if n.startswith('lowerarm'): return 'la'+s
    if n=='wrist' or n.startswith('metacarpal'): return 'ha'+s
    if n.startswith('finger1'): return 'th'+s
    if n.startswith('finger'): return ('fa' if n.endswith('-1') else 'fb')+s
    if n.startswith('upperleg'): return 'ul'+s
    if n.startswith('lowerleg'): return 'll'+s
    if n.startswith('foot') or n.startswith('toe'): return 'fo'+s
    if n=='orbicularis03': return 'li'+s
    return 'head'
BN=['pel','sp1','sp2','neck','head','clL','uaL','laL','haL','faL','fbL','thL','clR','uaR','laR','haR','faR','fbR','thR','ulL','llL','foL','ulR','llR','foR','liL','liR','blk']
PA={'pel':None,'sp1':'pel','sp2':'sp1','neck':'sp2','head':'neck','liL':'head','liR':'head','blk':'haR'}
for s in 'LR': PA.update({'cl'+s:'sp2','ua'+s:'cl'+s,'la'+s:'ua'+s,'ha'+s:'la'+s,'fa'+s:'ha'+s,'fb'+s:'fa'+s,'th'+s:'ha'+s,'ul'+s:'pel','ll'+s:'ul'+s,'fo'+s:'ll'+s})
HB={'pel':'root','sp1':'spine04','sp2':'spine02','neck':'neck01','head':'head'}
for s in 'LR': HB.update({'cl'+s:'clavicle.'+s,'ua'+s:'upperarm01.'+s,'la'+s:'lowerarm01.'+s,'ha'+s:'wrist.'+s,'fa'+s:'finger3-1.'+s,'fb'+s:'finger3-2.'+s,'th'+s:'finger1-1.'+s,'ul'+s:'upperleg01.'+s,'ll'+s:'lowerleg01.'+s,'fo'+s:'foot.'+s,'li'+s:'orbicularis03.'+s})
bi={b:i for i,b in enumerate(BN)};WG=np.zeros((len(V),len(BN)))
for b,L in W0.items():
    for i,w in L: WG[i,bi[rig(b)]]+=w
WG/=np.maximum(WG.sum(1,keepdims=True),1e-9)
J=lambda k:V[JI[k]].mean(0)
# proporsi 1 tahun: kepala lebih besar, kaki lebih pendek
hip=(J(RB['upperleg01.L']['head'])+J(RB['upperleg01.R']['head']))/2;nk=J(RB['head']['head']);wh=WG[:,bi['head']]+WG[:,bi['liL']]+WG[:,bi['liR']]
grp=np.array(['' for _ in V],dtype=object)
for f,g in zip(F,G):
    for i,_ in f: grp[i]=g
hd=np.array([('eye' in g or 'teeth' in g or 'tongue' in g or 'hair' in g) for g in grp]);jv=set(i for k,v in JI.items() for i in v)
for k,v in JI.items():
    if any(x in k for x in('eye','lid','oris','jaw','mouth','head','levator','oculi','orbic','risor','tempo','special','tongue')): wh[v]=1
wh=np.where(hd,1,wh)
hs=np.clip((V[:,1]-(nk[1]-.03))/.03,0,1);k=wh*1.0;k=np.maximum(k,0);V=nk+(V-nk)*(1+.155*(k*hs)[:,None])
low=np.clip((hip[1]-V[:,1])/.02,0,1);low=np.where(np.abs(V[:,0])>.135,0,low) # jangan sentuh tangan
arm=WG[:,[bi[b+s] for b in('cl','ua','la','ha','fa','fb','th') for s in 'LR']].sum(1);V[:,1]=np.where((arm<.2)&(V[:,1]<hip[1]),hip[1]+(V[:,1]-hip[1])*.86,V[:,1])
fl=V[[i for f,g in zip(F,G) if g=='helper-tights' for i,_ in f],1].min();V[:,1]-=fl;SC=.755/V[[i for f,g in zip(F,G) if g=='body' for i,_ in f],1].max();V*=SC
R0={b:J(RB[HB[b]]['head']) for b in HB};TL={b:J(RB[HB[b]]['tail']) for b in HB};print('tinggi',.755,'hip',R0['ulL'],'kepala',R0['head'])
# ---------- wajah tersenyum ----------
ey={s:V[[i for f,g in zip(F,G) if g=='helper-%s-eye'%s.lower() for i,_ in f]] for s in 'LR'};EC={s:(e.max(0)+e.min(0))/2 for s,e in ey.items()};ER=(ey['L'].max(0)-ey['L'].min(0)).max()/2
mo=(J(RB['oris05']['tail'])+J(RB['oris01']['tail']))/2;print('mata',EC['L'],ER,'mulut',mo)
for s,x in(('L',1),('R',-1)):
    c=mo+np.array([x*.0165,.001,-.008]);w=g3(V,c,(.008,.007,.012))*wh;V+=w[:,None]*np.array([x*.0030,.0058,-.0020]);c=mo+np.array([x*.029,.013,-.010]);w=g3(V,c,(.014,.012,.016))*wh;V+=w[:,None]*np.array([x*.0026,.0028,.0030])
# ---------- jala ----------
OUT=[] # (nama bahan, P, N, UV, W, F)
def vnorm(P,T):
    n=np.zeros_like(P);a=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);[np.add.at(n,T[:,i],a) for i in range(3)];return nz(n)
def tri(f): return [(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]
def sub(pred,uv=True):
    key={};P=[];T=[];src=[]
    for f,g in zip(F,G):
        if not pred(f,g): continue
        q=[]
        for a,b in f:
            k=(a,b) if uv else (a,0)
            if k not in key: key[k]=len(src);src.append(k)
            q.append(key[k])
        T+=tri(q)
    s=np.array(src);return s[:,0],(VT[s[:,1]] if uv else None),np.array(T)
bodyT=np.array([t for f,g in zip(F,G) if g=='body' for t in tri([i for i,_ in f])]);NB=vnorm(V,bodyT)
hand=WG[:,[bi[b+s] for b in('ha','fa','fb','th') for s in 'LR']].sum(1);wd_=np.minimum(np.linalg.norm(V-R0['haL'],axis=1),np.linalg.norm(V-R0['haR'],axis=1));skinv=(WG[:,bi['head']]+WG[:,bi['liL']]+WG[:,bi['liR']]+WG[:,bi['neck']]*.9)>.30
ix,uv,T=sub(lambda f,g:g=='body' and (all(skinv[i] for i,_ in f) or all(hand[i]>.12 or wd_[i]<.036 for i,_ in f)))
# seluruh UV tubuh dirapatkan: kepala dan tangan disusun ulang dalam atlas
uv=uv.copy();isH=skinv[ix]
def fit(m,x0,y0,w,h):
    a=uv[m];lo,hi=a.min(0),a.max(0);k=min(w/(hi[0]-lo[0]),h/(hi[1]-lo[1]));uv[m]=(a-lo)*k+np.array([x0,y0])
fit(isH,.004,.004,.70,.992);fit(~isH,.72,.45,.275,.54)
SK=dict(P=V[ix],N=NB[ix],UV=uv,W=WG[ix],T=T)
# bola mata
def eye(s):
    n,m=20,14;P=[];U=[];T=[];c=EC[s];ax=nz(np.array([(.10 if s=='L' else -.10),-.05,1.]));rt=nz(np.cross([0,1,0],ax));up=np.cross(ax,rt)
    for i in range(m+1):
        a=i/m*PI*.62
        for k in range(n+1): b=k/n*2*PI;P.append(c+ER*.985*(math.cos(a)*ax+math.sin(a)*(math.cos(b)*rt+math.sin(b)*up)));r=a/(PI*.62)*.49;U.append([.86+.07*2*r*math.cos(b)*.98,.30+.07*4*r*math.sin(b)*.98])
    for i in range(m):
        for k in range(n): a=i*(n+1)+k;T+=[(a,a+n+1,a+1),(a+1,a+n+1,a+n+2)]
    P=np.array(P);w=np.zeros((len(P),len(BN)));w[:,bi['head']]=1;return dict(P=P,N=nz(P-c),UV=np.array(U),W=w,T=np.array(T))
def cat(L):
    o={k:[] for k in 'P N UV W T'.split()};n=0
    for q in L:
        for k in('P','N','UV','W'): o[k].append(q[k])
        o['T'].append(q['T']+n);n+=len(q['P'])
    return {k:np.concatenate(v) for k,v in o.items()}
# rambut: selubung tipis di kulit kepala + helai
top=R0['head']+np.array([0,.0,0]);HT=V[isinstance and [i for f,g in zip(F,G) if g=='body' for i,_ in f]][:,1].max();crown=np.array([0,HT-.012,-.022])
def hmask(P):
    e=EC['L'];x=P[:,0]/.062;line=e[1]+.040-.012*np.abs(x)**2 # garis rambut depan
    z=P[:,2]-e[2];back=np.clip((-.030-z)/.022,0,1);front=np.clip((P[:,1]-line)/.010,0,1);side=np.clip((P[:,1]-(e[1]-.004))/.014,0,1)*np.clip((-.048-z)/.012,0,1);nape=np.clip((P[:,1]-(e[1]-.050))/.016,0,1)*np.clip((-.075-z)/.014,0,1);return np.maximum(front,np.maximum(side,nape))
hv=hmask(V)*wh;hx,_,ht=sub(lambda f,g:g=='body' and max(hv[i] for i,_ in f)>.02,False);HP=V[hx]+NB[hx]*(.0048*np.sqrt(hv[hx]))[:,None]-NB[hx]*(.0012*(hv[hx]<.03))[:,None]
def huv(P): a=np.arctan2(P[:,0]-crown[0],P[:,2]-crown[2]);r=np.linalg.norm(P-crown,axis=1);return np.stack([.745+.10*((a/PI*2.5)%1),.008+.13*np.clip(r/.16,0,1)],1)
w=np.zeros((len(HP),len(BN)));w[:,bi['head']]=1;HR=[dict(P=HP,N=vnorm(HP,ht),UV=huv(HP),W=w,T=ht)]
from scipy.spatial import cKDTree
ear=np.array([.070,EC['L'][1]-.002,EC['L'][2]-.084]);PE=V*np.array([1,1,1]);PE=np.stack([np.abs(V[:,0]),V[:,1],V[:,2]],1);nearear=(np.linalg.norm((PE-ear)/np.array([.032,.040,.036]),axis=1)<1);hv=np.where(nearear,0,hv);hb=np.where(hv>.6)[0];tr=cKDTree(V[hb]);rng=np.random.default_rng(4)
def snap(p,h): d,i=tr.query(p);q=V[hb[i]];n=NB[hb[i]];return p-n*np.dot(p-q,n)+n*h,n
for t in range(420):
    i=hb[rng.integers(len(hb))];p=V[i];d=p-crown;d=d-NB[i]*np.dot(d,NB[i]);d=nz(d+rng.normal(0,.008,3)+np.array([.0,-.004,.004]));L=rng.uniform(.018,.034);wd=rng.uniform(.0022,.0042);pts=[];q=p.copy();h=.0045
    for k in range(5):
        q2,n=snap(q,h+.0035*math.sin(k/4*PI)+(.0025 if k==4 else 0));s=np.cross(n,d);s=nz(s);ww=wd*(1-(k/4)**2*.9);pts.append((q2-s*ww,q2+s*ww,nz(n+.15*s)));q=q+d*L/4;d=nz(d+rng.normal(0,.12,3)*.5);d=d-n*np.dot(d,n)
    P=[];N=[];U=[];u0=.75+.09*rng.random()
    for k,(a,b,n) in enumerate(pts): P+=[a,b];N+=[n,n];U+=[[u0,.008+.032*k],[u0+.012,.008+.032*k]]
    T=[];[T.extend([(2*k,2*k+1,2*k+2),(2*k+1,2*k+3,2*k+2)]) for k in range(4)];w=np.zeros((10,len(BN)));w[:,bi['head']]=1;HR.append(dict(P=np.array(P),N=np.array(N),UV=np.array(U),W=w,T=np.array(T)))
# bando dan pita
bc=np.array([0,EC['L'][1]+.052,EC['L'][2]-.052]);BD=[];n=56;tl=.42;rx=[];hp=V[hb]
allh=np.where(wh>.9)[0];HV=V[allh]
def ringp(a):
    u=np.array([math.sin(a),0,math.cos(a)]);dr=nz(np.array([u[0],-tl*u[2]*0+ .0,u[2]]));o=bc+np.array([0,.018*u[2],0]);q=HV-o;t=q@dr;perp=np.linalg.norm(q-t[:,None]*dr,axis=1);m=(perp<.009)&(t>0);return o+dr*((t[m].max() if m.any() else .07)+.0058),dr
P=[];N=[];T=[];rr=[ringp(i/n*2*PI) for i in range(n)];rad=np.array([np.linalg.norm(p-bc-np.array([0,.018*d[2],0])) for p,d in rr]);rad=np.convolve(np.concatenate([rad[-3:],rad,rad[:3]]),np.ones(7)/7,'valid')
for i in range(n+1):
    p,d=rr[i%n];o=bc+np.array([0,.018*d[2],0]);c=o+d*rad[i%n]
    for (h,e) in((-.0075,-.0012),(-.005,.0012),(.005,.0012),(.0075,-.0012)): P.append(c+np.array([0,h,0])+d*e);N.append(nz(d+np.array([0,h*60,0])))
for i in range(n):
    for k in range(3): a=i*4+k;T+=[(a,a+4,a+1),(a+1,a+4,a+5)]
def flat(P,N,T,u): P=np.array(P);w=np.zeros((len(P),len(BN)));w[:,bi['head']]=1;return dict(P=P,N=np.array(N),UV=np.tile(np.array([u]),(len(P),1)),W=w,T=np.array(T))
UPK=[.90,.05]
BD.append(flat(P,N,T,UPK));bp=rr[3][0]+np.array([.0,.004,.004]);bd=rr[3][1];rt=nz(np.cross([0,1,0],bd));up=np.cross(bd,rt)
for sx in(-1,1):
    P=[];T=[];A,Bn=14,10
    for i in range(A+1):
        t=i/A;w1=.0035+.0155*math.sin(min(1,t*1.15)*PI*.62)**1.2;dep=.0025+.0085*math.sin(t*PI)
        for k in range(Bn+1): b=k/Bn*2*PI;P.append(bp+rt*sx*(.002+.031*t)+up*(math.cos(b)*w1+.004*t)+bd*(math.sin(b)*dep+.002-.006*t*t))
    for i in range(A):
        for k in range(Bn): a=i*(Bn+1)+k;T+=[(a,a+Bn+1,a+1),(a+1,a+Bn+1,a+Bn+2)] if sx<0 else [(a,a+1,a+Bn+1),(a+1,a+Bn+2,a+Bn+1)]
    P=np.array(P);T=np.array(T);BD.append(flat(P,vnorm(P,T),T,UPK))
P=[];T=[]
for i in range(9):
    for k in range(13): a=i/8*PI;b=k/12*2*PI;P.append(bp+bd*.004+.0068*(math.cos(a)*up*1.15+math.sin(a)*(math.cos(b)*rt+math.sin(b)*bd)))
for i in range(8):
    for k in range(12): a=i*13+k;T+=[(a,a+13,a+1),(a+1,a+13,a+14)]
P=np.array(P);BD.append(flat(P,nz(P-bp-bd*.004),T,UPK))
# balok mainan di tangan kanan
SKIN=cat([SK,eye('L'),eye('R')]+HR+BD)
# baju: helper-tights, popok, manset
tx,_,tt=sub(lambda f,g:g=='helper-tights',False);TP=V[tx];TN=vnorm(TP,tt);ph=R0['ulL'][1];bul=g3(TP,(0,ph-.005,-.030),(.085,.055,.075))*.010+g3(TP,(0,ph-.02,.02),(.05,.05,.06))*.007;TP=TP+TN*(.0022+bul)[:,None];TN=vnorm(TP,tt);TW=WG[tx]
for s in 'LR':
    w0=R0['ha'+s];ax=nz(R0['ha'+s]-R0['la'+s]);q=TP-w0;t=q@ax;rd=q-t[:,None]*ax;k=np.clip((t+.030)/.022,0,1)*(np.linalg.norm(rd,axis=1)<.06);TP=TP-rd*(k*.24)[:,None]
TN=vnorm(TP,tt)
fN=nz(np.cross(TP[tt[:,1]]-TP[tt[:,0]],TP[tt[:,2]]-TP[tt[:,0]]));key={};P=[];N=[];U=[];w=[];T=[]
for t,n in zip(tt,fN):
    a=2 if abs(n[2])>.55 else 0;q=[]
    for i in t:
        if (i,a) not in key:
            key[(i,a)]=len(P);p=TP[i];P.append(p);N.append(TN[i]);U.append([(p[0] if a==2 else p[2]+.013)/.115,p[1]/.115]);w.append(TW[i])
        q.append(key[(i,a)])
    T.append(q)
CLO=dict(P=np.array(P),N=np.array(N),UV=np.array(U),W=np.array(w),T=np.array(T))
def quat(m):
    t=np.trace(m)
    if t>0: s=math.sqrt(t+1)*2;q=[(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4]
    else:
        i=int(np.argmax(np.diag(m)));k=(i+1)%3;l=(i+2)%3;s=math.sqrt(max(1e-12,1+m[i,i]-m[k,k]-m[l,l]))*2;q=[0]*4;q[i]=s/4;q[k]=(m[k,i]+m[i,k])/s;q[l]=(m[l,i]+m[i,l])/s;q[3]=(m[l,k]-m[k,l])/s
    return np.array(q)
def fr(d,n): d=nz(np.array(d,float));n=np.array(n,float);n=nz(n-d*np.dot(d,n));return np.stack([d,n,np.cross(d,n)],1)
def al(d0,n0,d,n): return fr(d,n)@fr(d0,n0).T
rx=lambda a:np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);ry=lambda a:np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]);rz=lambda a:np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
D0={b:nz(TL[b]-R0[b]) for b in R0}
for s in 'LR': D0['ua'+s]=nz(R0['la'+s]-R0['ua'+s]);D0['la'+s]=nz(R0['ha'+s]-R0['la'+s]);D0['ha'+s]=nz(R0['fa'+s]-R0['ha'+s]);D0['ul'+s]=nz(R0['ll'+s]-R0['ul'+s]);D0['ll'+s]=nz(R0['fo'+s]-R0['ll'+s]);D0['fa'+s]=nz(R0['fb'+s]-R0['fa'+s])
PN={};
for s in 'LR':
    a=J(RB['finger2-1.'+s]['head']);b=J(RB['finger5-1.'+s]['head']);n=nz(np.cross(D0['ha'+s],b-a));PN[s]=n if s=='L' else -n  # arah telapak
    # telapak bayi MakeHuman menghadap badan/bawah
    if np.dot(PN[s],[-1 if s=='L' else 1,-.6,0])<0: PN[s]=-PN[s]
R0['blk']=R0['fa'+'R']+PN['R']*.020;WL={b:(np.linalg.norm(R0[b]-R0[PA[b]]) if PA[b] else 0) for b in BN}
print('tulang',{k:round(float(np.linalg.norm(R0[b]-R0[a])),3) for k,a,b in(('paha','ulL','llL'),('betis','llL','foL'),('lengan','uaL','laL'),('hasta','laL','haL'))})
c=R0['blk'];h=.021;P=[];N=[];T=[]
for a in range(3):
    for sg in(-1,1):
        n=np.zeros(3);n[a]=sg;u=np.roll(n,1)*1.0;v=np.cross(n,u);o=len(P)
        for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): P.append(c+h*(n+x*u+y*v));N.append(n)
        T+=[(o,o+1,o+2),(o,o+2,o+3)]
w=np.zeros((len(P),len(BN)));w[:,bi['blk']]=1;SKIN=cat([SKIN,dict(P=np.array(P),N=np.array(N),UV=np.tile([[.96,.05]],(len(P),1)),W=w,T=np.array(T))])
def fk(RW,root):
    X={}
    for b in BN: X[b]=np.array(root) if PA[b] is None else X[PA[b]]+RW[PA[b]]@(R0[b]-R0[PA[b]])
    return X
def pose(root,pel,chest,neck,head,arms,legs,lid=0,curl=(.35,.35),wr=None):
    RW={'pel':pel,'sp2':chest,'neck':neck,'head':head};q=nlerp(quat(pel),quat(chest),.5);RW['sp1']=mat3(q)
    for s in 'LR':
        ua,la,ha,pn=arms[s];RW['cl'+s]=chest;n0=np.cross(D0['ua'+s],D0['la'+s]);n=np.cross(nz(np.array(ua)),nz(np.array(la)));RW['ua'+s]=al(D0['ua'+s],n0,ua,n);RW['la'+s]=al(D0['la'+s],n0,la,n);RW['ha'+s]=al(D0['ha'+s],PN[s],ha,pn)
        c=curl[0 if s=='L' else 1];ax=nz(np.cross(D0['fa'+s],PN[s]));K=lambda a:rot(ax,a);RW['fa'+s]=RW['ha'+s]@K(c);RW['fb'+s]=RW['ha'+s]@K(c*2.1);RW['th'+s]=RW['ha'+s]@K(c*.5)
        ul,ll,fo,kn=legs[s];X_=np.array([1.,0,0]);RW['ul'+s]=al(D0['ul'+s],X_,ul,kn);RW['ll'+s]=al(D0['ll'+s],X_,ll,kn);RW['fo'+s]=al(D0['fo'+s],X_,fo,kn);RW['li'+s]=head@rx(lid*.62)
    RW['blk']=RW['faR'];loc={b:quat((RW[PA[b]].T if PA[b] else np.eye(3))@RW[b]) for b in BN};return dict(q=np.stack([loc[b] for b in BN]),root=np.array(root),RW=RW,X=fk(RW,root))
def rot(ax,a): x,y,z=nz(np.array(ax));c,s=math.cos(a),math.sin(a);C=1-c;return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def mat3(q): x,y,z,w=q/np.linalg.norm(q);return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def nlerp(a,b,t): b=b if np.dot(a,b)>=0 else -b;q=a*(1-t)+b*t;return q/np.linalg.norm(q)
ALL=[SKIN,CLO]
def skin(m,ps):
    M_=np.zeros((len(BN),3,4))
    for i,b in enumerate(BN): R=ps['RW'][b];M_[i,:,:3]=R;M_[i,:,3]=ps['X'][b]-R@R0[b]
    Z=np.einsum('vb,bij->vij',m['W'],M_);return np.einsum('vij,vj->vi',Z[:,:,:3],m['P'])+Z[:,:,3]
def ground(ps,pt=0.): # turunkan sampai menyentuh lantai
    y=min(skin(m,ps)[:,1].min() for m in ALL);d=np.array([0,pt-y,0]);ps['root']=ps['root']+d;ps['X']={k:v+d for k,v in ps['X'].items()};return ps
def kf(t,K): # keyframe halus (t dalam 0..1, melingkar)
    K=sorted(K);n=len(K)
    for i in range(n):
        a,b=K[i],K[(i+1)%n];t1=b[0]+(1 if i==n-1 else 0);tt=t if t>=a[0] else t+1
        if a[0]<=tt<=t1: u=(tt-a[0])/max(1e-6,t1-a[0]);u=u*u*(3-2*u);return a[1]*(1-u)+b[1]*u
    return K[0][1]
def sit(t): # duduk bermain balok, 10 detik
    s1=math.sin(2*PI*t*2);s2=math.sin(2*PI*t*3+1);bang=max(0,math.sin(2*PI*t*12.0))*float(kf(t,[(0,1),(.30,1),(.36,0),(.62,0),(.68,1),(.95,1)]));look=kf(t,[(0,0),(.30,0),(.38,.62),(.50,.55),(.58,-.35),(.64,-.1),(.70,0),(.97,0)]);dn=kf(t,[(0,.42),(.30,.45),(.38,-.12),(.50,-.16),(.58,.05),(.68,.42),(.97,.42)])
    pel=ry(.02*s1)@rx(-.10)@rz(.02*s1);ch=ry(.05*s1+.12*look)@rx(.16+.02*s2+.05*dn)@rz(.03*s1);hd=ry(look)@rx(dn)@rz(.05*s2);nk_=mat3(nlerp(quat(ch),quat(hd),.45))
    up=kf(t,[(0,0),(.36,0),(.44,1),(.54,1),(.62,0)])  # sesekali mengangkat tangan
    aR=nz(np.array([-.42,-.86+.30*bang+.62*up,.46+.25*bang+.1*up]));fR=nz(np.array([.18-.30*up,-.42+.62*bang+1.15*up,.86]));hR=nz(np.array([.10,-.30+.62*bang+1.0*up,.95]));aL=nz(np.array([.50,-.86+.42*up,.34+.04*s1]));fL=nz(np.array([-.12+.35*up,-.50+.04*s2+1.1*up,.80]));hL=nz(np.array([-.05,-.18+.9*up,1.]))
    L=(nz([.62,-.03+.02*s1,.80]),nz([-.36,-.22,.90]),nz([.30,.72+.10*s2,.55]),nz([.80,.30,-.55]));R=(nz([-.62,-.03-.02*s2,.80]),nz([.36,-.22,.90]),nz([-.30,.72-.12*s1,.55]),nz([.80,-.30,.55]))
    ps=pose([0,.1,0],pel,ch,nk_,hd,{'L':(aL,fL,hL,[-.25,-1,-.2]),'R':(aR,fR,hR,[.55,-.75,-.25])},{'L':L,'R':R},lid=blink(t,[.13,.41,.60,.83]),curl=(.45,.72));ps['root']=np.array([0,SITY,-.02]);ps['X']=fk(ps['RW'],ps['root']);return ps
def blink(t,L): return max([max(0,1-abs(t-b)/.012) for b in L]+[0])
def crawl(t):
    a=2*PI*t;s=math.sin(a);c=math.cos(a);pel=ry(.10*s)@rx(1.36)@ry(-.06*c);ch=ry(-.10*s)@rx(1.30)@ry(.06*c);hd=ry(.07*s)@rx(.10+.03*math.sin(2*a));nk_=mat3(nlerp(quat(ch),quat(hd),.55))
    def leg(sg,ph): q=math.sin(ph);lf=max(0,math.cos(ph));return (nz([sg*.20,-1,.42*q]),nz([sg*-.05,.06+.10*lf,-1]),nz([0,.02,-1]),nz([1,sg*.05,0]))
    def ar(sg,ph): q=math.sin(ph);lf=max(0,math.cos(ph));u=nz([sg*.16,-1,.10+.50*q+.10*lf]);f=nz([sg*-.02,-1+.25*lf,.16+.42*q+.35*lf]);return (u,f,nz([sg*-.10,-.10-.25*lf,1]),[0,-1,-.1-.2*lf])
    ps=pose([0,.2,0],pel,ch,nk_,hd,{'L':ar(1,a),'R':ar(-1,a+PI)},{'L':leg(1,a+PI),'R':leg(-1,a)},lid=blink(t,[.5]) if 0 else 0,curl=(.06,.06));return ps
SITY=.1;p0=ground(sit(.0));SITY=float(p0['root'][1]);NF=150;SIT=[sit(i/NF) for i in range(NF)];CR=[ground(crawl(i/20)) for i in range(20)]
y=np.array([p['root'][1] for p in CR]);yy=np.convolve(np.concatenate([y[-2:],y,y[:2]]),[.1,.2,.4,.2,.1],'valid')
for p,v in zip(CR,yy): p['root'][1]=v;p['X']=fk(p['RW'],p['root'])
# ---------- tekstur ----------
def ras(m,TW_,TH):
    pm=np.zeros((TH,TW_,3));ok=np.zeros((TH,TW_),bool);u=m['UV']*np.array([TW_,TH])
    for t in m['T']:
        a,b,c=u[t];x0,x1=int(max(0,min(a[0],b[0],c[0])-1)),int(min(TW_-1,max(a[0],b[0],c[0])+1));y0,y1=int(max(0,min(a[1],b[1],c[1])-1)),int(min(TH-1,max(a[1],b[1],c[1])+1));d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9 or x1<x0 or y1<y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);l0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d;l1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d;l2=1-l0-l1;q=(l0>-.12)&(l1>-.12)&(l2>-.12)
        if q.any(): P=m['P'][t];v=l0[...,None]*P[0]+l1[...,None]*P[1]+l2[...,None]*P[2];sl=(slice(y0,y1+1),slice(x0,x1+1));w=q&(~ok[sl]|((l0>=0)&(l1>=0)&(l2>=0)));pm[sl][w]=v[w];ok[sl][w]=True
    return pm,ok
TWx,THx=1024,512;pm,ok=ras(SK,TWx,THx);rn=np.random.default_rng(2)
def noise(P,f): return np.sin(P[...,0]*f+3*np.sin(P[...,1]*f*.7))*np.sin(P[...,1]*f*1.1+2*np.sin(P[...,2]*f*.8))*np.sin(P[...,2]*f*.9+1.3)
C=np.zeros((THx,TWx,3))+np.array([238,196,170]);mixc=lambda C,c,w:C*(1-w[...,None])+np.array(c)*w[...,None]
C=mixc(C,[226,170,146],np.clip(.35+.9*noise(pm,90)*.4+.25*noise(pm,260),0,1)*.35)
for x in(1,-1): C=mixc(C,[231,128,118],np.clip(g3(pm,mo+np.array([x*.031,.016,-.004]),(.0150,.0125,.03))*.62,0,1));C=mixc(C,[224,140,122],g3(pm,(x*.072*SC/1.24,EC['L'][1]-.006,EC['L'][2]-.062),(.014,.026,.03))*.45)
nt_=mo+np.array([0,.0185,.006]);C=mixc(C,[230,146,130],g3(pm,nt_,(.0085,.007,.02))*.42)
# bibir
lx=(pm[...,0]-mo[0])/.0150;ly=(pm[...,1]-(mo[1]+.0024*lx**2))/.0052;lip=np.exp(-((lx**2)**1.6+(ly**2)**1.5))*(pm[...,2]>mo[2]-.022);C=mixc(C,[203,96,98],np.clip(lip*1.15,0,1)*.80);C=mixc(C,[140,52,56],np.exp(-((lx/.95)**4+((ly+.02)/.20)**2))*(pm[...,2]>mo[2]-.022)*.55)
for s,x in(('L',1),('R',-1)): # alis halus, garis bulu mata
    e=EC[s];bx=(pm[...,0]-e[0])*x;by=pm[...,1]-e[1];arc=.0205-.55*(bx-.002)**2/.02;br=np.exp(-((by-arc)/.0021)**2)*np.clip(1-((bx-.001)/.0150)**4,0,1)*(pm[...,2]>e[2]-.03);C=mixc(C,[96,64,48],br*.42*(.7+.3*np.sin(bx*3500+by*1500)))
    rr_=np.sqrt((bx/1.16)**2+(by/.80)**2);C=mixc(C,[62,36,30],np.exp(-((rr_-ER*.80)/.0011)**2)*(by>-.0015)*(pm[...,2]>e[2])*.80);C=mixc(C,[206,120,104],np.exp(-((rr_-ER*1.05)/.003)**2)*.30*(pm[...,2]>e[2]-.004))
fing=np.zeros(ok.shape);C=mixc(C,[226,138,122],np.clip((pm[...,1]<R0['neck'][1]-.03)*.18+noise(pm,420)*.05,0,1))
C[~ok]=[232,184,158]
Y,X=np.mgrid[0:THx,0:TWx];U_=(X+.5)/TWx;V_=(Y+.5)/THx
# mata
dx=(U_-.86)/.07;dy=(V_-.30)/.14;r=np.sqrt(dx**2+dy**2)/.98*.62*180;an=np.arctan2(dy,dx);e=np.zeros_like(C)+np.array([246,243,240]);e=mixc(e,[222,170,160],np.clip((r-46)/50,0,1)*.6);ir=np.clip((35-r)/2.2,0,1);ic=np.array([72,42,26])*(1+.35*np.sin(an*23+3*np.sin(an*7)))[...,None]*(.55+.75*np.clip(r/33,0,1)**1.5)[...,None];ic=ic*(1-.75*np.clip((r-28)/7,0,1))[...,None];e=e*(1-ir[...,None])+ic*ir[...,None];pu=np.clip((15-r)/1.6,0,1);e=mixc(e,[10,8,8],pu);hl=np.exp(-(((dx+.09)/.055)**2+((dy-.10)/.055)**2));e=mixc(e,[255,255,255],np.clip(hl*1.3,0,1));q=(np.abs(dx)<1.05)&(np.abs(dy)<1.03);C[q]=e[q]
q=(U_>.735)&(U_<.862)&(V_<.215)&~((np.abs(dx)<.90)&(np.abs(dy)<.60)&False);st=np.sin(U_*TWx*1.9+4*np.sin(U_*TWx*.31))*.5+np.sin(U_*TWx*.83+2)*.5;hc=np.array([44,28,20])*(1+.45*st)[...,None]*(.85+.5*np.clip(V_/.2,0,1))[...,None];q=(U_>.735)&(U_<.852)&(V_<.15);C[q]=hc[q]
q=(U_>.865)&(U_<.93)&(V_<.10);C[q]=[246,170,188];q=(U_>.93)&(V_<.10);C[q]=[240,182,62]
Image.fromarray(np.clip(C,0,255).astype('uint8')[::-1]).filter(ImageFilter.GaussianBlur(.5)).save('baby_skin.png')
n=256;Y,X=np.mgrid[0:n,0:n]/n;c=np.zeros((n,n,3))+np.array([243,176,192]);kn=.5+.5*np.sin(X*2*PI*32)*np.sin(Y*2*PI*32);c*=(.93+.09*kn)[...,None]
for a,b in((.25,.25),(.75,.75)): d=np.hypot(X-a,Y-b);c=mixc(c,[255,250,248],np.clip((.052-d)/.008,0,1)*(.9+.1*kn))
for a,b in((.75,.25),(.25,.75)):
    x=(X-a)/.062;y=(b-Y)/.052;hh=(x**2+y**2-.55)**3-1.0*x**2*y**3;c=mixc(c,[214,92,124],np.clip(-hh*18,0,1))
Image.fromarray(np.clip(c,0,255).astype('uint8')[::-1]).save('baby_cloth.png')
if __name__=='__main__':
    import pickle;pickle.dump(dict(mesh=[('baby_skin',SKIN),('baby_cloth',CLO)],bones=BN,parent=[-1 if PA[b] is None else bi[PA[b]] for b in BN],rest=np.array([R0[b] for b in BN]),clips={'sit':(10.,np.array([p['q'] for p in SIT]),np.array([p['root'] for p in SIT])),'crawl':(1.25,np.array([p['q'] for p in CR]),np.array([p['root'] for p in CR]))}),open('baby.pkl','wb'))
    print('verts',len(SKIN['P']),len(CLO['P']),'tri',len(SKIN['T']),len(CLO['T']))
