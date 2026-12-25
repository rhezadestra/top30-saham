from kit import *
def pelana(m,w,d,h,rh,wc=0xffffff,ov=.09,y=0):
    m.box(0,y,0,w,h,d,PLS,wc,top=False,cat=1,sub=0);a,b=w/2+ov,d/2+ov*.8;y0=y+h-ov*rh/(w/2)
    for k in(-1,1):p=[(k*a,y0,k*b),(k*a,y0,-k*b),(0,y+h+rh,-k*b),(0,y+h+rh,k*b)];m.quad(*p,GTG,0xc0623c,sub=0);q=[(k*a,y0-.03,-k*b),(k*a,y0-.03,k*b),(0,y+h+rh-.03,k*b),(0,y+h+rh-.03,-k*b)];m.quad(*q,KYU,0x8a6a4a,sub=0)
    for k in(-1,1):m.tri(*((-w/2,y+h,k*d/2),(w/2,y+h,k*d/2),(0,y+h+rh-.02,k*d/2))[::1 if k>0 else -1],PLS,wc,cat=1)
    m.beam((0,y+h+rh+.005,-b),(0,y+h+rh+.005,b),.04,.03,GTG,0xa85232)
def limas(m,w,d,h,rh,wc=0xffffff,ov=.09,y=0,at=0xb9583a):
    m.box(0,y,0,w,h,d,PLS,wc,top=False,cat=1,sub=0);a,b=w/2+ov,d/2+ov;r=max(0,(max(w,d)-min(w,d))/2);A,B=((r,0),(0,0)) if w>=d else ((0,0),(r,0));y0=y+h-.03;y1=y+h+rh;c=[(-a,y0,b),(a,y0,b),(a,y0,-b),(-a,y0,-b)]
    if w>=d:t=[(-r,y1,0),(r,y1,0)];m.quad(c[0],c[1],t[1],t[0],GTG,at,sub=0);m.quad(c[2],c[3],t[0],t[1],GTG,at,sub=0);m.tri(c[1],c[2],t[1],GTG,at);m.tri(c[3],c[0],t[0],GTG,at)
    else:t=[(0,y1,r),(0,y1,-r)];m.tri(c[0],c[1],t[0],GTG,at);m.quad(c[1],c[2],t[1],t[0],GTG,at,sub=0);m.tri(c[2],c[3],t[1],GTG,at);m.quad(c[3],c[0],t[0],t[1],GTG,at,sub=0)
    m.quad((-a,y0-.002,-b),(-a,y0-.002,b),(a,y0-.002,b),(a,y0-.002,-b),PLS,0xd8d2c6,sub=0)
def bukaan(m,L,z,s=1):
    for x,y,w,h,k in L:m.box(x,y,z,w,h,.012,GLS if k else KYU,0xffffff if k else 0x7a5636,sub=0,g=.5 if k else 0)
def rumah1():
    m=Mesh();m.sub=0;m.box(0,0,0,1.02,.04,1.22,BTN,0xaaa69c);pelana(m,.92,1.05,.44,.34,y=.03);bukaan(m,[(-.24,.17,.20,.18,1),(.02,.04,.15,.32,0),(.28,.17,.20,.18,1)],.531);bukaan(m,[(-.2,.17,.2,.18,1),(.2,.17,.2,.18,1)],-.531)
    for s in(-1,1):
        for z in(-.25,.22):m.box(s*.466,.17,z,.012,.18,.22,GLS,g=.5,sub=0)
    m.quad((-.40,.40,.76),(.36,.40,.76),(.36,.50,.52),(-.40,.50,.52),GTG,0xb9583a,sub=0);[m.box(x,.03,.74,.03,.38,.03,KYU,0x8a6a4a,sub=0) for x in(-.36,.32)];return m
def rumah2():
    m=Mesh();m.sub=0;m.box(0,0,0,1.24,.04,1.0,BTN,0xaaa69c);limas(m,1.1,.84,.42,.36,y=.03);bukaan(m,[(-.36,.16,.20,.18,1),(-.06,.04,.15,.32,0),(.24,.16,.26,.18,1)],.426);bukaan(m,[(-.3,.16,.2,.18,1),(.3,.16,.2,.18,1)],-.426);[m.box(s*.556,.16,0,.012,.18,.24,GLS,g=.5,sub=0) for s in(-1,1)]
    m.push(-.42,0,.50);pelana(m,.46,.34,.36,.18,y=.03);m.pop();return m
def rumah3():
    m=Mesh();m.sub=0;m.box(0,0,0,1.0,.04,1.1,BTN,0xaaa69c);m.box(0,.03,0,.92,.42,.98,PLS,0xffffff,cat=1,sub=0);m.push(0,.45,-.08);limas(m,.86,.80,.38,.30,at=0x9a4a34);m.pop();bukaan(m,[(-.24,.15,.22,.2,1),(.04,.04,.15,.32,0),(.28,.12,.24,.22,1)],.495);bukaan(m,[(-.22,.58,.2,.18,1),(.2,.58,.2,.18,1)],.326);m.rail([(-.44,.45,.47),(.44,.45,.47)],.09,.006,0xe9e9e4,.11);[m.box(s*.466,.58,-.05,.012,.18,.24,GLS,g=.5,sub=0) for s in(-1,1)];m.cyl(.32,.84,-.36,.07,.07,.16,8,CAT,0xe07b2c,nv=1);return m
def ruko():
    m=Mesh();m.sub=0;m.box(0,0,0,1.9,.04,1.1,BTN,0xaaa69c)
    for i in range(3):
        x=-.6+i*.6;m.box(x,.03,0,.58,.86,.95,PLS,0xffffff,cat=1,sub=0);m.box(x,.06,.48,.48,.26,.012,LVR,0x8f979c,sub=0);m.box(x,.48,.48,.40,.22,.012,GLS,g=.6,sub=0);m.quad((x-.28,.33,.70),(x+.28,.33,.70),(x+.28,.42,.48),(x-.28,.42,.48),ATP,[0xc8412f,0x2f6ea8,0x3f8f5f][i],sub=0);m.box(x+.1,.89,-.2,.16,.12,.14,LVR,0xb8bcbf,sub=0)
    m.cyl(-.7,.89,-.25,.08,.08,.18,8,CAT,0xe07b2c,nv=1);return m
def musala():
    m=Mesh();m.sub=0;m.box(0,0,0,1.5,.05,1.5,BTN,0xc9c4b8);m.box(0,.05,0,1.16,.52,1.16,PLS,0xf6f4ee,sub=0);m.box(0,.57,0,1.24,.05,1.24,PLS,0xe9e6de,sub=0);m.cyl(0,.62,0,.34,.34,.12,18,PLS,0xf6f4ee,False,nv=1);m.dome(0,.74,0,.38,.40,20,6,CAT,0x3f8f7c);m.cyl(0,1.12,0,.012,.006,.16,5,GAL,0xe0b85a,nv=1)
    for x in(-.36,0,.36):m.box(x,.09,.585,.18,.34,.012,GLS,g=.7,sub=0);m.box(x,.09,-.585,.18,.34,.012,GLS,g=.5,sub=0)
    m.cyl(.78,0,.62,.09,.075,1.5,10,PLS,0xf6f4ee,nv=2);m.cyl(.78,1.25,.62,.13,.13,.04,10,PLS,0xe9e6de,nv=1);m.dome(.78,1.5,.62,.085,.14,10,4,CAT,0x3f8f7c);return m
R={'rumah1':rumah1,'rumah2':rumah2,'rumah3':rumah3,'ruko':ruko,'musala':musala}
