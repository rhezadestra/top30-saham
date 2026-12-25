import numpy as np,json,zlib,base64
h=np.load('tinggi.npy');D=np.load('pohon.npz');I=json.load(open('info.json'));OUT='/home/claude/top30-saham/data/dunia/'
def df(b):c=zlib.compressobj(9,zlib.DEFLATED,-15);r=c.compress(bytes(b))+c.flush();return base64.b64encode(r).decode()
def bid(a):  # int -> zigzag -> bidang byte rendah lalu tinggi
    z=((a<<1)^(a>>31)).astype('u4').ravel();return np.concatenate([(z&255).astype('u1'),(z>>8&255).astype('u1')]).tobytes()
Q=250
def kisi(st):
    k=int(round(st/.25));a=h[(-180+210)*4:(90+210)*4+1:k,(-170+200)*4:(170+200)*4+1:k];q=np.round(a*Q).astype('i4');p=np.zeros_like(q);p[0,0]=0;p[0,1:]=q[0,:-1];p[1:,0]=q[:-1,0];p[1:,1:]=q[1:,:-1]+q[:-1,1:]-q[:-1,:-1];return q.shape,df(bid(q-p))
P,J,T,JN=D['P'],D['J'],D['T'],D['jenis']
def pak(P,J,T):
    x=np.round((P[:,0]+170)/340*65535).astype('u2');z=np.round((P[:,1]+180)/270*65535).astype('u2');t=np.clip(np.round(P[:,2]*64),0,255).astype('u1');c=(J.astype('u1')|(np.clip(np.round((T+1.6)/3.2*31),0,31).astype('u1')<<3)).astype('u1');return np.concatenate([(x&255).astype('u1'),(x>>8).astype('u1'),(z&255).astype('u1'),(z>>8).astype('u1'),t,c]).tobytes()
m=(P[:,0]>-169)&(P[:,0]<169)&(P[:,1]>-179)&(P[:,1]<89);P,J,T,JN=P[m],J[m],T[m],JN[m]
def urut(P,J,T,n):
    i=np.arange(len(P))[:n];o=np.lexsort((P[i,0],np.floor((P[i,1]+180)/4)));return P[i][o],J[i][o],T[i][o]
for nm,st,n in(('medan',.5,len(P)),('medan_k',1.0,13000)):
    (nz,nx),b=kisi(st);p,j,t=urut(P,J,T,n);L={}
    for k in D.files:
        if k[0]=='L' and k[1:].isdigit():
            a=D[k];a=a if st<1 else a[:int(len(a)*.5)];L[k[1:]]=[len(a),df(pak(a[:,:3],a[:,3],a[:,4]))]
    o=dict(x0=-170,z0=-180,w=340,d=270,st=st,nx=nx,nz=nz,q=Q,h=b,n=len(p),p=df(pak(p,j,t)),lahan=L);s=json.dumps(o,separators=(',',':'));open(OUT+nm+'.json','w').write(s);print(nm,nx,nz,len(b)//1024,'KB tinggi',len(p),'pohon',len(o['p'])//1024,'KB; total',len(s)//1024,'KB')
