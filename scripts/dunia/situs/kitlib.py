from kit import *
Y=0xe8b21c;W=0xf2f2ee
def roda(m,x,y,z,r,w,n=14):
    m.push(x,y,z,0,1,pi/2);m.cyl(0,-w/2,0,r,r,w,n,GRT,0x2a2b2d,True,GRT,0x303133,1);m.cyl(0,-w/2-.004,0,r*.52,r*.52,w+.008,10,CAT,Y,True,nv=1);m.cyl(0,-w/2-.010,0,r*.2,r*.2,w+.02,6,GAL,0x777b80,True,nv=1);m.pop()
def truk(isi,warna=0xffffff):
    m=Mesh();m.sub=0
    for x,w in((.33,.13),):
        for z in(-.24,.24):roda(m,x,.135,z,.135,w)
    for z in(-.25,-.12,.12,.25):roda(m,-.24,.135,z,.135,.11)
    m.box(.02,.10,0,.86,.09,.20,CAT,0x33363a);m.box(-.24,.10,0,.1,.08,.5,CAT,0x2c2e31)
    m.box(.40,.13,0,.22,.17,.30,CAT,warna,cat=1);m.box(.512,.14,0,.012,.15,.22,LVR,0x34373b);m.box(.42,.30,0,.26,.02,.60,GRT,0x8b9095)  # dek
    m.box(.41,.32,.17,.15,.13,.17,CAT,warna,cat=1);m.box(.487,.37,.17,.006,.075,.15,GLS,0xffffff,g=.25);m.box(.41,.37,.257,.13,.075,.006,GLS,0xffffff,g=.2);m.box(.36,.32,-.17,.18,.08,.16,CAT,0x7b8086)
    for z in(-.24,-.16,.16,.24):m.box(.535,.19,z,.012,.035,.05,CAT,0xfff4d2,g=1.)
    m.rail([(.54,.32,-.29),(.54,.32,.29),(.30,.32,.29)],.07,.004,0xf0c030,.12);m.tangga((.56,.02,-.20),(.52,.30,-.20),.05,Y)
    # bak
    s=[(.30,.47),(.52,.49),(.52,.52),(.30,.52),(-.20,.50),(-.50,.40),(-.50,.36),(-.18,.24),(.24,.24)];b=[]
    for sgn in(-1,1):
        z=sgn*.29;P=[(x,y,z) for x,y in((.30,.52),(.27,.27),(-.18,.24),(-.52,.36),(-.50,.45),(-.20,.52))]
        for i in range(1,5):
            t=[P[0],P[i],P[i+1]];m.tri(*(t if sgn<0 else t[::-1]),CAT,warna,cat=1);t=[(x,y,z-sgn*.02) for x,y,z in t];m.tri(*(t[::-1] if sgn<0 else t),CAT,0x8a7a62)
        for x in(.18,.04,-.10,-.24,-.36):m.box(x,.27,z+sgn*.008,.022,.24,.02,CAT,warna,cat=1)
    m.quad((.27,.27,-.29),(.27,.27,.29),(.30,.52,.29),(.30,.52,-.29),CAT,warna,cat=1);m.quad((-.18,.24,-.29),(-.18,.24,.29),(.27,.27,.29),(.27,.27,-.29),CAT,0x5a5d60);m.quad((-.52,.36,-.29),(-.52,.36,.29),(-.18,.24,.29),(-.18,.24,-.29),CAT,0x6a6d70)
    m.box(.43,.515,0,.27,.018,.60,CAT,warna,cat=1)  # kanopi
    if isi is not None:
        rg=np.random.default_rng(2);nx,nz=9,7;V=[];
        for j in range(nz):
            for i in range(nx):
                u,v=i/(nx-1),j/(nz-1);x=-.44+.72*u;z=-.27+.54*v;h=.47+.17*sin(pi*u)**.7*sin(pi*v)**.7+rg.normal(0,.012);V.append((x,h if 0<i<nx-1 and 0<j<nz-1 else .47-(.05 if i==0 else 0),z))
        V=np.array(V);F=[];
        for j in range(nz-1):
            for i in range(nx-1):p=j*nx+i;F+=[(p,p+nx,p+1),(p+1,p+nx,p+nx+1)]
        F=np.array(F);T=V[F].reshape(-1,3);n=np.cross(T[1::3]-T[0::3],T[2::3]-T[0::3]);m.raw(T,np.repeat(n,3,0),T[:,[0,2]]/1.2,np.arange(len(T)).reshape(-1,3),*isi)
    return m
def exca(warna=0xffffff,s=1.):
    m=Mesh();m.sub=0;m.push(k=s)
    for z in(-.24,.24):
        p=[(-.42,.10),(-.36,.02),(.36,.02),(.42,.10),(.36,.18),(-.36,.18)];m.push(0,0,z);m.sweep([(0,0,-.075),(0,0,.075)],[(x,y) for x,y in p],GRT,0x2f3134);m.pop()
        for i in range(-3,4):m.box(i*.105,.178,z,.05,.014,.16,GAL,0x4a4d50)
    m.box(0,.08,0,.42,.10,.34,CAT,0x3a3d41);m.cyl(0,.18,0,.17,.17,.05,16,GAL,0x55585c)
    m.box(-.16,.23,0,.66,.23,.50,CAT,warna,cat=1);m.box(-.42,.25,0,.16,.19,.52,LVR,0x3c4045);m.box(-.10,.46,-.08,.42,.05,.28,CAT,0x8e9398);m.cyl(-.30,.50,-.14,.022,.022,.10,8,GAL,0x4a4d50);m.cyl(-.30,.50,-.06,.022,.022,.10,8,GAL,0x4a4d50)
    m.box(.20,.30,.18,.18,.25,.16,CAT,warna,cat=1);m.box(.293,.36,.18,.006,.17,.14,GLS,g=.25);m.box(.20,.38,.263,.16,.14,.006,GLS,g=.2);m.rail([(-.46,.46,-.25),(-.46,.46,.25),(.05,.46,.25)],.06,.004,0xf0c030,.14)
    # lengan
    z=-.04;B=[(.12,.34),(.52,.80),(.80,.92),(1.02,.78)]
    for a,b,w,h in((B[0],B[1],.13,.17),(B[1],B[2],.12,.19),(B[2],(1.22,.56),.10,.14),((1.22,.56),(1.16,.26),.09,.11)):m.beam((a[0],a[1],z),(b[0],b[1],z),w,h,CAT,warna,cat=1)
    m.rod((.18,.30,z-.09),(.55,.72,z-.09),.022,GAL,0xc9cdd1,8);m.rod((.18,.30,z+.09),(.55,.72,z+.09),.022,GAL,0xc9cdd1,8);m.rod((.62,.98,z),(1.10,.72,z),.022,GAL,0xc9cdd1,8);m.rod((1.18,.70,z),(1.28,.40,z),.02,GAL,0xc9cdd1,8)
    p=[(1.10,.28),(1.30,.32),(1.36,.12),(1.22,.02),(1.04,.10)];m.push(0,0,z);m.sweep([(0,0,-.13),(0,0,.13)],p,CAT,0x6a5a40)
    for i in range(5):m.box(1.03,.06,-.11+i*.055,.05,.03,.02,GAL,0x8d9195)
    m.pop();m.pop();return m
def dozer():
    m=Mesh();m.sub=0
    for z in(-.12,.12):m.push(0,0,z);m.sweep([(0,0,-.035),(0,0,.035)],[(-.20,.05),(-.16,.0),(.16,.0),(.20,.05),(.12,.11),(-.14,.11)],GRT,0x2d2f32);m.pop()
    m.box(.05,.09,0,.24,.11,.15,CAT,Y);m.box(.175,.10,0,.01,.09,.13,LVR,0x33363a);m.box(-.10,.09,0,.13,.10,.16,CAT,Y);m.box(-.08,.19,0,.12,.10,.15,GLS,g=.2);m.box(-.08,.285,0,.15,.012,.18,CAT,Y);m.cyl(.09,.20,.03,.008,.008,.09,6,GAL,0x4a4d50)
    m.quad((.25,.01,.21),(.25,.01,-.21),(.27,.15,-.21),(.27,.15,.21),GAL,0xa9adb0);m.quad((.23,.01,-.21),(.23,.01,.21),(.25,.15,.21),(.25,.15,-.21),CAT,Y)
    for z in(-.15,.15):m.beam((-.02,.05,z),(.23,.06,z),.02,.03,CAT,Y)
    m.beam((-.20,.09,0),(-.30,.05,0),.04,.05,CAT,0x55585c);return m
def kepala(m,x,c=1.):  # kepala truk jalan raya
    m.box(x,.045,0,.19,.20,.20,CAT,0xffffff,cat=c);m.box(x+.097,.14,0,.004,.08,.18,GLS,g=.2);m.box(x+.097,.06,0,.006,.05,.17,LVR,0x3a3d41);m.box(x,.245,0,.15,.035,.18,CAT,0xffffff,cat=c)
    for z in(-.075,.075):m.box(x+.1,.055,z,.006,.02,.03,CAT,0xfff4d2,g=1.)
def rd(m,L,r=.045,w=.045,g=.095):
    for x in L:
        for z in(-g,g):m.push(x,r,z,0,1,pi/2);m.cyl(0,-w/2,0,r,r,w,9,GRT,0x232426,True,CAT,0x9a9ea2,1);m.pop()
def lori():
    m=Mesh();m.sub=0;kepala(m,.60);rd(m,[.62,.42,.36,-.36,-.44,-.52]);m.box(-.02,.075,0,1.16,.03,.10,CAT,0x3a3d41);m.box(-.10,.105,0,1.00,.23,.21,KNT,0xffffff,cat=1,tl=.5);return m
def tangki():
    m=Mesh();m.sub=0;kepala(m,.50);rd(m,[.52,.34,.28,-.28,-.36]);m.box(-.05,.075,0,.92,.03,.10,CAT,0x3a3d41);m.push(-.47,.205,0,0,1,0,-pi/2);m.cyl(0,0,0,.105,.105,.84,14,CAT,0xe9ecee,True,nv=1);m.pop()
    for x in(-.3,-.05,.2):m.cyl(x,.305,0,.03,.03,.015,8,GAL,0x9a9ea2)
    return m
def mobil():
    m=Mesh();m.sub=0;m.box(0,.03,0,.42,.055,.17,CAT,0xffffff,cat=1);m.box(-.115,.085,0,.17,.02,.16,CAT,0x33363a);m.box(.045,.085,0,.17,.055,.15,GLS);m.box(.04,.138,0,.14,.010,.145,CAT,0xffffff,cat=1);rd(m,[.13,-.13],.034,.03,.07)
    for z in(-.06,.06):m.box(.211,.05,z,.003,.018,.03,CAT,0xfff4d2,g=1.)
    return m
def bis():
    m=Mesh();m.sub=0;m.box(0,.035,0,.95,.22,.205,CAT,0xffffff,cat=1);m.box(0,.125,0,.955,.08,.208,GLS,g=.35);m.box(-.1,.255,0,.35,.03,.15,CAT,0xe8eaec);rd(m,[.33,-.27],.042,.04,.088);return m
def kontainer():
    m=Mesh();m.sub=0;m.box(0,0,0,.50,.215,.205,KNT,0xffffff,cat=1,tl=.5)
    for x in(-.245,.245):
        for z in(-.098,.098):m.box(x,0,z,.012,.217,.012,CAT,0xffffff,cat=1)
    return m
def kont40():
    m=Mesh();m.sub=0;m.box(0,0,0,1.0,.235,.205,KNT,0xffffff,cat=1,tl=.5)
    for x in(-.495,-.25,.25,.495):
        for z in(-.098,.098):m.box(x,0,z,.012,.237,.012,CAT,0xffffff,cat=1)
    return m
def bogi(m,x):
    for d in(-.075,.075):
        for z in(-.06,.06):m.push(x+d,.042,z,0,1,pi/2);m.cyl(0,-.012,0,.042,.042,.024,10,GAL,0x4a4d50,True,nv=1);m.pop()
    m.box(x,.035,0,.21,.03,.15,CAT,0x2f3134)
def gerbong():
    m=Mesh();m.sub=0;bogi(m,-.36);bogi(m,.36);m.box(0,.07,0,1.10,.03,.16,CAT,0x3a3d41);a,b=.54,.115
    for s in(-1,1):m.quad(*[(s*x,y,s*b2) for x,y,b2 in((-a+.05,.10,b),(a-.05,.10,b),(a,.30,b),(-a,.30,b))],CAT,0xffffff,cat=1);m.quad(*[(s*x,y,s*z) for x,y,z in((a-.05,.10,b),(a-.05,.10,-b),(a,.30,-b),(a,.30,b))],CAT,0xffffff,cat=1)
    for i in range(-4,5):
        for s in(-1,1):m.box(i*.12,.10,s*(b+.004),.012,.20,.01,CAT,0xffffff,cat=1)
    rg=np.random.default_rng(4);nx,nz=13,5;V=np.array([(-.53+1.06*i/(nx-1),.285+(.055*(1-abs(j/2-1)**2)+rg.normal(0,.006) if 0<i<nx-1 and 0<j<nz-1 else 0),-.112+.224*j/(nz-1)) for j in range(nz) for i in range(nx)]);F=[]
    for j in range(nz-1):
        for i in range(nx-1):p=j*nx+i;F+=[(p,p+nx,p+1),(p+1,p+nx,p+nx+1)]
    T=V[np.array(F)].reshape(-1,3);n=np.cross(T[1::3]-T[0::3],T[2::3]-T[0::3]);m.raw(T,np.repeat(n,3,0),T[:,[0,2]]/.8,np.arange(len(T)).reshape(-1,3),BBR,0xffffff);return m
def lok():
    m=Mesh();m.sub=0;bogi(m,-.48);bogi(m,.48);m.box(0,.08,0,1.46,.05,.22,CAT,0x33363a);m.box(-.10,.13,0,1.02,.20,.19,CAT,0xffffff,cat=1);m.box(-.10,.17,0,1.024,.05,.194,CAT,0xf2f2ee);m.box(.50,.13,0,.26,.25,.215,CAT,0xffffff,cat=1);m.box(.634,.27,0,.004,.07,.18,GLS,g=.3);m.box(.50,.28,0,.20,.06,.219,GLS,g=.25);m.box(-.66,.13,0,.10,.14,.18,CAT,0xffffff,cat=1)
    for x in(-.4,-.15,.1):m.box(x,.33,0,.14,.02,.12,LVR,0x44484d)
    m.cyl(-.02,.33,0,.02,.02,.05,8,GAL,0x3a3d41)
    for z in(-.06,.06):m.box(.735,.12,z,.006,.02,.03,CAT,0xfff4d2,g=1.)
    m.rail([(-.70,.13,.11),(.36,.13,.11)],.07,.004,0xf0f0ea,.12);m.rail([(-.70,.13,-.11),(.36,.13,-.11)],.07,.004,0xf0f0ea,.12);return m
def forklif():
    m=Mesh();m.sub=0;m.box(-.03,.03,0,.17,.08,.10,CAT,0xe07b1c);m.box(-.03,.11,0,.09,.09,.09,GLS);m.box(-.03,.195,0,.11,.01,.10,CAT,0x33363a);m.box(.07,.0,0,.012,.22,.08,GAL,0x55585c);m.box(.13,.012,.03,.11,.008,.015,GAL,0x9a9ea2);m.box(.13,.012,-.03,.11,.008,.015,GAL,0x9a9ea2);rd(m,[.03,-.09],.026,.02,.05);return m
D={'trukb':lambda:truk((BBR,0xffffff)),'trukt':lambda:truk((TNH,0xd8cfc4)),'trukl':lambda:truk((LAT,0xffffff)),'trukk':lambda:truk((BTU,0xd9d6cf)),'truk0':lambda:truk(None),'exca':exca,'dozer':dozer,'lori':lori,'tangki':tangki,'mobil':mobil,'bis':bis,'kontainer':kontainer,'kont40':kont40,'gerbong':gerbong,'lok':lok,'forklif':forklif}
from kitrumah import R as RUMAH
D.update(RUMAH)
try:
    from kitkapal import KP;D.update(KP)
except ImportError:pass
if __name__=='__main__':
    o={}
    for k,f in D.items():
        m=f().done();T=np.concatenate([m['P'][m['F']].reshape(-1,9),np.array([[-3,0,-3,-3,0,3,3,0,-3],[3,0,-3,-3,0,3,3,0,3]],'f8')]);ao,_=panggang(T,np.concatenate([m['P'],m['N']],1),[],160);R=float(np.abs(m['P']).max())*1.05;o[k]=kemas(m,ao,ao*0,R);print(k,o[k]['n'],o[k]['t'],len(o[k]['b'])//1024,'KB',end=' | ')
    s=json.dumps(o,separators=(',',':'));open(ROOT+'kit.json','w').write(s);print('\ntotal',len(s)//1024,'KB')
