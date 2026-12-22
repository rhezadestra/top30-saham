# Kemas model kantor + orang menjadi berkas ringkas untuk web.
import json,struct,zlib,base64,pickle,sys,os,numpy as np
from PIL import Image
OUT='/home/claude/top30-saham/data/kantor/';os.makedirs(OUT,exist_ok=True)
class Blob:
    def __init__(s): s.b=bytearray();s.h=[]
    def add(s,name,a,delta=True):
        a=np.ascontiguousarray(a);n,c=(a.shape[0],a.shape[1] if a.ndim>1 else 1);t={'int16':'i2','uint16':'u2','uint8':'u1','int8':'i1','uint32':'u4'}[a.dtype.name];w=a.dtype.itemsize;x=a.reshape(n,c).T.astype(np.int64)  # per komponen
        if delta: x=np.concatenate([x[:,:1],np.diff(x,axis=1)],1);h=1<<(8*w-1);x=((x+h)%(2*h))-h;x=(x<<1)^(x>>63)
        x=x&((1<<(8*w))-1);o=len(s.b)
        for k in range(w): s.b+=((x>>(8*k))&255).astype('u1').tobytes()
        s.h.append([name,t,n,c,int(delta),o]);return a
    def save(s,f,meta):
        z=zlib.compressobj(9,zlib.DEFLATED,-15,9);d=z.compress(bytes(s.b))+z.flush();j=json.dumps(dict(meta=meta,a=s.h,n=len(s.b),b=base64.b64encode(d).decode()),separators=(',',':'));open(OUT+f,'w').write(j);print(f,'mentah',len(s.b)//1000,'KB, padat',len(d)//1000,'KB, berkas',len(j)//1000,'KB')
def octn(n):
    n=n/np.maximum(np.abs(n).sum(1,keepdims=True),1e-9);p=n[:,:2].copy();m=n[:,2]<0;q=(1-np.abs(p[:,::-1]))*np.where(p>=0,1,-1);p[m]=q[m];return np.round(p*32767).astype('i2')
def glb(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t={5126:'f4',5123:'u2',5125:'u4',5121:'u1'}[a['componentType']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride')
        if st and st!=c*np.dtype(t).itemsize: return np.array([np.frombuffer(B,t,c,o+k*st) for k in range(a['count'])])
        return np.frombuffer(B,t,a['count']*c,o).reshape(a['count'],c)
    out=[]
    def node(i,M):
        q=j['nodes'][i];L=np.eye(4)
        if 'matrix' in q: L=np.array(q['matrix']).reshape(4,4).T
        else:
            t=q.get('translation',[0,0,0]);r=q.get('rotation',[0,0,0,1]);s=q.get('scale',[1,1,1]);x,y,z,w=r;R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);L[:3,:3]=R*np.array(s);L[:3,3]=t
        M=M@L
        if 'mesh' in q:
            for p in j['meshes'][q['mesh']]['primitives']:
                A={k:acc(v) for k,v in p['attributes'].items()};P=A['POSITION']@M[:3,:3].T+M[:3,3];N=A['NORMAL']@np.linalg.inv(M[:3,:3]);N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);out.append(dict(m=j['materials'][p['material']],P=P,N=N,A=A,I=acc(p['indices']).reshape(-1,3).astype('i8')))
        for c in q.get('children',[]): node(c,M)
    for i in j['scenes'][0]['nodes']: node(i,np.eye(4))
    img=lambda t:j['images'][j['textures'][t['index']]['source']]['name'] if t else None
    for o in out:
        m=o['m'];b=m.get('pbrMetallicRoughness',{});o['n']=m['name'];o['col']=np.array(b.get('baseColorFactor',[1,1,1,1])[:3]);o['r']=b.get('roughnessFactor',1);o['me']=b.get('metallicFactor',1);o['t']=img(b.get('baseColorTexture'));o['nt']=img(m.get('normalTexture'));o['ns']=m.get('normalTexture',{}).get('scale',1);o['em']=np.array(m.get('emissiveFactor',[0,0,0]))*m.get('extensions',{}).get('KHR_materials_emissive_strength',{}).get('emissiveStrength',1)
    return out
DS=('leaf','kap','f_cream','kertas')
def quantpos(P): lo=P.min(0);hi=P.max(0);s=np.maximum(hi-lo,1e-6);return np.round((P-lo)/s*65535).astype('u2'),[lo.round(5).tolist(),s.round(5).tolist()]
def order(P,I): # urutkan ulang verteks menurut pemakaian agar delta kecil
    f=I.ravel();u,first=np.unique(f,return_index=True);o=u[np.argsort(first)];inv=np.zeros(len(P),'i8')-1;inv[o]=np.arange(len(o));return o,inv[I]
def office():
    G=glb('/home/claude/mk/out2/office.glb');B=Blob();meta=dict(g=[]);S={};EM=[];pr=None;walk=[]
    for o in G:
        n=o['n'];kind='lm' if 'TEXCOORD_1' in o['A'] else 'vx' if '_IRN' in o['A'] else None
        if n=='probe': pr=o;continue
        if n.startswith('SCR_') or n=='RACK': S.setdefault(('scr',n),[]).append(o)
        elif n=='GLASS': S.setdefault(('glass',''),[]).append(o)
        elif n.startswith('e_'): EM.append(o)
        else: S.setdefault((kind,o['t'] or '',o['nt'] or '',int(n.startswith(DS))),[]).append(o)
        walk.append(o)
    kv=[o['A'][k] for o in G if '_IRN' in o['A'] and o['n']!='probe' for k in('_IRN','_IRD','_IRS')];K=[float(np.percentile(np.concatenate([o['A'][k] for o in G if '_IRN' in o['A'] and o['n']!='probe']),99.8)) for k in('_IRN','_IRD','_IRS')];meta['vk']=[round(x,5) for x in K];enc=lambda a,k:np.round(np.sqrt(np.clip(a/k,0,1))*255).astype('u1')
    def cat(L,f): return np.concatenate([f(o) for o in L])
    def geo(tag,L,extra=()):
        I=[];b=0
        for o in L: I.append(o['I']+b);b+=len(o['P'])
        I=np.concatenate(I);P=cat(L,lambda o:o['P']);od,I=order(P,I);q,bb=quantpos(P[od]);B.add(tag+'.p',q);B.add(tag+'.n',octn(cat(L,lambda o:o['N'])[od]));B.add(tag+'.i',I.ravel().astype('u2' if len(od)<65536 else 'u4'));return od,bb
    for (kind,*rest),L in S.items():
        tag='g%d'%len(meta['g'])
        if kind in('lm','vx'):
            od,bb=geo(tag,L);uv=cat(L,lambda o:o['A']['TEXCOORD_0']);m=dict(k=kind,t=rest[0],nt=rest[1],ds=rest[2],bb=bb,names=sorted({o['n'] for o in L}))
            if rest[0]:
                uv=uv.astype('f8');u=uv[od];lo=np.floor(u.min(0));s=max((u-lo).max(),1e-3);m['uv']=[lo.tolist(),float(s)];B.add(tag+'.u',np.round((u-lo)/s*65535).astype('u2'))
            c=cat(L,lambda o:np.tile(np.concatenate([np.sqrt(np.clip(o['col']/1.6,0,1)),[o['r']]]),(len(o['P']),1)));B.add(tag+'.c',np.round(c[od]*255).astype('u1'));x=cat(L,lambda o:np.tile([o['me'],o['ns']/2],(len(o['P']),1)));B.add(tag+'.m',np.round(x[od]*255).astype('u1'))
            if kind=='lm': B.add(tag+'.l',np.round(np.clip(cat(L,lambda o:o['A']['TEXCOORD_1'])[od],0,1)*65535).astype('u2'))
            else:
                for a,k,kk in zip('nds',('_IRN','_IRD','_IRS'),K): B.add(tag+'.'+a,enc(cat(L,lambda o:o['A'][k])[od],kk)) if a!='n' else B.add(tag+'.q',enc(cat(L,lambda o:o['A'][k])[od],kk))
        else:
            od,bb=geo(tag,L);m=dict(k=kind,t=rest[0],bb=bb)
            if kind=='scr': u=cat(L,lambda o:o['A']['TEXCOORD_0'])[od];B.add(tag+'.u',np.round(np.clip(u,0,1)*65535).astype('u2'))
        meta['g'].append(m)
    tag='em';od,bb=geo(tag,EM);e=cat(EM,lambda o:np.tile(o['em']/max(1,o['em'].max()),(len(o['P']),1)));B.add('em.c',np.round(np.sqrt(e[od])*255).astype('u1'));k=cat(EM,lambda o:np.full((len(o['P']),1),min(9,o['em'].max())/9));B.add('em.m',np.round(k[od]*255).astype('u1'));meta['em']=bb
    # probe cahaya: 20x11x2 titik, 6 arah
    PX=np.zeros((2,11,20,6,9),'f');cn=np.zeros((2,11,20,6),'f')
    for p,n,a,b,c in zip(pr['P'],pr['N'],pr['A']['_IRN'],pr['A']['_IRD'],pr['A']['_IRS']):
        i=int(round((p[0]+10.45)/1.1));jj=int(round((-p[2]+5.5)/1.1));z=int(p[1]>.8);d=int(np.argmax(np.abs(n)));d=d*2+(n[d]<0);PX[z,jj,i,d]+=np.concatenate([a,b,c]);cn[z,jj,i,d]+=1
    PX/=np.maximum(cn,1)[...,None];lum=PX[...,:3].mean((-1,-2));med=np.median(lum)
    for z in range(2): # titik di dalam benda: pakai tetangga
        bad=lum[z]<med*.22;src=PX[z].copy()
        for jj,i in zip(*np.where(bad)):
            q=[(abs(a-jj)+abs(b-i),a,b) for a in range(11) for b in range(20) if not bad[a,b]];q.sort();PX[z,jj,i]=np.mean([src[a,b] for _,a,b in q[:3]],0)
        print('probe gelap',int(bad.sum()))
    B.add('probe',np.concatenate([enc(PX[...,k*3:k*3+3],K[k]) for k in range(3)],-1).reshape(-1,9))
    # peta jalan 0.15 m
    cs=.15;W,H=int(21.6/cs),int(11.4/cs);bl=np.zeros((H,W),bool)
    for o in walk:
        if o['n'] in('concrete','c_news','c_own','c_lav','c_cream','c_teal') or o['n']=='oak' and 1: 
            if o['n']!='oak' : 
                if o['P'][:,1].max()<.12: continue
        T=o['P'][o['I']];lo=T[:,:,1].min(1);hi=T[:,:,1].max(1);k=(hi>.10)&(lo<1.75)
        for t in T[k]:
            x0,x1=t[:,0].min(),t[:,0].max();z0,z1=t[:,2].min(),t[:,2].max();n=max(2,int(max(x1-x0,z1-z0,hi.max()*0)/cs*2)+2)
            a,b=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,n));m=a+b<=1.0001;a=a[m];b=b[m];p=t[0]+a[:,None]*(t[1]-t[0])+b[:,None]*(t[2]-t[0]);p=p[(p[:,1]>.10)&(p[:,1]<1.75)];ii=((p[:,0]+10.8)/cs).astype(int);jj=((p[:,2]+5.7)/cs).astype(int);v=(ii>=0)&(ii<W)&(jj>=0)&(jj<H);bl[jj[v],ii[v]]=True
    from scipy.ndimage import distance_transform_edt as edt,label
    d=edt(~bl)*cs;free=d>.24;jj,ii=np.mgrid[0:H,0:W];X=ii*cs-10.8+cs/2;Z=jj*cs-5.7+cs/2;free&=(np.abs(X)<10.45)&(np.abs(Z)<5.45);rx=np.abs(X)-9.4;rz=np.abs(Z)-4.4;free&=~((rx>0)&(rz>0)&(np.hypot(rx,rz)>1.05));lb,nn=label(free);main=np.bincount(lb[lb>0]).argmax();free=lb==main;print('petak jalan',W,H,free.sum(),'wilayah',nn)
    B.add('walk',np.packbits(free.ravel()),False);meta['walk']=[W,H,cs,-10.8,-5.7]
    # robot dan bola dunia
    RB=pickle.load(open('/home/claude/mk/out2/robot.pkl','rb'));A=[o for o in RB if not o['em']];Z=[o for o in RB if o['em']]
    for o in RB: o['I']=np.asarray(o['T']).astype('i8')
    od,meta['rb']=geo('rb',A);B.add('rb.c',np.round(cat(A,lambda o:np.tile(np.concatenate([np.sqrt(np.clip(np.array(o['c'])/1.6,0,1)),[o['r']]]),(len(o['P']),1)))[od]*255).astype('u1'));B.add('rb.m',np.round(cat(A,lambda o:np.tile([o['me'],.5],(len(o['P']),1)))[od]*255).astype('u1'));od,meta['re']=geo('re',Z)
    from PIL import ImageDraw
    im=Image.new('L',(1440,720));d=ImageDraw.Draw(im)
    for p in json.load(open('/home/claude/mk/out2/land.json')):
        for k,rg in enumerate(p): d.polygon([((x+180)*4,(90-y)*4) for x,y in rg],fill=255 if k==0 else 0)
    B.add('land',np.packbits(np.array(im.resize((360,180),Image.BOX)).ravel()>110),False)
    meta['lk']=json.load(open('/home/claude/mk/out2/lm.json'));B.save('gedung.json',meta);Image.fromarray((~free*160+bl*80).astype('u1')).resize((W*6,H*6),0).save('/home/claude/mk/out2/walk.png')
def quatpack(q): q=q/np.linalg.norm(q,axis=-1,keepdims=True);return np.round(q*32767).astype('i2')
def people():
    D=pickle.load(open('/home/claude/mk/out2/chars.pkl','rb'));Bb=pickle.load(open('/home/claude/mk/baby/baby.pkl','rb'));CH=dict(D['ch']);cl={k:dict(dur=d,q=q,root=r,y=0,speed=0) for k,(d,q,r) in Bb['clips'].items()};CH['baby']=dict(mesh=Bb['mesh'],rest=Bb['rest'],parent=Bb['parent'],clips=cl);BN={'baby':Bb['bones']}
    B=Blob();meta=dict(bones=D['bones'],bb=Bb['bones'],ch={});os.makedirs(OUT,exist_ok=True)
    for k,c in CH.items():
        m=dict(rest=np.round(c['rest'],5).tolist(),parent=c['parent'],mesh=[],clips={})
        for i,(n,g) in enumerate(c['mesh']):
            t=f'{k}{i}';od,I=order(g['P'],np.asarray(g['T']));q,bb=quantpos(g['P'][od]);B.add(t+'.p',q);B.add(t+'.n',octn(g['N'][od]));u=np.asarray(g['UV'],float)[od].copy();u[:,1]=1-u[:,1];lo=np.floor(u.min(0)+1e-6);s=max((u-lo).max(),1e-3);B.add(t+'.u',np.round((u-lo)/s*65535).astype('u2'));W=g['W'][od];ix=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,ix,1);w=w/np.maximum(w.sum(1,keepdims=True),1e-9);wq=np.round(w*255).astype('i4');wq[:,0]+=255-wq.sum(1);ix=np.where(wq==0,ix[:,:1],ix);B.add(t+'.j',ix.astype('u1'));B.add(t+'.w',wq.astype('u1'));B.add(t+'.i',I.ravel().astype('u2'));m['mesh'].append(dict(t=n,bb=bb,uv=[lo.tolist(),s]))
        for n,a in c['clips'].items():
            t=f'{k}.{n}';q=quatpack(a['q']);F=len(q);B.add(t+'.q',q.reshape(F,-1));r=np.asarray(a['root']);B.add(t+'.r',np.round(r*8000).astype('i2'));m['clips'][n]=dict(d=round(a['dur'],3),f=F,y=round(a['y'],4),v=round(a['speed'],3))
        meta['ch'][k]=m
    B.save('orang.json',meta)
def robot():
    import subprocess
def tex():
    T='/home/claude/mk/tex/';X='/home/claude/mk/tx/'
    def sv(src,name,hi,lo,q=80,alpha=False,ql=None):
        i=Image.open(src);i=i.convert('RGBA' if alpha else 'RGB')
        if alpha: # sebar warna rambut ke bawah piksel tembus supaya tepinya tidak hitam
            a=np.array(i).astype('f4');A=a[...,3:]/255;from scipy.ndimage import gaussian_filter as gf;num=sum(gf(a[...,:3]*A,(s,s,0))*w for s,w in((2,1.),(8,.05),(40,.002)));den=sum(gf(A,(s,s,0))*w for s,w in((2,1.),(8,.05),(40,.002)));c=num/np.maximum(den,1e-6);a[...,:3]=np.where(A>.6,a[...,:3],c);i=Image.fromarray(np.clip(a,0,255).astype('u1'),'RGBA')
        for z,s in(('',hi),('_k',lo)):
            w=min(i.width,s);h=max(1,round(i.height*w/i.width));i.resize((w,h),Image.LANCZOS).save(OUT+name+z+'.webp',quality=q,method=6,alpha_quality=70,exact=alpha)
    for n,h,l,q in(('oak',1024,512,82),('walnut',1024,512,80),('concrete',1024,512,80),('marble',1024,512,82),('fabric',512,256,78),('carpet',512,256,78),('oak_n',512,256,76),('walnut_n',512,256,72),('concrete_n',512,256,70),('fabric_n',512,256,74),('carpet_n',512,256,74)): sv(T+n+'.jpg',n,h,l,q)
    D=json.load(open(OUT+'orang.json'))['meta']
    for k,c in D['ch'].items():
        for m in c['mesh']:
            t=m['t']
            if t.startswith('baby'): sv('/home/claude/mk/baby/'+t+'.png',t,1024,512,86);continue
            f=next(X+t+e for e in('_color.png','_opacity_color.png') if os.path.exists(X+t+e));al=Image.open(f).mode=='RGBA' and ('opacity' in t or 'glasses' in t or 'opacity' in f);h=1024 if 'body' in t or 'head' in t else 512;sv(f,t,h,512 if h==1024 else 256,80,al)
            if os.path.exists(X+t+'_normal.png') and ('body' in t or 'head' in t): sv(X+t+'_normal.png',t+'_n',512,256,74)
    for a in 'nds':
        i=Image.open('/home/claude/mk/out2/lm_%s.jpg'%a)
        for z,s in(('',2048),('_k',1024)): i.resize((s,s),Image.LANCZOS).save(OUT+'cahaya_'+a+z+'.webp',quality=84,method=6)
    F=[f for f in os.listdir(OUT) if f.endswith('.webp')];print('tekstur PC',sum(os.path.getsize(OUT+f) for f in F if '_k.' not in f)//1000,'KB, HP',sum(os.path.getsize(OUT+f) for f in F if '_k.' in f)//1000,'KB',len(F))
if __name__=='__main__':
    for a in sys.argv[1:]: globals()[a]()
