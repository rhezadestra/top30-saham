from tutupan import *
t0=time.time();D=np.load('pohon.npz');sawah=np.load('sawah.npy');desa=np.load('desa.npy')
H_=up(h);SLP=up(sl);S_=up(s0);DR=up(dr,1);CD=up(cd,1);DJ=up(dj,1);SW_=up(sawah,1);DE=up(desa,1);GU=np.hypot(XX-30,ZZ+142)
cur=cv2.GaussianBlur(h,(0,0),5)-h;CU=up(cur) # positif = cekungan
A=lambda k:k[...,None].astype('f4')
def lap(o,c,k):return o*(1-A(k))+c*A(k)
n1=nup(.035,11);n2=nup(.13,5);n3=nup(.5,3,3);n4=nup(1.6,9,3)
# padang rumput dan semak dataran rendah
gr=tint(tex2('aerial_grass_rock',26,.1),srgb(96,104,52),.85);g2_=tint(tex2('grass_ground',9,.4),srgb(118,116,66),.8);g3=tint(tex2('sparse_grass',12,.7),srgb(74,84,38),.8)
o=lap(gr,g2_,ss(.47,.62,n2)*.8);o=lap(o,g3,ss(.50,.62,n1)*.75);del gr,g2_,g3
o=lap(o,tint(tex2('dirt_aerial_03',22,.2),srgb(138,116,84),.8),ss(.60,.72,n2*.5+n3*.5)*.45)
print('rumput',round(time.time()-t0,1))
# lantai hutan
fo=tint(tex2('brown_mud_leaves_01',11,.6),srgb(50,52,28),.9);hv=np.clip(ss(5,11,H_)+0,0,1)
# tebing dan batu gunung api
rk=tint(tex2('aerial_rocks_02',30,.3),srgb(112,103,88),1.,.07);rk2=tint(tex2('aerial_rocks_04',22,.8),srgb(88,83,70),1.,.07);rock=lap(rk,rk2,ss(.42,.6,n2));del rk,rk2
band=.5+.5*np.sin(H_*2.4+n2*7);rock*=A(.80+.28*band+.35*(n3-.5));rock=lap(rock,tint(tex2('aerial_ground_rock',18,.5),srgb(124,104,80),.9,.08),ss(.55,.68,n1)*.5)
tree=np.zeros_like(H_)
kr=ss(1.25,1.85,SLP+(n3-.5)*.8+(n2-.5)*.6)
o=lap(o,fo*A(.8+.4*n3),hv*.92);lum=ss(.40,.62,n2*.45+n3*.35+n4*.20)*ss(3.0,1.5,SLP);rock=lap(rock,tint(tex2('sparse_grass',12,.7),srgb(72,80,40),.95,.12)*A(.75+.5*n3),lum*.80);o=lap(o,rock,kr);print('batu',round(time.time()-t0,1))
# puncak gunung api: abu, kerikil, alur
bt=29+7*(nup(.08,3,3)-.5)*2;ash=lap(tint(tex2('gravel_stones',10,.2),srgb(98,90,84),.9),tint(tex2('terrain_red_01',14,.5),srgb(112,86,70),.9),ss(.46,.60,nup(.09,14)));an=np.arctan2(ZZ+142,XX-30);alur=fbm(np.cos(an)*9+3,np.sin(an)*9+GU*.03,4);ash*=A(.72+.75*(alur-.28)+.25*(n3-.5));kg=ss(-4,5,H_-bt-(alur-.5)*16)*(GU<60);o=lap(o,ash,kg);o=lap(o,tint(tex2('sand_01',9),srgb(150,140,112),.8),ss(6.2,4.2,GU)*.55)
o=lap(o,o*A(np.full_like(H_,.62)),ss(4.6,2.0,GU)*.8);del ash
# cekungan lembap lebih gelap, punggungan lebih terang
o*=A(np.clip(1-CU*.16,.72,1.22));print('gunung',round(time.time()-t0,1))
# sawah: petak tak beraturan mengikuti kontur
def petak(q=.62):
    # petak mengikuti kontur; pematang tipis, warna padi berbeda umur
    u=XX*.90+ZZ*.44+2.0*(nup(.05,21)-.5)*4;v=-XX*.44+ZZ*.90+H_*1.6+1.8*(nup(.06,41)-.5)*4;b=np.floor(v/q);fv=v/q-b;sh=h2(b,b*0+3)*7;w=.70+1.1*h2(b,b*0+9);a=np.floor(u/w+sh);fu=u/w+sh-a;return h2(a*1.37+b*3.1,b*.7+a),np.minimum(np.minimum(fu,1-fu)*w,np.minimum(fv,1-fv)*q),v
pid,tep,vv=petak();C=np.array([srgb(92,110,54),srgb(86,106,52),srgb(100,116,58),srgb(116,122,68),srgb(122,114,80),srgb(82,100,54),srgb(96,114,56),srgb(74,86,72)],'f4');gug=ss(.40,.62,nup(.045,77));cl=C[(pid*8).astype('i4')%8];cl=lap(cl,np.broadcast_to(np.array(srgb(140,132,86),'f4'),cl.shape),(gug*.7)*(pid>.30));cl=lap(cl,np.broadcast_to(np.array(srgb(106,92,66),'f4'),cl.shape),ss(.60,.66,nup(.07,53))*(pid<.5)*.8);bar=.94+.08*np.sin(vv*2*np.pi/.17)*(h2(np.floor(pid*97),pid*0)>.4);sw=cl*A((.78+.40*n3+.22*(n4-.5))*bar);sw=lap(sw,np.array(srgb(84,88,52),'f4')*A(.75+.5*n4),ss(.070,.025,tep)*.75);o=lap(o,sw,SW_*.94);del cl,sw,bar
print('sawah',round(time.time()-t0,1))
# desa: tanah halaman
o=lap(o,tint(tex2('dirt_aerial_03',12,.3),srgb(150,128,98),.8),DE*(.30+.6*ss(.44,.58,n3)))
# pantai: pasir kering, basah, garis sampah laut
pb=1.0+.75*(nup(.06,1,3)-.35);pas=lap(tint(tex2('aerial_beach_01',7,.1),srgb(214,198,164),.85),tint(tex2('sand_01',10,.4),srgb(204,186,148),.8),ss(.45,.6,n2)*.6);pas*=A(.90+.22*(n3-.5)+.10*(n4-.5));kp=ss(pb+.35,pb-.15,H_+(n3-.5)*.45)*ss(1.0,.6,SLP);kp=np.where((S_<20)|(DR<9)|(H_<.4),kp,0)
bas=1-.40*ss(.55,.12,H_);o=lap(o,pas*A(bas),kp);o=lap(o,o*.62,ss(.05,.0,np.abs(H_-.62-.18*(n2-.5)))*ss(.4,.6,n4)*kp*.7)
# tepi sungai: lumpur dan kerikil
o=lap(o,tint(tex2('brown_mud_02',9,.2),srgb(104,92,68),.8),ss(1.0,.1,H_)*ss(9,4,DR)*.75);print('pantai',round(time.time()-t0,1))
# dasar laut: pasir terang, karang, padang lamun
ks=ss(.06,-.12,H_);kar=nup(.24,17);bar_=nup(.75,23,3);kd=ss(-.7,-1.5,H_)*ss(-9,-4,H_);dl=tint(tex2('aerial_beach_02',14,.3),srgb(206,198,160),.9)*A(.9+.25*(n2-.5));rf=np.array(srgb(96,92,62),'f4')*A(.55+.9*bar_);rf=lap(rf,np.array(srgb(62,78,52),'f4')*A(.6+.8*bar_),ss(.5,.62,n2));dl=lap(dl,rf,ss(.50,.60,kar*.7+bar_*.3)*kd*.9);dl=lap(dl,np.array(srgb(120,104,74),'f4')*A(.8+.4*n2),ss(7,3,DR)*ss(-60,40,ZZ)*ss(64,48,ZZ+(n2-.5)*14)*.8);o=lap(o,dl,ks);del dl,rf
# jalan tanah pada semua jalur (aspal digambar aplikasi bila jalannya dipakai)
tn=tint(tex2('dirt',7,.5),srgb(160,136,102),.9)*A(.85+.3*n4);jr=np.maximum(ss(.62,.40,DJ+(n4-.5)*.22)*(1-.62*ss(.16,.05,DJ)),0);o=lap(o,o*.86+np.array(srgb(96,98,58),'f4')*.14,ss(1.9,1.0,DJ+(n3-.5)*1.2)*(H_>.5)*(CD>.2)*.8);o=lap(o,tn,jr*(H_>.5)*(CD>.2)*.88);del tn
o=lap(o,tint(tex2('dirt_aerial_03',12,.9),srgb(142,128,104),.8),ss(1.6,.2,CD+(n3-.5)*1.2)*.8)
print('jalan',round(time.time()-t0,1))
# naungan pohon: gelap lembut di bawah tajuk, tergeser ke arah bayangan
q=2;sh=np.zeros((Hh//q+1,W//q+1),'f4');P=D['P'];J=D['J'];px=PX/q
gb=[cv2.getGaussianKernel(2*r+1,r*.42)@cv2.getGaussianKernel(2*r+1,r*.42).T for r in range(1,24)];gb=[(b/b.max()).astype('f4') for b in gb]
for (x,z,t),j in zip(P,J):
    r=int(round(t*(.62 if j<6 else .34)*px));r=max(1,min(23,r));cx=int((x+t*.10-MX)*px);cz=int((z-t*.04-MZ)*px);a0,b0=cz-r,cx-r
    if a0<0 or b0<0 or cz+r+1>sh.shape[0] or cx+r+1>sh.shape[1]:continue
    k=gb[r-1]*(.62 if j<6 else .34);v=sh[a0:cz+r+1,b0:cx+r+1];np.subtract(1,(1-v)*(1-k),out=v)
sh=cv2.resize(sh,(W,Hh),interpolation=cv2.INTER_LINEAR);o=lap(o,fo*.75,np.clip(sh*1.1,0,1)*ss(.7,1.6,H_)*.8);o*=A(1-.40*sh)
# keterbukaan langit dari bentuk medan
try:ao=np.load('ao.npy');o*=A(np.clip(up(ao)**.75,.35,1.04))
except FileNotFoundError:print('tanpa ao')
o=np.clip(o,0,1);im=(np.power(o,1/2.2)*255+.5).astype('u1');np.save('warna.npy',im);cv2.imwrite('/tmp/w.png',im[...,::-1]);cv2.imwrite('/tmp/w1.jpg',cv2.resize(im,(1700,1350),interpolation=cv2.INTER_AREA)[...,::-1],[1,88]);print('selesai',im.shape,round(time.time()-t0,1))
