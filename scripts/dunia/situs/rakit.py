#!/usr/bin/env python3
"""Rakit bangunan 3D satu emiten dari resep: python3 scripts/dunia/situs/rakit.py KODE

Resep: data/dunia/resep/KODE.json  (lihat docs/riset_bangunan.md)
Hasil: data/dunia/k_KODE.json, k_KODE.webp, k_KODE_k.webp
Model buatan tangan (ada s_kode.py, atau k_KODE.json tanpa resep) tidak pernah ditimpa.
"""
import json,os,re,subprocess,sys,zlib
DI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,DI)
import kit
os.makedirs(kit.HERE,exist_ok=True)
if not os.path.exists(kit.HERE+'panggang'):
    subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp',os.path.join(DI,'panggang.c'),'-o',kit.HERE+'panggang','-lm'],check=True)
from tambahan import *

UNSUR={}
def unsur(f):UNSUR[f.__name__]=f;return f

class Petak:
    """satu petak blok: koordinat lokal x -3.8..3.8, z -2.5..2.5 (depan = +z)"""
    def __init__(g,s,cx,cz,k,warna,rg):g.s,g.cx,g.cz,g.k,g.w,g.rg,g.m,g.p=s,cx,cz,k,warna,rg,s.m,s.p
    def X(g,x):return g.cx+x*g.k
    def Z(g,z):return g.cz+z*g.k
    def pasang(g,o,x,z,ry=0,k=1.,c=0xffffff):g.s.pasang(o,g.X(x),g.Z(z),ry,k*g.k,int(c))
    def lampu(g,x,y,z,e=1.,r=4.):g.s.lampu.append([g.X(x),y*g.k,g.Z(z),e,r])
    def asap(g,x,y,z,sz=.6,j=1):g.s.asap.append([g.X(x),y*g.k,g.Z(z),sz*g.k,j])
    def beton(g,c=(168,166,158),x=0,z=0,w=7.6,d=5.0):g.p.beton(g.X(x),g.Z(z),w*g.k,d*g.k,0,c,1.0,.95)
    def tanah(g,c,x=0,z=0,w=7.4,d=4.8):g.p.lap(g.p.tex('dirt_aerial_02',3.,srgb(*c),kon=.9)*(.84+.3*g.p.n2)[...,None],ss(.1,-.1,kotak(g.p.X,g.p.Z,g.X(x),g.Z(z),w*g.k,d*g.k,0,.3)+(g.p.n3-.5)*.2))
    def orang(g,*L,c=ORANYE):
        for x,z in L:orang(g.m,x,z,c)
    def parkir(g,x,z,n,c=None):
        C=c or [0xf4f2ec,g.w,0x24282d,0xf4f2ec,0x9aa1a7,0x2c5f96,MERAH]
        for i in range(n):g.pasang('mobil',x+i*.36,z,pi/2,.9,C[i%len(C)])

@unsur
def kantor_pusat(g):
    m,w=g.m,g.w;g.beton((174,170,162));kantor(m,-1.5,-.7,1.6,1.1,8,0,0xe9eef0);kantor(m,.8,-.9,1.3,1.0,5,0,0xf4eee6);m.box(-1.5,2.92,-.7,1.66,.1,1.16,CAT,w,sub=0,g=.3)
    m.box(1.0,0,.6,2.4,.5,1.0,KCA,0xf2f4f4,top=PLS,tcol=0xd8d8d2);g.parkir(-3.2,1.7,8);[m.cyl(2.8+i*.3,0,.0,.02,.015,1.2,6,GAL,0xdadcdd,nv=1) for i in range(3)];[m.box(2.89+i*.3,1.0,.0,.18,.14,.01,CAT,w,sub=0) for i in range(3)];g.lampu(0,1.6,1.3,1.2,4.5);g.orang((.2,1.2),(.5,1.3),c=w)
@unsur
def pabrik(g):
    m,w=g.m,g.w;g.beton();gudang(m,-.6,-.4,2.3,4.2,1.1,pi/2,0xeef1f1,w,.24,.14,0);m.box(-.6,.8,.77,4.2,.11,.03,CAT,w,sub=0,g=.3)
    for i in range(6):m.box(-2.4+i*.7,.3,.765,.4,.4,.02,GLS,sub=0)
    for i in range(3):silo(m,2.4+i*.56,-1.6,.24,1.15,0,0xe4e6e5,.3)
    cerbong2(m,3.3,-.5,2.2,.11);g.asap(3.3,2.3,-.5,.35,2);konveyor(m,(2.4,1.3,-1.3),(1.4,.95,-.8),.14,.14,.7,0xe4e7e8,w)
    for i in range(6):
        for j in range(3):
            for k in range(1+(i+j)%3):m.box(-3.2+i*.3,k*.14,1.3+j*.26,.24,.13,.2,CAT,[0xc79b66,0xb98a55,0xd8b078][(i+k)%3],sub=0)
    g.pasang('forklif',-1.2,1.6,pi,1.4);g.pasang('trukt',.6,1.6,0,.62,0xe9e6de);g.pasang('trukt',2.2,1.6,0,.62,0xe9e6de);g.orang((-1.6,1.1),(1.4,1.1),(2.8,.4));g.lampu(-.6,1.5,1.2,1.1,4.)
@unsur
def gudang_logistik(g):
    m,w=g.m,g.w;g.beton((160,158,152));gudang(m,-2.0,-.9,2.0,2.9,.95,pi/2,0xeef0ea,w,.2,.1,0);gudang(m,1.6,-.9,2.0,2.9,.95,pi/2,0xeef0ea,w,.2,.1,0)
    for i in range(5):m.box(-3.2+i*.55,.05,.14,.34,.5,.03,LVR,0x7d868c,sub=0);m.box(.4+i*.55,.05,.14,.34,.5,.03,LVR,0x7d868c,sub=0)
    C=[0x2f6ea8,0xc8412f,0xe9e6de,0x3f8f5f,0xd9702a,0x7a8791]
    for i in range(4):
        for j in range(3):
            for k in range(int(g.rg.integers(1,4))):g.s.pasang('kontainer',g.X(-3.1+i*.82),g.Z(1.2+j*.34),0,g.k,int(g.rg.choice(C)),y=k*.27*g.k)
    for x in(.7,1.9,3.1):g.pasang('trukt',x,1.6,pi/2,.6,0xe9e6de)
    g.pasang('forklif',.0,.8,1.2,1.4);g.orang((.2,.5),(2.4,.5),(-1.0,2.2));g.lampu(0,1.6,.8,1.2,5.)
@unsur
def tangki(g):
    m,w=g.m,g.w;g.beton((166,163,154))
    for a,b,ww,dd in((0,-2.3,7.0,.08),(0,1.2,7.0,.08),(-3.5,-.55,.08,3.5),(3.5,-.55,.08,3.5)):m.box(a,0,b,ww,.12,dd,BTN,0xb3afa5,sub=1.)
    for i in range(4):
        for j in range(2):tangkim(m,-2.6+i*1.72,-1.45+j*1.75,.64,.95,0xf2f2ee,pita=w if i%2==0 else None)
    rakpipa(m,[(-3.6,1.5),(3.6,1.5)],.34,.5,5,.03);[g.pasang('tangki',-2.4+i*1.4,2.15,0,.82) for i in range(4)];g.orang((-1.6,1.9),(1.4,1.9));g.lampu(0,1.5,.3,1.3,4.6)
@unsur
def smelter(g):
    m,w=g.m,g.w;g.beton((166,156,142))
    for i in range(2):
        z=-1.5+i*.95;a,b=np.array([-2.0,.95,z]),np.array([1.6,.6,z]);m.pipe([a,b],.2,16,KRT,0xc9a48a)
        for f in(.15,.5,.85):q=a+(b-a)*f;m.box(q[0],0,q[2],.3,q[1]-.22,.44,BTN,0xb5b0a6,sub=0)
        m.box(-2.4,0,z,.7,1.4,.62,DIN,0xd9dddc,top=ATP,tcol=0x9a4f34)
    m.box(2.5,0,-1.0,1.5,1.7,2.0,DIN,0xdcdfdd,top=ATP,tcol=w);m.box(2.5,1.7,-1.0,.9,.5,1.4,DIN,0xdcdfdd,top=ATP,tcol=w);[m.box(3.256,.1,z,.02,.45,.45,CAT,0xffa04a,g=1.6) for z in(-1.5,-.5)]
    cerobong(m,-3.3,-1.0,4.6,.17);g.asap(-3.3,4.7,-1.0,.75,1);cerobong(m,3.5,-2.1,3.8,.14);g.asap(3.5,3.9,-2.1,.55,2)
    for x,r in((-2.8,.6),(-1.5,.55),(-.3,.5)):m.cone(x,0,1.4,r,r*.85,18,BTU,0xb4603a,tl=1.6)
    gudang(m,2.0,1.4,1.1,2.4,.7,pi/2,0xe6e9ea,w,.2,.1,0);rakpipa(m,[(-2.0,.4),(3.4,.4)],.34,.5,4,.03);g.pasang('trukt',.7,2.1,0,.6,0x8c8a83);g.orang((.4,1.0),(1.0,.8));g.lampu(2.5,2.4,.4,1.2,4.6)
@unsur
def semen(g):
    m,w=g.m,g.w;g.beton((170,164,152))
    for i in range(4):silo(m,-3.0+i*.85,-1.4,.38,1.9,0,0xdedbd2,0)
    for k in range(5):m.box(.8,k*.6,-1.3,.9-.08*k,.56,.9-.08*k,DIN,0xd9d6cc,top=ATP,tcol=w)
    a,b=np.array([1.2,.8,-.2]),np.array([3.4,.5,-.2]);m.pipe([a,b],.2,16,KRT,0xc9a48a);[m.box(x,0,-.2,.3,.4,.44,BTN,0xb5b0a6,sub=0) for x in(1.7,2.9)]
    cerobong(m,3.4,-1.6,4.0,.17);g.asap(3.4,4.1,-1.6,.7,1);konveyor(m,(-1.8,.2,.9),(.6,2.5,-.8),.16,.15,.9,0xe4e7e8,w)
    m.cone(-2.4,0,1.0,.85,.75,20,BTU,0xb9b4a6,tl=1.6);[g.pasang('trukt',.9+i*1.2,1.6,0,.6,0xd8d4c8) for i in range(3)];g.orang((-.6,1.6),(.2,1.0));g.lampu(0,2.0,.8,1.2,5.)
@unsur
def pltu(g):
    m,w=g.m,g.w;g.beton((160,158,150))
    for i in range(2):
        x=-1.6+i*1.7;m.box(x,0,-1.1,1.3,1.8,1.5,DIN,0xdcdfdd,top=ATP,tcol=w);m.box(x,1.8,-1.3,.8,.5,.8,DIN,0xdcdfdd,top=ATP,tcol=w);cerobong(m,x,-2.2,4.4,.17);g.asap(x,4.5,-2.2,.75,1)
    m.cone(2.8,0,-1.0,.95,.8,20,BTU,0x2f2f33,tl=1.6);konveyor(m,(2.6,.3,-.6),(.6,1.6,-1.0),.16,.15,.9,0xe4e7e8,w);gardu(m,-1.6,1.2,0,3);[sutet(m,x,1.3,2.6,0) for x in(1.6,3.2)]
    g.orang((.4,.4),(-3.2,.2));g.lampu(0,2.2,.3,1.3,5.)
@unsur
def surya(g):
    m,w=g.m,g.w;g.tanah((150,140,112))
    for j in range(5):
        for i in range(7):
            x,z=-3.1+i*.9,-1.9+j*.75;m.quad((x-.4,.14,z+.2),(x+.4,.14,z+.2),(x+.4,.42,z-.2),(x-.4,.42,z-.2),PV,0xffffff);[m.box(x+a,0,z,.03,.26,.03,GAL,0x9aa1a5,sub=0) for a in(-.3,.3)]
    gudang(m,3.3,1.3,.8,1.1,.5,0,0xe6e9ea,w,.2,.08,1);gardu(m,1.4,2.0,0,2);g.orang((-1.0,1.9),(.0,2.0));g.lampu(2.6,1.2,1.8,.9,3.5)
@unsur
def kebun(g):
    m,w=g.m,g.w;g.tanah((150,118,82))
    for i in range(9):
        for j in range(5):
            x,z=-3.3+i*.55+(j%2)*.25,-2.1+j*.55
            if x>1.2 and z<-.2:continue
            g.s.pohon.append([g.X(x),-.04,g.Z(z),float(g.rg.uniform(.6,.75))*g.k,int(g.rg.choice([6,7])),float(g.rg.uniform(-1,1))])
    g.beton((162,152,132),2.2,.2,3.0,3.6);gudang(m,2.4,-1.1,1.2,2.0,.8,pi/2,0xe9e6da,w,.3,.16,0);tangkim(m,1.3,.3,.34,.6,pita=w);tangkim(m,2.2,.3,.34,.6);cerbong2(m,3.3,.2,2.0,.11);g.asap(3.3,2.1,.2,.4,2)
    for i in range(14):m.box(.9+(i%7)*.14,0,1.1+(i//7)*.16,.11,.09,.11,CAT,0xc4581e,sub=0)
    for x in(-2.4,-.9,1.6):g.pasang('trukt',x,1.6,0,.55,0x3f8f5f)
    g.orang((-1.6,1.3),(.4,1.6));g.lampu(2.2,1.4,1.2,1.,4.)
@unsur
def peternakan(g):
    m,w=g.m,g.w;g.tanah((168,146,110))
    for i in range(4):gudang(m,-2.6+i*1.45,-.5,.95,3.2,.45,0,0xeef0ea,w,.34,.06,1)
    [silo(m,3.3,-1.4+i*.6,.22,.9,0,0xe4e6e5,.35) for i in range(3)];[g.pasang('trukt',-2.2+i*1.5,1.8,0,.55,0xe9e6de) for i in range(3)];g.orang((-1.4,1.6),(.8,1.5),(2.6,1.2));g.lampu(0,1.3,1.6,1.,4.)
@unsur
def menara(g):
    m,w=g.m,g.w;g.beton((168,168,164))
    for x,z,h in((-2.6,-1.2,4.4),(2.8,.6,3.6)):
        m.lattice(x,0,z,.42,.08,h,10,.014,GAL,MERAH);[m.box(x+cos(a)*.14,h-.35,z+sin(a)*.14,.06,.3,.02,CAT,PUTIH,ry=-a,sub=0) for a in(0,2.1,4.2)];m.box(x,h+.02,z,.05,.08,.05,CAT,MERAH,sub=0,g=1.6)
    gudang(m,.2,-.6,1.6,3.0,.75,pi/2,0xe9edf0,w,.1,.06,0)
    for i in range(6):m.box(-1.1+i*.5,.75+.22,-.6,.32,.14,.5,LVR,0xb8bcbf,sub=0);m.box(-1.1+i*.5,.3,.22,.24,.22,.02,CAT,w,sub=0,g=.9)
    kantor(m,-1.9,1.2,1.2,.7,2,0,0xf0ece2);g.parkir(.0,1.7,6);g.orang((-.6,1.2),(1.2,.9));g.lampu(0,1.5,.9,1.1,4.5)
@unsur
def spbu(g):
    m,w=g.m,g.w;g.beton((120,120,122))
    for x in(-1.8,1.0):
        for z in(-.9,.9):m.cyl(x,0,z,.07,.07,.95,10,CAT,0xe4e4de,False,nv=2)
    m.box(-.4,.95,0,3.6,.16,2.6,CAT,0xf4f4f0,bot=True);m.box(-.4,.93,0,3.66,.09,2.66,CAT,w,top=False)
    for x in(-1.1,.3):
        for z in(-.6,.6):m.box(x,0,z,.5,.05,.22,BTN,0xc9c6bd,sub=0);m.box(x,.05,z,.16,.34,.13,CAT,w,sub=0);g.lampu(x,.9,z,.9,2.6)
    for x,z in((-1.75,-.6),(-.35,.6),(.95,-.6),(-2.6,.6)):g.pasang('mobil',x,z,0,.95,[0xf4f2ec,0x2c5f96,0x24282d,MERAH][int(g.rg.integers(0,4))])
    kantor(m,2.7,-.9,1.3,.8,1,0,0xf4f2ec);m.box(2.9,0,1.6,.3,1.3,.12,CAT,w);m.box(2.9,.95,1.67,.24,.24,.01,CAT,PUTIH,sub=0,g=.6);g.pasang('tangki',-2.8,-1.9,0,.82);g.orang((-.9,.2),(.5,-.2),(2.2,-.2),c=w)
@unsur
def toko(g):
    m,w=g.m,g.w;g.beton((150,148,144));gudang(m,0,-1.3,1.6,6.2,.8,pi/2,0xf6f4ee,w,.06,.04,0);m.box(0,.62,-.47,6.2,.2,.05,CAT,w,sub=0,g=.5)
    for i in range(8):m.box(-2.7+i*.78,.05,-.485,.56,.5,.02,GLS,sub=0);m.box(-2.7+i*.78,.55,-.38,.66,.03,.22,CAT,[w,PUTIH][i%2],sub=0)
    g.parkir(-3.1,.6,8);g.parkir(-2.7,1.6,7);g.pasang('trukt',3.0,1.8,pi/2,.6,w);g.orang((-1.8,-.1),(-.4,-.15),(1.0,0),(2.2,-.1),c=w);g.lampu(-1.5,1.2,.6,1.1,4.);g.lampu(1.8,1.2,.6,1.1,4.)
@unsur
def rumah_sakit(g):
    m,w=g.m,g.w;g.beton((178,176,170));kantor(m,-.4,-1.0,3.4,1.3,5,0,0xf6f8f8);kantor(m,2.4,-.6,1.3,1.6,3,0,0xf6f8f8)
    for a,b in((.5,.16),(.16,.5)):m.box(-.4,1.35-(b-.16)/2,-.33,a,b,.04,CAT,MERAH,sub=0,g=.9)
    m.cyl(2.4,1.18,-.6,.55,.55,.04,22,BTN,0x9fa4a6,nv=1);[m.box(2.4+a,1.23,-.6+b,c,.006,d,CAT,PUTIH,sub=0) for a,b,c,d in((-.17,0,.07,.5),(.17,0,.07,.5),(0,0,.3,.07))]
    m.box(-.4,.45,.0,1.4,.06,.7,CAT,w,sub=0);[m.box(-.4+a,0,.3,.06,.45,.06,CAT,PUTIH,sub=0) for a in(-.6,.6)];g.pasang('mobil',-1.6,.8,0,1.0,PUTIH);g.pasang('mobil',.8,.8,0,1.0,PUTIH);g.parkir(-3.0,1.8,9);g.orang((-.6,.5),(-.2,.6),(.3,.4),c=0x3aa6dd);g.lampu(-.4,1.4,.9,1.2,4.6)
@unsur
def perumahan(g):
    w=g.w;g.p.aspal([(g.X(-3.7),g.Z(0)),(g.X(3.7),g.Z(0))],.22*g.k,True,False,0)
    W=[0xf6e6cc,0xf0d2b0,0xe9c49a,0xf4efe2]
    for j,z in enumerate((-1.6,-.65,.75,1.7)):
        for i in range(8):
            x=-3.15+i*.9
            if j==3 and i>5:continue
            g.pasang(['rumah1','rumah2','rumah3'][(i+j)%3],x,z,0 if j in(0,2) else pi,.62,W[(i+j)%4])
    kantor(g.m,2.9,1.8,1.3,.7,2,0,0xf4f2ec);g.m.box(2.9,.8,2.18,1.0,.14,.02,CAT,w,sub=0,g=.6);[g.lampu(x,.8,0,.8,2.8) for x in(-2.4,0,2.4)];g.orang((-1.0,.25),(1.4,-.25),c=w)
@unsur
def gedung_tinggi(g):
    m,w=g.m,g.w;g.beton((172,170,166))
    for x,z,n in((-2.2,-.9,11),(-.1,-1.1,14),(2.1,-.8,9)):
        kantor(m,x,z,1.25,1.1,n,0,0xeef2f4);m.box(x,n*.36+.1,z,1.3,.1,1.16,CAT,w,sub=0,g=.3)
    m.box(0,0,.7,5.6,.42,.9,KCA,0xf4eee6,top=PLS,tcol=0x8fae6a);kolam(m,lingkar(-2.6,1.8,.45,20,1.4),.03,0x4fb8c4);g.parkir(-1.0,1.8,8);g.orang((-1.6,1.4),(.6,1.3),c=w);g.lampu(0,1.4,1.3,1.2,5.)
@unsur
def bank(g):
    m,w=g.m,g.w;g.beton((180,176,166));kantor(m,0,-1.1,2.2,1.4,10,0,0xdfe8ee);m.box(0,3.64,-1.1,2.3,.16,1.5,CAT,w,sub=0,g=.3)
    m.box(0,0,.1,3.4,.08,1.0,BTN,0xe8e4d8,sub=0);[m.cyl(-1.4+i*.47,.08,.45,.07,.07,.75,10,BTN,0xf4f1e8,False,nv=2) for i in range(7)];m.box(0,.83,.1,3.5,.2,1.05,BTN,0xf0ece0);m.box(0,.87,.64,1.6,.12,.02,CAT,w,sub=0,g=.7)
    kantor(m,-2.9,-.4,1.1,1.0,3,0,0xf4f2ec);kantor(m,2.9,-.4,1.1,1.0,3,0,0xf4f2ec);g.parkir(-3.0,1.7,6);g.pasang('mobil',1.2,1.5,0,1.1,0x24282d);g.orang((-.3,.95),(.2,1.0),(1.6,1.0),c=w);g.lampu(0,1.6,1.2,1.3,4.6)
@unsur
def konstruksi(g):
    m,w=g.m,g.w;g.tanah((170,146,112))
    for x0,n in((-2.4,5),(.5,3)):
        for k in range(n):
            m.box(x0,.42*(k+1),-.7,1.8,.07,1.4,BTN,0xb9b6ae)
            for a in(-.8,0,.8):
                for b in(-.6,.6):m.box(x0+a,.42*k+.07*(k>0),-.7+b,.09,.42,.09,BTN,0xa9a69e,sub=0)
        for a in(-.8,0,.8):
            for b in(-.6,.6):m.box(x0+a,.42*n+.07,-.7+b,.03,.3,.03,CAT,0xa9532f,sub=0)
    derek(m,2.9,-1.2,3.6,3.0,pi,KUNING);derek(m,-3.4,.6,2.8,2.4,0,0xe06a1d)
    for i in range(4):
        for j in range(3):m.pipe([(1.0+j*.03,.06+i*.09,.7+j*.12),(2.4,.06+i*.09,.7+j*.12)],.045,8,CAT,0x8c8f93)
    g.pasang('exca',-1.0,1.3,.6,.7,KUNING);g.pasang('trukk',.4,1.8,0,.55,0xf0b41c);g.pasang('dozer',2.8,1.6,2.4,.85);g.orang((-2.0,.5),(-.4,.4),(1.6,.3),(.8,1.4));gudang(m,-2.6,1.8,.7,1.6,.45,pi/2,0xeef0ea,w,.2,.08,0);g.lampu(0,2.0,.8,1.1,4.8)
@unsur
def alat_berat(g):
    g.tanah((176,150,112));m,w=g.m,g.w;gudang(m,-2.2,-1.2,1.8,2.6,.95,pi/2,0xeef0ea,w,.2,.12,3)
    for i in range(4):g.pasang('exca',.2+i*.95,-1.4,pi/2,.75,KUNING)
    for i in range(5):g.pasang('trukk',-2.8+i*1.25,.5,pi/2,.6,0xf0b41c)
    for i in range(4):g.pasang('dozer',-2.6+i*1.2,1.8,pi/2,.9)
    kantor(m,2.9,1.5,1.2,.8,2,0,0xefece2);g.orang((.0,-.4),(1.4,1.2),(-1.2,1.1));g.lampu(0,1.6,.0,1.2,5.)
@unsur
def armada(g):
    m,w=g.m,g.w;g.beton((128,128,128));kantor(m,-2.6,-1.5,1.6,.9,2,0,0xf0ece2);gudang(m,1.4,-1.5,1.5,3.6,.7,pi/2,0xe6e9ea,w,.2,.1,4)
    C=[w,PUTIH,w,0x24405c]
    for j,z in enumerate((0.0,.95,1.9)):
        for i in range(6):g.pasang(['bis','trukt','trukt'][j],-3.0+i*1.15,z,pi/2,.6,C[(i+j)%4])
    g.orang((-.6,-.5),(.6,.5),(2.6,-.5));g.lampu(-1.5,1.4,.5,1.1,4.5);g.lampu(1.8,1.4,.5,1.1,4.5)
@unsur
def jalan_tol(g):
    m,w=g.m,g.w
    for z in(-.75,.75):g.p.aspal([(g.X(-3.8),g.Z(z)),(g.X(3.8),g.Z(z))],.62*g.k,True,True,0)
    for i in range(6):m.box(-.3,0,-1.6+i*.64,.14,.5,.14,CAT,PUTIH,sub=0);m.box(-.05,0,-1.6+i*.64,.3,.04,.1,BTN,0xc9c6bd,sub=0)
    m.box(-.3,.55,0,1.1,.18,3.6,CAT,PUTIH,bot=True);m.box(-.3,.57,0,1.14,.09,3.64,CAT,w,top=False,sub=0,g=.3)
    for i,x in enumerate((-2.8,-1.5,1.0,2.4)):g.pasang('mobil',x,-.75 if i%2 else .75,0,.95,[PUTIH,MERAH,0x24282d,0x2c5f96][i])
    g.pasang('trukt',1.8,-.75,pi,.55,0xe9e6de);kantor(m,2.6,1.9,1.4,.7,2,0,0xf0ece2);g.lampu(-.3,1.0,0,1.2,4.);[g.lampu(x,1.0,0,.8,3.) for x in(-2.8,2.6)]
@unsur
def lahan(g):
    m,w=g.m,g.w;g.tanah((186,150,104));pagar(m,[(-3.6,-2.3),(3.6,-2.3),(3.6,2.3),(-3.6,2.3),(-3.6,-2.3)],.22)
    for i in range(6):
        for j in range(4):x,z=-3.0+i*1.2,-1.7+j*1.1;m.box(x,0,z,.035,.22,.035,KYU,0xd8c7a0,sub=0);m.box(x,.17,z,.05,.06,.05,CAT,MERAH,sub=0)
    m.box(0,.42,2.45,1.3,.55,.05,CAT,0xf0f0ea,sub=0);[m.box(a,0,2.45,.05,.62,.05,GAL,0x9aa1a5,sub=0) for a in(-.5,.5)];g.pasang('dozer',2.0,.6,2.3,.9)

TAMBANG={'batubara':dict(dinding=(110,96,80),dasar=(120,104,84),lapis=[(-.55,.16,(34,32,32)),(-1.5,.20,(34,32,32))],alat=0xf0b41c),
 'nikel':dict(dinding=(168,84,48),dasar=(178,100,58),lapis=[(-1.0,.16,(126,52,32))],alat=0xf2f2ec),
 'emas':dict(dinding=(172,132,86),dasar=(190,164,116),lapis=[(-1.0,.20,(216,180,104))],alat=0xf0b41c),
 'tembaga':dict(dinding=(160,152,134),dasar=(178,170,152),lapis=[(-.9,.18,(128,140,120))],alat=0xf0b41c),
 'batu':dict(dinding=(172,170,164),dasar=(186,182,174),lapis=[],alat=0xf0b41c)}
KAPAL={'tanker':(0x1d2a38,0x9a4a38),'tongkang':(0x5a3a2c,0x6b5a4a),'petikemas':(0x2a3f66,0x7d868c),'curah':(0x6a2a24,0x8a7a6a),'psv':(0xd9702a,0x7d868c)}
ALIAS={'kantor':'kantor_pusat','logistik':'gudang_logistik','properti':'perumahan','apartemen':'gedung_tinggi'}

def kapal(s,x,z,ry,L,B,jenis,rg):
    m=s.m;badan,dek=KAPAL[jenis];m.push(x,0,z,ry);h=B/2;O=[(-L/2,-h*.9),(L*.3,-h),(L*.43,-h*.55),(L/2,0),(L*.43,h*.55),(L*.3,h),(-L/2,h*.9)]
    for i,(a,b) in enumerate(O):
        c,d=O[(i+1)%len(O)]
        for y0,y1,col in((-.02,.14,0x8a2b22),(.14,.44,badan),(.44,.49,PUTIH)):m.quad((c,y0,d),(a,y0,b),(a,y1,b),(c,y1,d),CAT,col)
    for i in range(1,len(O)-1):m.tri((O[0][0],.44,O[0][1]),(O[i+1][0],.44,O[i+1][1]),(O[i][0],.44,O[i][1]),CAT,dek)
    if jenis in('tongkang','curah'):
        for i in range(4):m.cone(-L*.16+i*L*.14,.44,0,h*.7,.34,14,BTU,0x2b2b30 if jenis=='tongkang' else 0xc9a06a,tl=1.6)
    elif jenis=='petikemas':
        for i in range(6):
            for j in(-1,0,1):
                for k in range(int(rg.integers(1,4))):m.box(-L*.2+i*L*.09,.44+k*.16,j*h*.52,L*.08,.15,h*.48,CAT,[0x2f6ea8,0xc8412f,0xe9e6de,0x3f8f5f,0xd9702a][(i+j+k)%5],sub=0)
    else:
        for k in(-.1,.1):m.pipe([(-L*.2,.52,k),(L*.32,.52,k)],.03,6,CAT,0xd9dcdd)
        for i in range(4):a=-L*.16+i*L*.14;m.pipe([(a,.5,-h*.8),(a,.5,h*.8)],.026,6,CAT,0xc9ced1)
    m.box(-L*.38,.44,0,L*.14,.5,B*.8,CAT,PUTIH,sub=0);m.box(-L*.38,.94,0,L*.11,.22,B*.92,KCA,0xffffff,top=CAT,tcol=PUTIH);m.box(-L*.44,1.16,0,.18,.36,.18,CAT,MERAH,sub=0);s.lampu.append([x-sin(ry)*0+cos(ry)*-L*.4,1.0,z-sin(ry)*-L*.4,.8,3.2]);m.pop()

def warna(v,baku):
    if isinstance(v,str) and re.fullmatch(r'#[0-9a-fA-F]{6}',v):return int(v[1:],16)
    return baku

def cek(R):
    K=R.get('kode','')
    if not re.fullmatch(r'[A-Z]{4}',K):sys.exit('resep: "kode" harus 4 huruf kapital')
    U=[dict(jenis=ALIAS.get(u.get('jenis'),u.get('jenis')),warna=u.get('warna')) for u in R.get('unsur',[])]
    salah=[u['jenis'] for u in U if u['jenis'] not in UNSUR]
    if salah:sys.exit('resep: unsur tidak dikenal %s. Pilihan: %s'%(salah,', '.join(sorted(UNSUR))))
    T=R.get('tambang');P=R.get('pelabuhan')
    if T is not None and T not in TAMBANG:sys.exit('resep: "tambang" harus salah satu: '+', '.join(TAMBANG))
    if P is not None and P not in KAPAL:sys.exit('resep: "pelabuhan" harus salah satu: '+', '.join(KAPAL))
    if not U and not T:sys.exit('resep: isi minimal satu unsur atau "tambang"')
    return K,U,T,P

def rakit(R):
    K,U,T,P=cek(R);seed=zlib.crc32(K.encode())%100000;rg=np.random.default_rng(seed)
    s=Situs(K,14,seed%997+1,N=1536,K=161 if T else 2);m=s.m;p=s.p
    cermin=bool(seed&1) and not T and not P  # variasi letak antar emiten
    sx=-1. if cermin else 1.;VX=-1.0*sx
    CX,CZ,RX,RZ=-5.6,-2.6,3.9,3.5
    D=lambda x,z:radial(x,z,CX,CZ,RX,RZ,seed%7*.5,.08);n=7;hb=.34;Q=None
    if T:
        def H(X,Z):
            d=D(X,Z);h=jenjang(d,hb,.40,n,.42);b=1.8*np.exp(-((X+10.2)/2.8)**2-((Z+7.8)/2.6)**2)+1.6*np.exp(-((X+2.0)/3.4)**2-((Z+11.4)/2.0)**2)
            return np.where(h<-.01,h,b*(1+.25*(fbm(X*.7,Z*.7,3)-.5))*ss(.3,1.4,-d))
        s.tinggi(H);R1=[(-1.5,0,-.6)]+spiral(CX,CZ,RX,RZ,0,-n*hb*.86,.42,-1.4,.99,.34,30);s.H,_,Q=jalur(p.X if False else s.gx,s.gz,s.H,R1,.22,.15)
    X,Z=p.X,p.Z;TEPI=9.2
    dasar(s,(164,144,112),(98,116,58),.45)
    if T:
        h,sl=besar(s);d=D(X,Z);c=TAMBANG[T]
        catpit(s,d,h,sl,c['dasar'],c['dinding'],c['lapis'],None,'aerial_ground_rock','rocks_ground_09',.5)
        p.jalantanah([(a[0],a[1]) for a in Q],.22,tuple(min(255,v+28) for v in c['dasar']),4,.9,0,.76)
    JL=[[(-14,3.4),(-5,3.1),(3,3.3),(14,2.9)],[(VX,3.2),(VX-.2*sx,-1),(VX+.1*sx,-6),(VX-.2*sx,-9.8)],[(VX,3.2),(VX+.3*sx,8),(VX,14)]]
    if P:JL[0]=[(-14,3.4),(-5,3.1),(3,3.3),(8.6,3.2)]
    for q in JL:p.aspal(q,.34,True,True,0)
    # petak blok: urutan = kepentingan
    slot=[(4.6,-2.3,1.0),(-5.6,-2.3,1.0),(4.4,6.5,1.0),(-5.6,6.5,1.0),(3.6,-8.4,.74),(-5.4,-8.4,.74)]
    if T:slot.pop(1)
    if P:slot=[(4.4,x[1],x[2]) if x[0]==4.6 else x for x in slot]
    BAKU=[0x2f7fb0,0xd9437a,0xf08a1d,0x3f8f86,0xb84a3a,0x7a6fb0]
    pakai_=[]
    for i,(u,(cx,cz,k)) in enumerate(zip(U,slot)):
        cx*=sx;g=Petak(s,cx,cz,k,warna(u['warna'],BAKU[(i+seed)%len(BAKU)]),rg);m.push(cx,0,cz,0,k);UNSUR[u['jenis']](g);m.pop();pakai_.append((cx,cz,7.8*k,5.2*k))
    if len(U)>len(slot):print('catatan: hanya %d unsur pertama yang dipasang'%len(slot))
    p.tepi((104,116,56))
    if T:
        yd=float(s.H.min());kolam(m,lingkar(CX,CZ,.8,28,1.1),yd+.34,0x3b8a84)
        for a,f,kk in((.9,.62,.5),(2.7,.45,.5),(4.3,.68,.48),(5.5,.32,.46)):x,z=CX+RX*f*cos(a),CZ+RZ*f*sin(a);s.pasang('exca',x,z,a,kk,0xf0b41c)
        for a,f in((1.6,.55),(3.5,.62),(4.9,.5)):x,z=CX+RX*f*cos(a),CZ+RZ*f*sin(a);s.pasang('trukk',x,z,a+1.6,.48,TAMBANG[T]['alat'])
        s.gerak.append(dict(o='trukk',p=drone(Q[::-1],s,.45),n=8,v=.4,k=.46,c=TAMBANG[T]['alat'],w=.10))
    if P:
        pt=np.minimum(X-TEPI,np.minimum(14.2-np.hypot(X,Z),10.6-np.abs(Z+1.6))+(p.n1-.5)*1.1);laut(p,pt,(62,132,140),(16,52,80),False)
        m.box(TEPI,-.3,-1.6,.22,.38,17.0,BTN,0xb6b2a8,sub=2.)
        for z in np.arange(-9.8,6.8,1.0):m.box(TEPI+.14,-.1,z,.08,.14,.24,GRT,0x232426,sub=0)
        m.box(10.3,.05,-2.0,2.2,.1,.6,BTN,0xb9b5aa,sub=1.);m.box(11.3,.05,-1.6,.7,.12,3.4,BTN,0xb9b5aa,sub=1.)
        for x,z in((10.0,-2.0),(11.0,-3.0),(11.0,-1.6),(11.0,-.2)):m.cyl(x,-.6,z,.07,.07,.66,8,BTN,0x8b867a,False,nv=2)
        kapal(s,12.3,-1.5,pi/2,4.6,1.15,P,rg);kapal(s,10.6,4.6,pi/2+.25,2.8,.8,P,rg);derek(m,8.7,-4.6,2.4,2.2,0,KUNING)
    # kendaraan jalan, papan, lampu, kampung, pohon
    x1=8.4 if P else 13.6
    s.gerak+=[dict(o='mobil',p=[[-13.6,.04,3.4],[-5,.04,3.1],[3,.04,3.3],[x1,.04,3.0]],n=6,v=.8,k=.86,c=[0xf4f2ec,0x2f8fd0,0x24282d,MERAH],w=.16),dict(o='lori',p=[[VX,.04,13.6],[VX+.3*sx,.04,8],[VX,.04,3.2],[VX+.1*sx,.04,-6],[VX-.2*sx,.04,-9.6]],n=3,v=.55,k=.8,c=[0x2f6ea8,0xf4f2ec,0xf08a1d],w=.16)]
    PX,PZ=2.0*sx,9.9;papan_nama(s,PX,PZ,0,2.9)
    for x,z in((-8.6,2.4),(-4.4,2.3),(VX+1.0,-3.6),(VX-1.0,1.6),(3.4,2.3),(7.8,2.2),(-6.6,4.2),(5.8,4.2),(-1.9,-9.4)):
        if not(T and D(np.float64(x),np.float64(z))>-.5):s.tiang(x,z,1.0,1.0,4.8)
    jj=jauh_jalan(JL,.9)
    def kena(x,z,tb):
        if any(kt(x,z,a,b,w+tb,d+tb) for a,b,w,d in pakai_):return True
        if P and x>TEPI-.6 and min(14.6-np.hypot(x,z),11.2-abs(z+1.6))>0:return True
        if T and D(np.float64(x),np.float64(z))>-.7:return True
        return kt(x,z,PX,PZ+.4,3.4+tb*.5,2.0)
    kampung(s,48,lambda x,z:jj(x,z) and not kena(x,z,.9),rg)
    jh=jauh_jalan(JL,.6)
    hutan(s,360,lambda x,z:jh(x,z) and not kena(x,z,.2),rg)
    o=s.ekspor(6.2 if T or P else 5.4)
    a=cv2.imread(ROOT+'k_%s.webp'%K);cv2.imwrite(ROOT+'k_%s_k.webp'%K,cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,80])
    return o

if __name__=='__main__':
    if len(sys.argv)!=2 or not re.fullmatch(r'[A-Z]{4}',sys.argv[1]):sys.exit(__doc__)
    K=sys.argv[1];fr=ROOT+'resep/%s.json'%K
    if os.path.exists(os.path.join(DI,'s_%s.py'%K.lower())):print('%s sudah punya model buatan tangan; dilewati'%K);sys.exit(0)
    if not os.path.exists(fr):sys.exit('resep tidak ada: '+fr)
    R=json.load(open(fr,encoding='utf-8'))
    if R.get('kode')!=K:sys.exit('resep: "kode" tidak sama dengan '+K)
    rakit(R)
    print('selesai: data/dunia/k_%s.json, .webp, _k.webp'%K)
