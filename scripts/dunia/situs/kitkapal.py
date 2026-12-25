from kit import *
def lambung(m,L,B,fb,fd,dr,warna,buritan=.96,haluan=.30,naik=.0,bawah=0x8f2f28,lay=CAT,pagar_=.10,flare=.18,xs=26,geladak=0x55705f,kep=None):
    """lambung kapal: haluan ke +x. fb lambung bebas buritan, fd lambung bebas haluan, dr sarat"""
    u=np.linspace(0,1,xs);S=[]
    for t in u:
        x=-L/2+L*t;k=np.clip((t-(1-haluan))/haluan,0,1);w=B/2*(1-k**2.1)*(1 if t>.06 else .90+.10*t/.06);wd=B/2*(1-np.clip((t-(1-haluan*.92))/(haluan*.92),0,1)**3.0*.97);y=fb+(fd-fb)*np.clip((t-.58)/.42,0,1)**1.4 if naik==0 else (fb if t<naik else fd);xo=k**2*L*.035
        kl=dr*(1-.55*np.clip((.10-t)/.10,0,1));S.append([(x-xo*1.2,-kl,0),(x-xo*.9,-kl*.82,w*.86),(x-xo*.35,-.0,w),(x+xo*.3,y*.55,w+(wd-w)*.55),(x+xo,y,wd),(x+xo,y+pagar_,wd+.004)])
    for s in(-1,1):
        for i in range(xs-1):
            for j in range(5):
                a,b,c,d=[np.array(q) for q in(S[i][j],S[i+1][j],S[i+1][j+1],S[i][j+1])];a,b,c,d=[q*np.array([1,1,s]) for q in(a,b,c,d)];col=bawah if j<2 else warna;P=[a,b,c,d] if s>0 else [b,a,d,c];m.quad(*P,lay,col,sub=0,cat=1 if j>=2 else 0)
    for i in range(xs-1):
        a,b=S[i][4],S[i+1][4];m.quad((a[0],a[1],a[2]),(b[0],b[1],b[2]),(b[0],b[1],-b[2]),(a[0],a[1],-a[2]),GRT if geladak is None else CAT,geladak or 0x6f767b,sub=0)
        for s in(-1,1):p,q=np.array(S[i][5]),np.array(S[i+1][5]);p0,q0=np.array(S[i][4]),np.array(S[i+1][4]);k=np.array([1,1,s]);w=np.array([0,0,-.02*s]);P=[q0*k+w,p0*k+w,p*k+w,q*k+w];m.quad(*(P if s>0 else [P[1],P[0],P[3],P[2]]),lay,0xdfe2e0,sub=0)
    a=S[0];m.quad((a[4][0],-dr*.4,-a[2][2]),(a[4][0],-dr*.4,a[2][2]),(a[4][0],a[4][1],a[4][2]),(a[4][0],a[4][1],-a[4][2]),lay,warna,sub=0,cat=1)
    return S
def dk(m,x,y,z,w,h,d,c=0xf4f4ef,kaca=True,g=.55):  # satu tingkat rumah geladak
    m.box(x,y,z,w,h,d,CAT,c,sub=.8)
    if kaca:m.box(x,y+h*.42,z,w+.012,h*.34,d+.012,GLS,0xffffff,top=False,sub=0,g=g)
def anjung(m,x,y,w,h,d,c=0xf4f4ef):
    m.box(x,y,0,w,h*.35,d,CAT,c,sub=0);p=.05
    for s in(-1,1):m.quad(*[(s*a,b,s*e) for a,b,e in((-(w/2),y+h*.35,d/2),((w/2),y+h*.35,d/2),((w/2+p),y+h*.82,d/2+p),(-(w/2+p),y+h*.82,d/2+p))][::1] if False else [(x+q[0],q[1],q[2]) for q in((-w/2,y+h*.35,s*d/2),(w/2,y+h*.35,s*d/2),(w/2+p,y+h*.82,s*(d/2+p)),(-w/2-p,y+h*.82,s*(d/2+p)))][::s if s>0 else 1] if s>0 else [(x+q[0],q[1],q[2]) for q in((w/2,y+h*.35,-d/2),(-w/2,y+h*.35,-d/2),(-w/2-p,y+h*.82,-(d/2+p)),(w/2+p,y+h*.82,-(d/2+p)))],GLS,0xffffff,sub=0,g=.5);m.quad(*([(x+s*w/2,y+h*.35,s*d/2),(x+s*w/2,y+h*.35,-s*d/2),(x+s*(w/2+p),y+h*.82,-s*(d/2+p)),(x+s*(w/2+p),y+h*.82,s*(d/2+p))]),GLS,0xffffff,sub=0,g=.5)
    m.box(x,y+h*.82,0,w+p*2+.06,h*.16,d+p*2+.06,CAT,c,sub=0)
def tiangk(m,x,y,h=.9):
    m.cyl(x,y,0,.035,.02,h,6,CAT,0xf0f0ea,nv=1);m.beam((x,y+h*.55,-.22),(x,y+h*.55,.22),.025,.025,CAT,0xf0f0ea);m.box(x+.05,y+h*.62,0,.05,.03,.34,CAT,0xf4f4f0,sub=0);m.dome(x-.12,y+h*.25,.16,.07,.08,10,4,CAT,0xf4f4f0,True);m.cyl(x,y+h,0,.01,.006,.3,4,GAL,0xd0d3d4,nv=1);m.dome(x,y+h*.8,0,.02,.02,6,3,CAT,0xfff4d2,True)
def muatan(m,x0,x1,y,w,sd=1):
    rg=np.random.default_rng(sd);x=x0
    while x<x1-.3:
        t=rg.integers(0,4);l=[.5,.36,.62,.5][t]
        for z in(-w*.26,w*.26):
            if rg.random()<.14:continue
            if t==0:m.box(x+l/2,y,z,.48,.21,.20,KNT,int(rg.choice([0x2f6ea8,0xc8412f,0xe9e6de,0x3f8f5f])),tl=.5,sub=0)
            elif t==1:m.cyl(x+l/2,y,z,.13,.13,.24,12,CAT,0xe9ebea,nv=1)
            elif t==2:[m.pipe([(x,y+.04+j*.07,z+k*.075-.11),(x+l,y+.04+j*.07,z+k*.075-.11)],.035,6,GAL,0x9a7a5c) for k in range(4) for j in range(2)]
            else:m.box(x+l/2,y,z,.40,.12,.30,CAT,0x55585c,sub=0);m.box(x+l/2,y+.12,z,.26,.12,.2,CAT,0xe0a322,sub=0)
        x+=l+.10
def psv():  # kapal pasok anjungan: geladak panjang di belakang, rumah geladak di depan
    m=Mesh();m.sub=1.;lambung(m,8.4,1.9,.42,.95,.45,0xffffff,naik=0,haluan=.26,geladak=0x7a5a44,pagar_=.16);dk(m,2.35,.62,0,2.0,.42,1.62);dk(m,2.45,1.04,0,1.8,.40,1.50);dk(m,2.55,1.44,0,1.5,.38,1.36);anjung(m,2.55,1.82,1.05,.46,1.44);tiangk(m,2.35,2.26,1.0)
    for z in(-.62,.62):m.cyl(1.55,1.44,z,.12,.10,.62,10,CAT,0x2f6ea8,True,GRT,0x222426,nv=1);m.box(1.95,1.08,z*1.32,.52,.16,.18,CAT,0xe8641c,sub=0)
    muatan(m,-3.8,1.1,.43,1.6,3);m.box(-4.05,.42,0,.10,.30,1.7,CAT,0xffffff,sub=0,cat=1);m.rail([(-4.1,.58,.93),(1.2,.60,.93)],.10,.006,0xe9e9e4,.5);m.rail([(-4.1,.58,-.93),(1.2,.60,-.93)],.10,.006,0xe9e9e4,.5);m.cyl(3.75,1.02,0,.09,.09,.10,10,GAL,0x55585c,nv=1);return m
def ahts():  # kapal penarik jangkar: buritan rendah, derek besar, dek kerja
    m=Mesh();m.sub=1.;lambung(m,7.2,1.9,.34,1.10,.50,0xffffff,haluan=.30,geladak=0x6f5140,pagar_=.20);dk(m,1.55,.60,0,2.3,.44,1.60);dk(m,1.75,1.04,0,1.8,.42,1.46);dk(m,1.85,1.46,0,1.4,.40,1.32);anjung(m,1.85,1.86,1.02,.48,1.42);tiangk(m,1.6,2.32,1.1)
    for z in(-.60,.60):m.cyl(.95,1.46,z,.15,.13,.72,10,CAT,0xc8412f,True,GRT,0x222426,nv=1);m.box(1.6,1.08,z*1.34,.50,.16,.18,CAT,0xe8641c,sub=0)
    m.box(.12,.40,0,.62,.40,1.2,CAT,0x33506a,sub=0);m.push(.12,.86,0,0,1,pi/2);m.cyl(0,-.5,0,.24,.24,1.0,16,GAL,0x8d8f90,nv=1);[m.cyl(0,q,0,.31,.31,.05,16,CAT,0xe0a322,nv=1) for q in(-.52,-.02,.48)];m.pop();m.push(-3.5,.38,0,0,1,pi/2);m.cyl(0,-.62,0,.13,.13,1.24,14,GAL,0x9aa1a5,nv=1);m.pop();m.rod((.0,1.0,0),(-3.4,.55,0),.018,GAL,0x3a3d41,4)
    m.push(-1.5,.36,.72);m.cyl(0,0,0,.10,.08,.7,8,CAT,0xe0a322,nv=1);m.beam((0,.7,0),(1.1,1.15,0),.07,.09,CAT,0xe0a322);m.pop();m.box(-2.2,.36,-.35,.5,.12,.4,CAT,0x55585c,sub=0);return m
def crew():
    m=Mesh();m.sub=1.;lambung(m,3.6,.86,.26,.46,.22,0xffffff,haluan=.42,geladak=0x8d9599,pagar_=.05);dk(m,.35,.32,0,1.5,.26,.70);anjung(m,.75,.58,.58,.28,.62);tiangk(m,.5,.82,.45);m.rail([(-1.7,.28,.40),(-.5,.29,.40)],.10,.005,0xe9e9e4,.3);m.rail([(-1.7,.28,-.40),(-.5,.29,-.40)],.10,.005,0xe9e9e4,.3);return m
def tunda():
    m=Mesh();m.sub=1.;lambung(m,3.4,1.15,.30,.58,.35,0xffffff,haluan=.40,geladak=0x6f5140,pagar_=.14);dk(m,.45,.42,0,1.2,.34,.78);anjung(m,.55,.76,.66,.40,.74);tiangk(m,.35,1.12,.7);m.cyl(-.15,.76,0,.12,.10,.5,10,CAT,0xe0a322,True,GRT,0x222426,nv=1);m.cyl(-1.0,.30,0,.10,.10,.14,10,GAL,0x55585c,nv=1);return m
def tongkang(isi=BBR,c=0xffffff):
    m=Mesh();m.sub=1.;L,B=9.6,2.6;m.box(0,-.25,0,L,.75,B,CAT,0xffffff,top=CAT,tcol=0x6f767b,cat=1);[m.box(0,.50,s*(B/2-.06),L-.8,.42,.05,CAT,0x55606a,sub=0) for s in(-1,1)];nx,nz=26,7;rg=np.random.default_rng(3);V=[]
    for j in range(nz):
        for i in range(nx):
            v=j/(nz-1)*2-1;u=i/(nx-1);w=abs(((u*4)%1)-.5)*2;V.append((-4.2+8.4*u,.86+(.62-.20*w)*(1-abs(v)**1.6)+rg.normal(0,.02) if 0<j<nz-1 and 0<i<nx-1 else .84,v*(B/2-.09)))
    V=np.array(V);F=[]
    for j in range(nz-1):
        for i in range(nx-1):p=j*nx+i;F+=[(p,p+nx,p+1),(p+1,p+nx,p+nx+1)]
    T=V[np.array(F)].reshape(-1,3);n=np.cross(T[1::3]-T[0::3],T[2::3]-T[0::3]);m.raw(T,np.repeat(n,3,0),T[:,[0,2]]/1.6,np.arange(len(T)).reshape(-1,3),isi,c);return m
def tanker():
    m=Mesh();m.sub=1.6;lambung(m,17.,2.9,.95,1.5,.75,0xffffff,haluan=.16,geladak=0x8a4a38,pagar_=.08,xs=30);dk(m,-6.9,1.0,0,1.9,.55,2.4);dk(m,-6.9,1.55,0,1.7,.52,2.2);dk(m,-6.9,2.07,0,1.6,.50,2.1);dk(m,-6.9,2.57,0,1.5,.48,2.0);anjung(m,-6.8,3.05,1.1,.5,2.9);tiangk(m,-6.9,3.5,1.1);m.box(-8.0,1.0,0,.7,2.6,.9,CAT,0x2f4f6a,sub=0);m.box(-8.0,3.6,0,.5,.2,.6,CAT,0x222426,sub=0)
    for i in range(6):[m.box(-4.6+i*1.75,.98,z,1.4,.05,1.1,CAT,0x7a4030,sub=0) for z in(-.66,.66)]
    for k in range(4):m.pipe([(-5.6,1.16,-.2+k*.13),(5.9,1.16,-.2+k*.13)],.045,7,CAT,[0xc9ced1,0xb8892c,0xc9ced1,0x8fa3b0][k])
    for z in(-1.,1.):m.pipe([(.0,1.16,0),(.0,1.16,z*1.3)],.06,7,CAT,0xc9ced1)
    m.cyl(.6,.98,.9,.10,.08,1.3,8,CAT,0xf0f0ea,nv=1);m.beam((.6,2.2,.9),(2.4,2.5,.9),.08,.10,CAT,0xf0f0ea);m.rail([(-5.6,1.42,.42),(6.0,1.42,.42)],.12,.006,0xe9e9e4,.6);return m
def petikemas():
    m=Mesh();m.sub=1.6;lambung(m,19.,2.9,1.05,1.7,.75,0xffffff,haluan=.18,geladak=0x7a4030,pagar_=.06,xs=30);[dk(m,-5.6,1.1+i*.46,0,1.0,.46,2.5) for i in range(6)];anjung(m,-5.5,3.86,.9,.5,3.0);tiangk(m,-5.6,4.3,1.0);m.box(-7.0,1.1,0,.8,3.0,1.0,CAT,0x2f4f6a,sub=0);rg=np.random.default_rng(9);C=[0x2f6ea8,0xc8412f,0xe9e6de,0x3f8f5f,0xd9702a,0x7a8791,0x8a3a30,0x24405c]
    for i in range(11):
        x=-3.9+i*1.06;h=int(rg.integers(3,6)) if i<9 else 3
        for z in range(8):
            w=1.0 if i<9 else .8
            if abs(z-3.5)*.29>w*1.3:continue
            for y in range(h if rg.random()<.8 else h-1):
                if y<h-1 and 0<z<7 and 0<i<10 and False:continue
                m.box(x,1.08+y*.245,(z-3.5)*.315,1.0,.24,.30,KNT,int(rg.choice(C)),tl=.5,sub=0)
    for z in(-6.4+0,):[m.box(-8.4,1.1+y*.245,(k-3)*.36,1.0,.24,.34,KNT,int(rg.choice(C)),tl=.5,sub=0) for k in range(7) for y in range(3)]
    return m
def curah():
    m=Mesh();m.sub=1.6;lambung(m,16.,2.7,.9,1.45,.75,0xffffff,haluan=.17,geladak=0x7a4030,pagar_=.07,xs=30);[dk(m,-6.5,.95+i*.46,0,1.5,.46,2.2) for i in range(4)];anjung(m,-6.4,2.8,1.0,.5,2.7);tiangk(m,-6.5,3.25,1.);m.box(-7.5,.95,0,.6,2.2,.8,CAT,0x2f4f6a,sub=0)
    for i in range(5):m.box(-4.4+i*2.2,.93,0,1.5,.22,1.7,CAT,0x9a5a44,sub=0);[m.quad(*[(-4.4+i*2.2+a,1.16,b) for a,b in((-.70,.8),(.70,.8),(.70,-.8),(-.70,-.8))],CAT,0x8a4c38,sub=0)]
    for i in range(4):x=-3.3+i*2.2;m.cyl(x,.93,.0,.14,.11,1.5,10,CAT,0xe9e6de,nv=1);m.beam((x,2.3,0),(x+1.5,2.9,.3),.09,.11,CAT,0xe9e6de);m.box(x,2.1,0,.3,.3,.3,CAT,0xe9e6de,sub=0)
    return m
def anjungan():  # anjungan lepas pantai empat kaki dengan helipad, menara, suar
    m=Mesh();m.sub=1.4;K=[(1.5,1.2),(1.5,-1.2),(-1.5,-1.2),(-1.5,1.2)]
    for i,(x,z) in enumerate(K):
        a=np.array([x*1.45,-2.6,z*1.5]);b=np.array([x,2.2,z]);m.rod(a,b,.11,CAT,0xe0a322,10);c=K[(i+1)%4];q=lambda t,x=x,z=z:np.array([x*(1.45-.45*t),-2.6+4.8*t,z*(1.5-.5*t)]);r=lambda t,c=c:np.array([c[0]*(1.45-.45*t),-2.6+4.8*t,c[1]*(1.5-.5*t)])
        for t0,t1 in((.45,.72),(.72,.98)):m.rod(q(t0),r(t1),.05,CAT,0xe0a322,7);m.rod(r(t0),q(t1),.05,CAT,0xe0a322,7)
        for t in(.55,.98):m.rod(q(t),r(t),.055,CAT,0xe0a322,7)
    for y,w,d in((2.2,4.2,3.5),(3.1,4.4,3.7),(4.0,4.2,3.3)):m.box(0,y,0,w,.12,d,GRT,0x9aa1a5,bot=True);m.box(0,y-.02,0,w+.06,.16,d+.06,CAT,0xe0a322,top=False,sub=0);m.rail([(-w/2,y+.12,d/2),(w/2,y+.12,d/2),(w/2,y+.12,-d/2),(-w/2,y+.12,-d/2),(-w/2,y+.12,d/2)],.18,.010,0xf0c030,.4)
    for x in(-1.9,-.6,.7,1.9):
        for z in(-1.4,1.4):m.box(x,2.3,z,.10,1.8,.10,CAT,0xb9c0c4,sub=0)
    m.box(-1.0,2.32,-.4,1.4,.7,1.2,CAT,0xe6e9ea);bej=[(.6,2.62,-1.0),(1.9,2.62,-1.0)];m.pipe(bej,.22,14,CAT,0xe9ebea);m.pipe([(.6,2.62,-.3),(1.9,2.62,-.3)],.22,14,CAT,0xe9ebea);m.box(.9,2.32,.8,1.2,.55,.8,LVR,0xc9ced1);[m.cyl(-1.6+i*.45,2.32,1.2,.12,.12,.6,10,CAT,0xc8412f,nv=1) for i in range(4)]
    m.box(-1.0,3.22,.2,1.7,.72,1.6,KCA,0xf2f2ec,top=CAT,tcol=0xd9dcdd,tl=1.4);m.box(1.1,3.22,.9,1.0,.5,.8,DIN,0xd9dddc);m.box(1.2,3.22,-.8,1.2,.6,1.,CAT,0x2f6ea8)
    m.lattice(1.1,4.12,-.3,.62,.16,4.2,11,.025,CAT,None,(0xf0efe9,0xc8412f,0xf0efe9,0xc8412f));m.box(1.1,8.3,-.3,.4,.18,.4,CAT,0xe0a322,sub=0);m.box(1.1,4.12,-.3,1.6,.5,1.4,CAT,0x55606a,sub=0)
    m.cyl(-1.7,4.75,.9,1.35,1.35,.08,26,CAT,0x4f6f5c,True,CAT,0x4f6f5c,nv=1);m.cyl(-1.7,4.832,.9,.95,.95,.004,26,CAT,0xf2f2ec,nv=1);m.cyl(-1.7,4.838,.9,.84,.84,.004,26,CAT,0x4f6f5c,nv=1);[m.box(-1.7+a,4.844,.9,b,.004,c,CAT,0xf2f2ec,sub=0) for a,b,c in((-.26,.13,.8),(.26,.13,.8),(0,.45,.13))];[m.rod((-1.7+cos(a)*1.0,4.75,.9+sin(a)*1.0),(-1.5+cos(a)*.3,4.1,.7+sin(a)*.3),.04,CAT,0xb9c0c4,5) for a in(.8,2.4,3.9,5.5)]
    m.truss((2.1,4.1,1.4),(4.8,5.9,2.7),.32,.34,11,.018,CAT,0xe0a322);m.pipe([(2.1,4.3,1.4),(4.9,6.2,2.75)],.05,7,GAL,0x9aa1a5);m.push(-1.9,4.12,-1.2);m.cyl(0,0,0,.16,.14,.9,10,CAT,0xe0a322,nv=1);m.truss((0,.9,0),(-1.9,2.3,-1.2),.18,.2,9,.012,CAT,0xe0a322);m.pop();[m.box(x,4.05,z,.06,.06,.06,CAT,0xfff4d2,g=1.,sub=0) for x in(-2.,2.) for z in(-1.6,1.6)];return m
def rtg():  # derek dermaga peti kemas
    m=Mesh();m.sub=1.4;c=0x2f6ea8
    for x in(-.7,.7):
        for z in(-.8,.8):m.box(x,.12,z,.14,3.2,.14,CAT,c,sub=1.6);m.box(x,0,z,.34,.14,.2,CAT,0x33363a,sub=0)
        m.box(x,1.4,0,.12,.14,1.6,CAT,c,sub=0);m.rod((x,1.5,-.8),(x,3.2,.8),.05,CAT,c,5)
    m.box(0,3.2,-.8,1.6,.16,.14,CAT,c,sub=0);m.box(0,3.2,.8,1.6,.16,.14,CAT,c,sub=0);[m.truss((x,3.36,-2.0),(x,3.36,4.6),.16,.24,16,.018,CAT,c) for x in(-.4,.4)];m.box(0,3.62,-1.5,1.0,.55,.9,DIN,0xe9ebea);m.lattice(0,3.36,.8,.40,.12,1.9,5,.03,CAT,c);[m.rod((x,5.2,.8),(x,3.62,4.4),.018,GAL,0x55585c,4) for x in(-.35,.35)];[m.rod((x,5.2,.8),(x,3.62,-1.9),.018,GAL,0x55585c,4) for x in(-.35,.35)];m.box(0,3.02,2.6,.5,.26,.4,CAT,0xe0a322,sub=0);[m.rod((x,3.0,2.6),(x,1.7,2.6),.008,GAL,0x33363a,3) for x in(-.2,.2)];m.box(0,1.62,2.6,.9,.08,.2,CAT,0xe0a322,sub=0);return m
KP={'psv':psv,'ahts':ahts,'crew':crew,'tunda':tunda,'tongkang':tongkang,'tanker':tanker,'petikemas':petikemas,'curah':curah,'anjungan':anjungan,'rtg':rtg}
def derekjib():  # lengan derek menara, sumbu putar di titik asal, menghadap +x
    m=Mesh();m.sub=0;c=0xe0a322;m.box(0,0,0,.30,.10,.30,CAT,0x55585c);m.box(.18,.10,.20,.24,.24,.20,CAT,0xf2f2ec);m.box(.30,.14,.20,.01,.15,.17,GLS,g=.4);m.truss((-1.5,.16,0),(4.6,.16,0),.16,.20,22,.011,CAT,c);m.lattice(0,.30,0,.09,.03,1.0,4,.013,CAT,c)
    for x in(4.0,2.2,-1.35):m.rod((0,1.30,0),(x,.36,0),.008,GAL,0x3d4245,3)
    for i in range(3):m.box(-1.36+i*.17,-.12,0,.14,.34,.22,BTN,0xa9a69e)
    m.box(2.9,.08,0,.18,.08,.14,CAT,0x55585c);[m.rod((2.9+k,.08,0),(2.9+k,-2.0,0),.005,GAL,0x33363a,3) for k in(-.04,.04)];m.box(2.9,-2.1,0,.08,.10,.06,CAT,c);m.box(2.9,-2.32,0,.9,.06,.12,KRT,0xffffff);return m
KP['derekjib']=derekjib
