# Perangkat pembuat situs emiten: bangun geometri industri, panggang cahaya, kemas untuk aplikasi.
import numpy as np,json,zlib,base64,subprocess,os,cv2,math,sys
from math import sin,cos,pi,radians
BTN,ASP,DIN,ATP,CAT,KRT,GAL,KCA,BBR,TNH,LAT,BTU,KRK,GTG,PLS,KNT,RMP,PV,KYU,HZD,GRT,LVR,PNL,GLS,AIR=range(25)
TL={BTN:2.,ASP:3.,DIN:.62,ATP:.80,CAT:1.6,KRT:1.3,GAL:1.2,KCA:1.3,BBR:1.6,TNH:4.,LAT:4.,BTU:3.,KRK:2.,GTG:.55,PLS:2.,KNT:.9,RMP:2.5,PV:1.,KYU:1.,HZD:.8,GRT:.5,LVR:.8,PNL:1.6,GLS:1.3,AIR:4.}
ROOT=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','data','dunia'))+'/';HERE='/home/claude/dunia/kerja/situs/'
hexa=lambda h:np.array([(h>>16&255)/255,(h>>8&255)/255,(h&255)/255])
lin=lambda c:np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
class Mesh:
    def __init__(s):s.P=[];s.N=[];s.U=[];s.L=[];s.C=[];s.G=[];s.F=[];s.n=0;s.M=[np.eye(4)];s.sub=1.3;s.cat=1.
    # tumpukan transformasi
    def push(s,x=0,y=0,z=0,ry=0,k=1,rx=0,rz=0):
        c,q=cos(ry),sin(ry);A=np.array([[c,0,q,0],[0,1,0,0],[-q,0,c,0],[0,0,0,1.]])
        if rx:a,b=cos(rx),sin(rx);A=A@np.array([[1,0,0,0],[0,a,-b,0],[0,b,a,0],[0,0,0,1.]])
        if rz:a,b=cos(rz),sin(rz);A=A@np.array([[a,-b,0,0],[b,a,0,0],[0,0,1,0],[0,0,0,1.]])
        k=np.array([k]*3 if np.isscalar(k) else k);A[:3,:3]=A[:3,:3]*k;A[:3,3]=[x,y,z];s.M.append(s.M[-1]@A);return s
    def pop(s):s.M.pop();return s
    def __enter__(s):return s
    def __exit__(s,*a):s.pop()
    def raw(s,P,N,U,F,lay,c,g=0,cat=0.):
        M=s.M[-1];P=np.asarray(P,'f8')@M[:3,:3].T+M[:3,3];Q=np.linalg.inv(M[:3,:3]).T;N=np.asarray(N,'f8')@Q.T;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);n=len(P);s.P.append(P);s.N.append(N);s.U.append(np.asarray(U,'f8'));s.L.append(np.full(n,lay));c=lin(hexa(c)) if isinstance(c,int) else np.asarray(c,'f8');s.C.append(np.concatenate([np.broadcast_to(c,(n,3)),np.full((n,1),cat)],1));s.G.append(np.full(n,g,'f8'));F=np.asarray(F,'i8').reshape(-1,3);s.F.append((F[:,::-1] if np.linalg.det(M[:3,:3])<0 else F)+s.n);s.n+=n
    def quad(s,a,b,c,d,lay,col=0xffffff,g=0,tl=None,uv=None,sub=None,cat=0.):
        # a kiri-bawah, b kanan-bawah, c kanan-atas, d kiri-atas (berlawanan jarum jam dari luar)
        a,b,c,d=[np.asarray(q,'f8') for q in(a,b,c,d)];t=tl or TL[lay];w=max(np.linalg.norm(b-a),np.linalg.norm(c-d));h=max(np.linalg.norm(d-a),np.linalg.norm(c-b));m=s.sub if sub is None else sub;nu=max(1,min(24,int(np.ceil(w/m-.01)))) if m else 1;nv=max(1,min(16,int(np.ceil(h/m-.01)))) if m else 1
        u,v=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1));u=u.ravel()[:,None];v=v.ravel()[:,None];P=(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v;n=np.cross(b-a,d-a);n=n if np.linalg.norm(n)>1e-9 else np.cross(c-b,d-b)
        if uv is None:U=np.concatenate([u*w/t,(1-v)*h/t],1)
        else:U=np.concatenate([uv[0]+(uv[2]-uv[0])*u,uv[1]+(uv[3]-uv[1])*(1-v)],1)
        i=np.arange(nv)[:,None]*(nu+1)+np.arange(nu)[None];i=i.ravel();s.raw(P,np.broadcast_to(n,(len(P),3)),U,np.stack([i,i+1,i+nu+2,i,i+nu+2,i+nu+1],1),lay,col,g,cat)
    def tri(s,a,b,c,lay,col=0xffffff,tl=None,cat=0.):
        a,b,c=[np.asarray(q,'f8') for q in(a,b,c)];t=tl or TL[lay];n=np.cross(b-a,c-a);e=(b-a)/max(np.linalg.norm(b-a),1e-9);k=np.cross(n/max(np.linalg.norm(n),1e-9),e);s.raw([a,b,c],[n]*3,[[np.dot(p-a,e)/t,-np.dot(p-a,k)/t] for p in(a,b,c)],[[0,1,2]],lay,col,0,cat)
    def box(s,x,y,z,w,h,d,lay=PLS,col=0xffffff,top=None,tcol=None,ry=0,bot=False,g=0,tl=None,sub=None,cat=0.,sides='fblr'):
        # x,z pusat; y dasar
        s.push(x,y,z,ry);a,b=w/2,d/2;q=lambda *p:s.quad(*p,lay,col,g,tl,None,sub,cat)
        if 'f' in sides:q((-a,0,b),(a,0,b),(a,h,b),(-a,h,b))
        if 'b' in sides:q((a,0,-b),(-a,0,-b),(-a,h,-b),(a,h,-b))
        if 'r' in sides:q((a,0,b),(a,0,-b),(a,h,-b),(a,h,b))
        if 'l' in sides:q((-a,0,-b),(-a,0,b),(-a,h,b),(-a,h,-b))
        if top is not False:s.quad((-a,h,b),(a,h,b),(a,h,-b),(-a,h,-b),lay if top is None else top,col if tcol is None else tcol,0 if top is not None else g,tl if top is None else None,None,sub,cat)
        if bot:s.quad((-a,0,-b),(a,0,-b),(a,0,b),(-a,0,b),lay,col,g,tl,None,sub,cat)
        return s.pop()
    def cyl(s,x,y,z,r0,r1,h,n=20,lay=CAT,col=0xffffff,top=True,tlay=None,tcol=None,nv=None,a0=0,a1=2*pi,g=0,cat=0.,smooth=True,tl=None):
        t=tl or TL[lay];nv=nv or max(1,min(10,int(np.ceil(h/max(s.sub or 9,.01)))));A=np.linspace(a0,a1,n+1);V=np.linspace(0,1,nv+1);k=(r0-r1)/max(h,1e-6);P=[];Nn=[];U=[]
        ur=max(1,round((a1-a0)*max(r0,r1)/t))
        for v in V:
            r=r0+(r1-r0)*v
            for i,a in enumerate(A):P.append((x+cos(a)*r,y+h*v,z+sin(a)*r));Nn.append((cos(a),k,sin(a)));U.append((-i/n*ur,(1-v)*h/t))
        F=[];m=n+1
        for j in range(nv):
            for i in range(n):p=j*m+i;F+=[(p,p+m,p+1),(p+1,p+m,p+m+1)]
        s.raw(P,Nn,U,F,lay,col,g,cat)
        if top and r1>1e-3:
            l=lay if tlay is None else tlay;tt=TL[l];P=[(x,y+h,z)]+[(x+cos(a)*r1,y+h,z+sin(a)*r1) for a in A];s.raw(P,[(0,1,0)]*len(P),[(p[0]/tt,p[2]/tt) for p in P],[(0,i+2,i+1) for i in range(n)],l,col if tcol is None else tcol,0,cat)
        return s
    def cone(s,x,y,z,r,h,n=20,lay=CAT,col=0xffffff,**k):return s.cyl(x,y,z,r,.001,h,n,lay,col,False,**k)
    def dome(s,x,y,z,r,h,n=22,m=6,lay=CAT,col=0xffffff,full=False,cat=0.):
        P=[];Nn=[];U=[];F=[];V=np.linspace(-pi/2 if full else 0,pi/2,m*(2 if full else 1)+1);t=TL[lay]
        for v in V:
            for i in range(n+1):a=i/n*2*pi;c=cos(v);P.append((x+cos(a)*c*r,y+sin(v)*h,z+sin(a)*c*r));Nn.append((cos(a)*c/r,sin(v)/h,sin(a)*c/r));U.append((-i/n*max(1,round(2*pi*r/t)),-v*r/t))
        for j in range(len(V)-1):
            for i in range(n):p=j*(n+1)+i;F+=[(p,p+n+1,p+1),(p+1,p+n+1,p+n+2)]
        s.raw(P,Nn,U,F,lay,col,0,cat);return s
    def sweep(s,pts,prof,lay,col,closed=True,cap=True,g=0,cat=0.,up=(0,1,0),smooth=False):
        # profil 2D (kanan, atas) disapu sepanjang garis
        P=np.asarray(pts,'f8');n=len(P);T=np.zeros_like(P);T[1:-1]=P[2:]-P[:-2];T[0]=P[1]-P[0];T[-1]=P[-1]-P[-2]
        for i in range(1,n-1):
            a=P[i]-P[i-1];b=P[i+1]-P[i];T[i]=a/max(np.linalg.norm(a),1e-9)+b/max(np.linalg.norm(b),1e-9)
        T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9);pf=np.asarray(prof,'f8');m=len(pf);ln=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);R=[]
        for i in range(n):
            u=np.array(up,'f8');r=np.cross(T[i],u);l=np.linalg.norm(r)
            if l<1e-3:r=np.cross(T[i],(0,0,1.));l=np.linalg.norm(r)
            r/=l;v=np.cross(r,T[i])
            if 0<i<n-1:
                a=P[i]-P[i-1];a/=max(np.linalg.norm(a),1e-9);k=1/max(.5,abs(np.dot(a,T[i])))
            else:k=1
            R.append(P[i]+pf[:,:1]*r*k+pf[:,1:]*v*(k if abs(T[i][1])>.3 else 1))
        t=TL[lay];per=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.concatenate([pf,pf[:1]]),axis=0),axis=1))]);M=m if closed else m-1
        if smooth:
            V=[];Nn=[];U=[];F=[]
            for i in range(n):
                c=R[i].mean(0)
                for j in range(m+1):q=R[i][j%m];V.append(q);Nn.append(q-c);U.append((per[j]/t,ln[i]/t))
            for i in range(n-1):
                for j in range(m):p=i*(m+1)+j;F+=[(p,p+1,p+m+1),(p+1,p+m+2,p+m+1)]
            s.raw(V,Nn,U,F,lay,col,g,cat)
        else:
            for i in range(n-1):
                for j in range(M):
                    a,b,c,d=R[i][j],R[i][(j+1)%m],R[i+1][(j+1)%m],R[i+1][j];nn=np.cross(b-a,d-a);s.raw([a,b,c,d],[nn]*4,[(per[j]/t,ln[i]/t),(per[j+1]/t,ln[i]/t),(per[j+1]/t,ln[i+1]/t),(per[j]/t,ln[i+1]/t)],[(0,1,2),(0,2,3)],lay,col,g,cat)
        if cap and closed:
            for q,o in((R[0],-T[0]),(R[-1],T[-1])):
                c=q.mean(0);idx=[(0,(j+1)%m+1,j+1) if o is not T[-1] and np.allclose(o,-T[0]) else (0,j+1,(j+1)%m+1) for j in range(m)];s.raw(np.concatenate([[c],q]),[o]*(m+1),[(0,0)]*(m+1),idx,lay,col,g,cat)
        return s
    def pipe(s,pts,r,n=8,lay=CAT,col=0xffffff,el=0.,**k):
        # el>0: belokan membulat
        if el>0 and len(pts)>2:
            P=[np.asarray(p,'f8') for p in pts];Q=[P[0]]
            for i in range(1,len(P)-1):
                a=P[i-1]-P[i];b=P[i+1]-P[i];la,lb=np.linalg.norm(a),np.linalg.norm(b);e=min(el,la*.45,lb*.45);p0=P[i]+a/la*e;p2=P[i]+b/lb*e
                for t in(0,.33,.67,1):Q.append((1-t)**2*p0+2*t*(1-t)*P[i]+t*t*p2)
            pts=Q+[P[-1]]
        return s.sweep(pts,[(cos(-a)*r,sin(-a)*r) for a in np.arange(n)/n*2*pi],lay,col,smooth=n>4,**k)
    def beam(s,a,b,w,h=None,lay=CAT,col=0xffffff,**k):h=h or w;return s.sweep([a,b],[(-w/2,h/2),(w/2,h/2),(w/2,-h/2),(-w/2,-h/2)],lay,col,**k)
    def rod(s,a,b,r,lay=GAL,col=0xffffff,n=5,**k):return s.sweep([a,b],[(cos(-t)*r,sin(-t)*r) for t in np.arange(n)/n*2*pi],lay,col,cap=False,smooth=True,**k)
    def truss(s,a,b,w,h,n,r=.02,lay=CAT,col=0xffffff,bot=True):
        # balok rangka persegi dari a ke b (sumbu di tengah bawah)
        a,b=np.asarray(a,'f8'),np.asarray(b,'f8');t=(b-a)/np.linalg.norm(b-a);q=np.cross(t,(0,1,0.));q=q/max(np.linalg.norm(q),1e-6) if np.linalg.norm(q)>1e-3 else np.array([1,0,0.]);u=np.cross(q,t);K=[(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)];pt=lambda i,k:a+(b-a)*i/n+q*K[k][0]+u*K[k][1]
        for k in range(4):s.rod(pt(0,k),pt(n,k),r*1.5,lay,col,4)
        for i in range(n):
            for k in((0,3),(1,2),(3,2))+(((0,1),) if bot else ()):s.rod(pt(i,k[i%2]),pt(i+1,k[1-i%2]),r,lay,col,3)
        return s
    def lattice(s,x,y,z,w0,w1,h,n,r=.025,lay=CAT,col=None,cols=None):
        # menara rangka empat kaki
        for i in range(n):
            a,b=w0+(w1-w0)*i/n,w0+(w1-w0)*(i+1)/n;y0,y1=y+h*i/n,y+h*(i+1)/n;c=cols[int(i*len(cols)/n)] if cols else (col if col is not None else 0xffffff);p=[(x+u*a,y0,z+v*a) for u,v in((1,1),(1,-1),(-1,-1),(-1,1))];q=[(x+u*b,y1,z+v*b) for u,v in((1,1),(1,-1),(-1,-1),(-1,1))]
            for k in range(4):s.rod(p[k],q[k],r*1.6,lay,c,4);s.rod(p[k],q[(k+1)%4],r*.8,lay,c,3);s.rod(p[(k+1)%4],q[k],r*.8,lay,c,3);s.rod(q[k],q[(k+1)%4],r*.8,lay,c,3)
        return s
    def rail(s,pts,h=.12,r=.006,col=0xd8a51c,step=.3):
        for a,b in zip(pts[:-1],pts[1:]):
            a,b=np.asarray(a,'f8'),np.asarray(b,'f8');l=np.linalg.norm(b-a);s.rod(a+(0,h,0),b+(0,h,0),r,CAT,col,3);s.rod(a+(0,h*.5,0),b+(0,h*.5,0),r*.8,CAT,col,3);n=max(1,int(l/step))
            for i in range(n+1):p=a+(b-a)*i/n;s.rod(p,p+(0,h,0),r,CAT,col,3)
        return s
    def atap(s,x,y,z,w,d,h,lay=ATP,col=0xffffff,ov=.06,ry=0,wl=DIN,wc=0xffffff,vent=0):
        # atap pelana: bubungan sepanjang d (sumbu z), lebar w
        s.push(x,y,z,ry);a,b=w/2+ov,d/2+ov;y0=-ov*h/(w/2);t=.03
        for k in(-1,1):
            p=[(k*a,y0+t,k*b),(k*a,y0+t,-k*b),(0,h+t,-k*b),(0,h+t,k*b)];s.quad(*p,lay,col)
            q=[(k*a,y0,-k*b),(k*a,y0,k*b),(0,h,k*b),(0,h,-k*b)];s.quad(*q,lay,col,sub=0)
        for k in(-1,1):s.tri(*((-w/2,0,k*d/2),(w/2,0,k*d/2),(0,h,k*d/2))[::1 if k>0 else -1],wl,wc)
        if vent:s.box(0,h-.04,0,w*.10,vent,d*.94,LVR,col,top=ATP,tcol=col)
        return s.pop()
    def tangga(s,a,b,w=.12,col=0xd8a51c):
        a,b=np.asarray(a,'f8'),np.asarray(b,'f8');n=max(3,int(abs(b[1]-a[1])/.05));t=b-a;t[1]=0;q=np.cross((0,1,0),t/max(np.linalg.norm(t),1e-6))*w/2
        for k in(-1,1):s.beam(a+q*k,b+q*k,.012,.03,CAT,col);s.rod(a+q*k+(0,.12,0),b+q*k+(0,.12,0),.006,CAT,col,3)
        for i in range(n):p=a+(b-a)*(i+.5)/n;s.beam(p-q,p+q,.03,.008,GRT,0x8a8f94)
        return s
    def done(s):
        return dict(P=np.concatenate(s.P),N=np.concatenate(s.N),U=np.concatenate(s.U),L=np.concatenate(s.L),C=np.concatenate(s.C),G=np.concatenate(s.G),F=np.concatenate(s.F)) if s.P else None
def panggang(T,Q,L,K=96):
    T.astype('f4').tofile('/tmp/_t.f32');Q.astype('f4').tofile('/tmp/_q.f32');np.asarray(L if len(L) else np.zeros((0,5)),'f4').tofile('/tmp/_l.f32');subprocess.run([HERE+'panggang','/tmp/_t.f32',str(len(T)),'/tmp/_q.f32',str(len(Q)),'/tmp/_l.f32',str(len(L)),str(K),'/tmp/_o.f32'],check=True);o=np.fromfile('/tmp/_o.f32','f4').reshape(-1,2);return o[:,0],o[:,1]
def df(b):c=zlib.compressobj(9,zlib.DEFLATED,-15);return base64.b64encode(c.compress(bytes(b))+c.flush()).decode()
def zz(a):a=a.astype('i4');return ((a<<1)^(a>>31)).astype('u4')
def bid(a,nb):  # selisih berurutan (dibungkus nb byte) -> zigzag -> bidang byte
    h=1<<(8*nb-1);d=np.diff(a.astype('i8'),axis=0,prepend=np.zeros((1,)+a.shape[1:],'i8'));d=((d+h)&(2*h-1))-h;z=((d<<1)^(d>>63)).astype('u8');return b''.join((z[...,k]>>(8*b)&255).astype('u1').tobytes() for k in range(z.shape[1]) for b in range(nb))
def okt(n):
    n=n/np.maximum(np.abs(n).sum(1,keepdims=True),1e-9);p=n[:,[0,2]].copy();m=n[:,1]<0;s=np.where(p>=0,1,-1);p[m]=((1-np.abs(p[:,::-1]))*s)[m];return np.round(p*127).astype('i4')
def kemas(m,ao,lm,R):
    """atribut dikuantisasi, titik diurut menurut pemakaian, lalu dideflasi"""
    q=float(np.abs(m['P']).max())*1.01/32000;P=np.round(m['P']/q).astype('i4');U=np.clip(np.round(m['U']*64),-32000,32000).astype('i4');O=okt(m['N']);pal,ci=np.unique(np.round(np.clip(m['C'],0,1)*255).astype('u1'),axis=0,return_inverse=True);assert len(pal)<65000
    A=np.clip(np.round(ao*255),0,255).astype('i4');Lm=np.clip(np.round(np.sqrt(np.clip(lm,0,4)/4)*255),0,255).astype('i4');key=np.concatenate([P,U,O,m['L'][:,None].astype('i4'),ci.reshape(-1,1),(m['G'][:,None]*100).astype('i4'),(A[:,None]//6)],1);_,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.reshape(-1);F=inv[m['F']]
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];o=np.full(len(fi),-1,'i8');u,f1=np.unique(F.ravel(),return_index=True);o[u[np.argsort(f1)]]=np.arange(len(u));F=o[F];v=np.zeros(len(u),'i8');v[o[u]]=fi[u]
    ix=F.ravel();mx=np.maximum.accumulate(np.concatenate([[-1],ix[:-1]]));dt=(mx+1-ix)  # selisih terhadap titik baru berikutnya
    b=bid(P[v],2)+bid(U[v],2)+bid(O[v],1)+bid(ci.reshape(-1,1)[v],2)+bid(np.stack([m['L'][v].astype('i4'),A[v],Lm[v],(m['G'][v]*100).astype('i4')],1),1)+(dt&255).astype('u1').tobytes()+(dt>>8&255).astype('u1').tobytes()+(dt>>16&255).astype('u1').tobytes()
    return dict(n=len(v),t=len(F),q=q,pal=base64.b64encode(pal.tobytes()).decode(),b=df(b))
