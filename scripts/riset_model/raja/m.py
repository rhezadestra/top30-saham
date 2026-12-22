import json
from statistics import median
FX=18379; UST=5.02; SBN=8.13
# --- tahunan & 9M (US$ juta) dari laporan keuangan BEI
Y={
'2021':dict(rev=98.147,gp=15.421,ga=10.810,fin=2.460,fx=.099,assoc=3.059,barg=0,np=3.397,par=2.252,ocf=-3.463,capex=69.656+.086,divin=2.411,debt=98.675+7.672+.492+.107,cash=37.071,eq=101.785,te=125.117),
'2022':dict(rev=126.686,gp=25.059,ga=12.734,fin=2.706,fx=-2.082,assoc=6.960,barg=0,np=10.839,par=8.822,ocf=11.788,capex=21.462+.442,divin=7.298,debt=1.035+11.767+.489+97.839+.854,cash=30.103,eq=108.609,te=133.056),
'2023':dict(rev=203.746,gp=65.940,ga=17.895,fin=9.704,fx=.318,assoc=7.479,barg=0,np=27.149,par=25.607,ocf=43.644,capex=34.866+.042,divin=9.550,debt=1.946+25.893+.657+106.729+1.067,cash=34.868,eq=129.619,te=154.542),
'2024':dict(rev=254.477,gp=69.250,ga=19.865,fin=10.316,fx=-.332,assoc=6.155,barg=0,np=29.083,par=25.552,ocf=47.838,capex=10.149+1.002+.056,divin=7.438,debt=1.667+21.687+1.260+88.955+1.572,cash=44.351,eq=145.147,te=171.863,da=13.678954+3.365057+1.214798+.799383),
'2025':dict(rev=266.667,gp=72.157,ga=25.312,fin=10.071,fx=-2.220,assoc=19.748,barg=10.00565,np=35.020,par=27.240,ocf=52.814,capex=44.573+1.318+.061,divin=6.363,debt=7.479+34.826+.868+.611+108.207+.957+.602,cash=90.868,eq=213.122,te=255.937,da=14.252427+3.064277+1.92387+.838604),
'9M25':dict(rev=196.049,gp=56.290,ga=16.135,fin=7.490,fx=-2.171,assoc=4.017,barg=0,np=24.100,par=17.753,ocf=30.764,capex=32.996+.544+.052,divin=6.363,da=10.589281+2.165035+1.396334+.639242+.032194+.078204),
'9M26':dict(rev=203.857,gp=71.206,ga=22.273,fin=13.884,fx=3.692,assoc=18.568,barg=3.910979,np=43.808,par=31.077,ocf=12.350,capex=18.048+.428,divin=22.273,debt=64.354206+41.929933+.290504+.307248+170.452243+.916358+.526714+16.485309+27.497627,cash=92.662526,eq=227.247,te=278.203,da=10.406215+2.21057+1.569582+.62845+.026851+.066824)}
for k,d in Y.items():
    d['ebit']=d['gp']-d['ga'];d['core']=d['np']-d['fx']-d['barg'];d['fcf']=d['ocf']-d['capex']
    d['gm']=d['gp']/d['rev']*100
    if 'da' in d:d['ebitda']=d['ebit']+d['da']
T={k:Y['2025'][k]+Y['9M26'][k]-Y['9M25'][k] for k in('rev','gp','ga','fin','fx','assoc','barg','np','par','ocf','capex','divin','da','ebit','ebitda','core','fcf')}
Y['TTM']=T
# laba inti induk: porsi keuntungan akuisisi milik induk (Hafar 100% langsung; SMSD 35,02%)
bp=10.00565+3.910979*.3502
T['parcore']=T['par']-bp; T['parcore2']=T['parcore']-T['fx']
Y['2025']['parcore']=27.240-10.00565; Y['9M26']['parcore']=31.077-3.910979*.3502
# kuartalan
Q=['Q4 24','Q1 25','Q2 25','Q3 25','Q4 25','Q1 26','Q2 26','Q3 26']
def dec(q1,h1,m9,fy=None): 
    r=[q1,h1-q1,m9-h1]; 
    return r+([fy-m9] if fy is not None else [])
def ser(a24_9,a24,q25,q26): return [a24-a24_9]+dec(*q25)+dec(*q26)
QT={'rev':ser(189.660195,254.476931,(66.08893,127.635693,196.048891,266.667002),(55.260642,131.185121,203.857206)),
'gp':ser(51.41552,69.25005,(18.747407,37.657877,56.289772,72.156932),(19.926233,47.207392,71.205941)),
'np':ser(22.133888,29.08251,(9.215513,15.366697,24.099963,35.019745),(10.52673,28.887279,43.808186)),
'par':ser(19.368465,25.552112,(6.727648,11.354744,17.75288,27.240089),(8.638129,22.754966,31.077313)),
'ocf':ser(39.189297,47.83797,(11.574858,19.461014,30.763531,52.814101),(7.785704,21.832782,12.350362)),
'fx':ser(.354734,-.331908,(-1.372682,-.993662,-2.171139,-2.220348),(.287564,2.955228,3.691788))}
bar=[0,0,0,0,10.00565,0,3.910979,0]
QT['core']=[n-f-b for n,f,b in zip(QT['np'],QT['fx'],bar)]
# --- pasar 22 Des 2026
PX=462;SH=21.0616990;mc=PX*SH/FX*1000 # US$ juta
RPX=3600;RSH=2.7150538;rmc=RPX*RSH/FX*1000
own=.6868
rt=dict(par=15.26475+25.087254-11.766263, core=0)
rt['core']=rt['par']-3.910979*.3502/own- (1.960944+.441279-.613625)*1  # laba kurs RATU dianggap penuh milik induk RATU
stub=mc-rmc*own
# laba non-RATU TTM
nr=(27.240089-15.26475*own)+(31.077313-25.087254*own)-(17.75288-11.766263*own); nrc=nr-10.00565; nrc2=nrc-(T['fx']-(1.960944+.441279-.613625)*own)
E=dict(mc=mc,rmc=rmc,stake=rmc*own,stub=stub,nr=nr,nrc=nrc,nrc2=nrc2)
nd=Y['9M26']['debt']-Y['9M26']['cash'];ndr=nd-18.06045
nci=50.956
EV=mc+ndr+nci-166.341  # EV kegiatan sendiri: dikurangi investasi asosiasi (nilai buku)
R=dict(pe=mc/T['par'],pecore=mc/T['parcore'],pecore2=mc/T['parcore2'],pb=mc/227.247,nd=nd,ndr=ndr,lev=ndr/T['ebitda'],levsimple=nd/T['ebitda'],icov=T['ebitda']/T['fin'],evebitda=(mc+ndr+nci-166.341)/T['ebitda'],evfull=(mc+ndr+nci)/(T['ebitda']+T['assoc']-T['barg']),roe=T['par']/((227.247+202.732)/2)*100,roecore=T['parcore']/((227.247+202.732)/2)*100,cashconv=(T['ocf']+T['divin'])/T['np'])
# riwayat valuasi
L4={'22Q1':(14349,103.761,2.252268+1.976194-.617463,185),'22Q2':(14848,104.583,2.252268+2.812207-.261172,350),'22Q3':(15247,104.381,2.252268+4.595524-.105746,1040),'22Q4':(15731,108.609,8.821573,1045),
'23Q2':(15026,115.807,8.821573+11.746012-2.812207,970),'23Q3':(15526,123.086,8.821573+18.97769-4.595524,985),'23Q4':(15416,129.619,25.606534,1410),'24Q2':(16421,133.945,25.606534+14.295191-11.746013,1155),'24Q4':(16162,145.147,25.552112,2720),
'25Q1':(16588,195.361,25.552112+6.727648-7.202577,1970),'25Q2':(16233,184.967,25.552112+11.354744-14.295191,2410),'25Q3':(16680,202.732,25.552112+17.75288-19.368465,3170),'25Q4':(16782,213.122,27.240089,6100),
'26Q1':(16993,215.027,27.240089+8.638129-6.727648,3630),'26Q2':(17856,218.986,27.240089+22.754966-11.354744,3600),'26Q3':(17998,227.247,27.240089+31.077313-17.75288,665*5)}
H={k:(p*4.2270825/fx*1000/e, p*4.2270825/fx*1000/b) for k,(fx,b,e,p) in L4.items()}
pes=[v[0] for v in H.values()];pbs=[v[1] for v in H.values()]
R.update(pemed=median(pes),pbmed=median(pbs),pe_q=sorted(pes),pb_q=sorted(pbs))
# pembanding, harga BEI 22 Des 2026, TTM Sep 2026
def peer(px,sh,par,eq,rev,ebit,debt,cash,cur,ebt=None):
    m=px*sh/(FX if cur=='usd' else 1); m=m*1000 if cur=='usd' else px*sh # usd juta | rp miliar
    return dict(mc=m,rp=px*sh/1000,pe=m/par,pb=m/eq,nm=par/rev*100,g=None,roe=par/eq*100)
P={'PGAS':peer(1590,24.241508196,215.364799+292.950759-237.89251,2847.207,3975.918+3019.217-2922.901,0,0,0,'usd'),
'AKRA':peer(1175,20.0734746,2472.616+2211.203-1650.140,12738.936,46018.468+46531.376-32395.710,0,0,0,'idr'),
'ELSA':peer(590,7.2985,718.406+681.549-526.560,5666.394,14498.139+12131.372-10477.387,0,0,0,'idr'),
'RATU':peer(3600,2.7150538,rt['par'],67.176,49.313956+40.306158-37.611591,0,0,0,'usd'),
'RAJA':peer(462,21.061699,T['par'],227.247,T['rev'],0,0,0,'usd')}
P['PGAS']['g']=(3019.217/2922.901-1)*100;P['AKRA']['g']=(46531.376/32395.710-1)*100;P['ELSA']['g']=(12131.372/10477.387-1)*100;P['RATU']['g']=(40.306/37.612-1)*100;P['RAJA']['g']=(203.857/196.049-1)*100
if __name__=='__main__':
    for k,d in Y.items(): print(k,{a:round(b,2) for a,b in d.items()})
    for k,v in QT.items(): print(k,[round(x,2) for x in v])
    print({k:round(v,2) for k,v in E.items()},rt);print({k:(round(v,2) if not isinstance(v,list) else [round(x,1) for x in v]) for k,v in R.items()})
    print({k:(round(a,1),round(b,2)) for k,(a,b) in H.items()})
    for k,d in P.items(): print(k,{a:round(b,2) for a,b in d.items()})
