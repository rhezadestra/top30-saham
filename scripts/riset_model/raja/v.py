from m import *
K=FX/21061.699  # Rp per saham untuk tiap US$1 juta
ps=lambda u:u*K
lift=49.313956+40.306158-37.611591
hc=359.0/3*4
own_=.6868; hown=.20*.3502
d_mig=lift*.1*.6*own_; d_hc=hc*.1*.6*hown
par_share=T['parcore2']/T['core']
d_dist=(107.12-77.90)/3*4*.1*.78*par_share
d_int=322.76*.01*.78*par_share
wk=(17998/16782-1)*100; fxs=3.692/wk*10
L={'pes':T['parcore2']-d_mig-d_hc,'dasar':T['parcore'],'opt':(Y['9M26']['parcore']-3.692*par_share)/.75}
M={'pes':10,'dasar':15,'opt':P['RATU']['pe']}
A={k:ps(L[k]*M[k]) for k in L}
S={'pes':ps(rt['par']*12*own_+nrc*P['ELSA']['pe']),'dasar':ps(E['stake']+nrc*P['PGAS']['pe']),'opt':ps(E['stake']*1.2+nrc*15)}
B={k:(A[k]+S[k])/2 for k in A}
def pv(g,ke,n=10,pay=.5,gt=.03,pt=.75,e0=T['parcore']):
    v=0;e=e0
    for t in range(1,n+1):
        e*=1+g; v+=e*pay/(1+ke)**t
    return v+e*(1+gt)*pt/(ke-gt)/(1+ke)**n
def imp(ke,mc_=mc,**k):
    lo,hi=-.3,.6
    for _ in range(80):
        m_=(lo+hi)/2
        if pv(m_,ke,**k)<mc_: lo=m_
        else: hi=m_
    return m_*100
if __name__=='__main__':
    print('K',K,'lift',lift,'hcml',hc,'share',par_share,'wk',wk)
    print({k:round(v,2) for k,v in dict(mig=d_mig,hc=d_hc,dist=d_dist,bunga=d_int,fx=fxs,fxpar=fxs*par_share).items()})
    for k,v in dict(mig=d_mig,hc=d_hc,dist=d_dist,bunga=d_int).items(): print(k,'Rp',round(ps(v*15),1), 'persen',round(v/T['parcore']*100,1))
    print('laba',L);print('mult',M);print('PE',A);print('SOTP',S);print('avg',B,{k:round((v/462-1)*100) for k,v in B.items()})
    for ke in(.11,.12,.13): print(ke,round(imp(ke),1),'dari laba utama',round(imp(ke,e0=T['par']),1))
    print('sisa PE',stub/nrc,'per saham RATU',ps(E['stake']),'stub',ps(stub),'10% RATU',ps(E['stake']*.1), 'pt',E['stake']/mc)
    print('kurs 10%', ps(L['dasar']*15)*.1, 'PE1x',ps(L['dasar']))
    print('EPS inti Rp',ps(T['parcore']),'EPS',ps(T['par']),'BVPS',ps(227.247))
    q3=13.883746-7.3738; print('bunga Q3 setahun',q3*4,T['ebitda']/(q3*4))
    ebq=(Y['9M26']['ebitda']);print('cagr',((266.667/98.147)**.25-1)*100,'dist margin',(107.12-77.9)/107.12, (106.40-80.95)/106.40)
    rm=rt['par']-3.910979*.3502/own_;print('RATU core',rm,rmc/rm)
