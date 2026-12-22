import json,sys,datetime
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))
from v import *
def f(x,d=1,s=False):
    t=f"{abs(x):,.{d}f}".replace(',','_').replace('.',',').replace('_','.')
    neg=x<0 and float(f"{x:.{d}f}")!=0
    return ('\u2212' if neg else '+' if s else '')+t
us=lambda x,d=1:('\u2212' if x<0 else '')+'US$'+f(abs(x),d)+' jt'
rd=lambda x,d=1:round(x,d)
now=datetime.datetime.utcnow()+datetime.timedelta(hours=7)
RID=sys.argv[1] if len(sys.argv)>1 else now.strftime('RAJA-%Y%m%d-%H%M')
AT=f"{RID[5:9]}-{RID[9:11]}-{RID[11:13]}T{RID[14:16]}:{RID[16:18]}:00+07:00"
B0='https://www.idx.co.id/Portals/0/StaticData/ListedCompanies/Corporate_Actions/New_Info_JSX/Jenis_Informasi/01_Laporan_Keuangan/02_Soft_Copy_Laporan_Keuangan//Laporan%20Keuangan%20Tahun%20'
old={x['n']:x for x in json.load(open(ROOT+'/data/riset/RAJA-20261221-1237.json'))['sumber']}
def O(n): x=old[n]; return (x['judul'],x['media'],x['tanggal'],x['url'])
SRC=[('Laporan keuangan konsolidasian RAJA 30 September 2026','Bursa Efek Indonesia','2026-10-30',B0+'2026/TW3/RAJA/LK%20Konsolidasian%20RAJA%2030%20September%202026.pdf'),
('Laporan keuangan audit RAJA 31 Desember 2025','Bursa Efek Indonesia','2026-03-31',B0+'2025/Audit/RAJA/RAJA%20-%20FS%20Report%20Des%202025.pdf'),
('Laporan keuangan audit RAJA 31 Desember 2024','Bursa Efek Indonesia','2025-03-07',B0+'2024/Audit/RAJA/LK%20Q4%202024%20RAJA.pdf'),
('Laporan keuangan audit RAJA 31 Desember 2023','Bursa Efek Indonesia','2024-03-26',B0+'2023/Audit/RAJA/LK%20Q4%202023.pdf'),
('Laporan keuangan audit RAJA 31 Desember 2022','Bursa Efek Indonesia','2023-04-13',B0+'2022/Audit/RAJA/Report%20RAJA%20Konsol%202022%20-Final.pdf'),
('Laporan keuangan konsolidasian RATU 30 September 2026','Bursa Efek Indonesia','2026-10-27',B0+'2026/TW3/RATU/LK%20Konsolidasian%20Interim%20RATU%2030%20September%202026.pdf'),
('Laporan keuangan PGAS 30 September 2026','Bursa Efek Indonesia','2026-10-29',B0+'2026/TW3/PGAS/FS%2030%20Sep%202026.pdf'),
('Laporan keuangan AKRA 30 September 2026','Bursa Efek Indonesia','2026-10-23',B0+'2026/TW3/AKRA/PT%20AKR%20Corporindo%20Tbk.%2030%20Sep%202026_release.pdf'),
('Laporan keuangan ELSA 30 September 2026','Bursa Efek Indonesia','2026-10-27',B0+'2026/TW3/ELSA/Elnusa%20tbk_billingual_30%20Sep%2026_released.pdf'),
('Ringkasan saham: harga penutupan 22 Desember 2026 dan akhir kuartal 2022–2026','Bursa Efek Indonesia','2026-12-22','https://www.idx.co.id/id/data-pasar/ringkasan-perdagangan/ringkasan-saham/'),
('Kurs USD/IDR 21 Desember 2026','Trading Economics','2026-12-21','https://tradingeconomics.com/indonesia/currency'),
('Imbal hasil obligasi pemerintah AS 10 tahun, 21 Desember 2026','Trading Economics','2026-12-21','https://tradingeconomics.com/united-states/government-bond-yield'),
('Rukun Raharja (RAJA) raih peringkat idA+ dengan prospek stabil','IDX Channel','2026-11','https://www.idxchannel.com/market-news/rukun-raharja-raja-raih-peringkat-ida-dengan-prospek-stabil'),
O(22),O(42),O(43),O(32),O(44),O(35),O(8),O(16),O(37),O(20),O(29),O(30),O(25),O(26),O(28),O(34),O(36),
('Obligasi Berkelanjutan I RAJA Tahap I Tahun 2026 (RAJA01ACN1)','KSEI','2026-11','https://web.ksei.co.id/services/registered-securities/corporate-bonds/lc/RAJA01ACN1?setLocale=en-US')]
# nomor: 1 9M26 2 FY25 3 FY24 4 FY23 5 FY22 6 RATU 7 PGAS 8 AKRA 9 ELSA 10 harga 11 kurs 12 UST 13 Pefindo Nov 14 crossing 15 Exxon 16 Madura 17 MSCI 18 PP RATU 19 Kapalindo 20 Pefindo Jul 21 RUPST 22 capex 23 beli direksi 24 SBM Mar 25 SBM Mei 26 jual Jul25 27 beli Jul25 28 jual Des25 29 puncak harga 30 PT LNG 31 KSEI
HR={k:int(round(v,-1)) for k,v in B.items()} # 220/390/560
pc=lambda v:f((v/462-1)*100,0,True)+'%'
yy=['2021','2022','2023','2024','2025']
row=lambda n,k,d=1:f"| {n} | "+' | '.join(f(Y[y][k],d) for y in yy)+f" | {f(T[k],d)} |"
gm=lambda y:Y[y]['gp']/Y[y]['rev']*100
roe={'2022':8.82157/((101.785+108.609)/2)*100,'2023':25.6065/((108.609+129.619)/2)*100,'2024':25.5521/((129.619+145.147)/2)*100,'2025':27.24/((145.147+213.122)/2)*100}
ebq=T['ebitda'];mg=ebq/T['rev']*100
Qn=QT;tb=lambda n,k,d=1:f"| {n} | "+' | '.join(f(x,d) for x in QT[k])+" |"
qgm=[g/r*100 for g,r in zip(QT['gp'],QT['rev'])]
pr=lambda x:f(x,1)+'x'
pes_=sorted(pes);pbs_=sorted(pbs)
def qt(L,q):
    k=(len(L)-1)*q;i=int(k);return L[i]+(L[min(i+1,len(L)-1)]-L[i])*(k-i)
pq=[qt(pes_,.25),qt(pes_,.5),qt(pes_,.75)];bq=[qt(pbs_,.25),qt(pbs_,.5),qt(pbs_,.75)]
sR=lambda v:f(ps(v*15),0)
P1=P; N=NEWL='\n'
md={}
md['laporan']=f"""### Jawaban singkat

Laba RAJA memang naik, tetapi harga Rp462 (22 Des 2026) [10] sudah menghitung sebagian besar kenaikan itu. Hitungan laporan ini memberi kisaran **Rp{HR['pes']}–Rp{HR['opt']} per saham, dengan skenario dasar Rp{HR['dasar']}**. Angka ini hasil asumsi yang ditulis terbuka di bagian 3, bukan target harga dan bukan ajakan membeli atau menjual.

| Skenario (12 bulan) | Nilai per saham | Dibanding Rp462 | Yang harus terjadi |
|---|---|---|---|
| Pesimis | Asumsi: Rp{HR['pes']} | {pc(HR['pes'])} | Harga migas turun 10%, laba kurs hilang, pasar hanya membayar 10x laba |
| Dasar | Asumsi: Rp{HR['dasar']} | {pc(HR['dasar'])} | Laba inti 12 bulan terakhir bertahan, pasar membayar 15x laba |
| Optimis | Asumsi: Rp{HR['opt']} | {pc(HR['opt'])} | Laju laba 9 bulan 2026 bertahan setahun penuh, pasar membayar setara RATU |

### Tiga alasan mendukung

- **Laba inti naik.** Tanpa laba kurs dan keuntungan akuisisi, laba 9 bulan 2026 naik {f((36.205/26.271-1)*100,0)}% ke US$36,2 jt [1].
- **Aset hulu sudah menghasilkan kas.** Blok Madura (HCML) dan Cepu (PJUC) membayar dividen US$22,3 jt dalam 9 bulan [1].
- **Laporan keuangan bersih dari catatan auditor.** Opini 2025 wajar tanpa pengecualian [2], peringkat utang idA+ stabil [13].

### Tiga alasan berhati-hati

- **Kas kuartal III negatif.** Arus kas operasi −US$9,5 jt, pertama kali dalam delapan kuartal [1].
- **Utang berlipat dua** menjadi US$322,8 jt dalam 9 bulan [1][2]. Bunga kuartal III saja US$6,5 jt, lebih dari dua kali kuartal III 2025.
- **Sebagian laba bukan milik pemegang saham RAJA.** Dari tiap US$1 laba HCML yang dicatat, hak pemegang saham RAJA sekitar US$0,35.

### Bisnis dalam satu gambar

RAJA menjual dan mengalirkan gas ke industri, menyewakan pipa dan kompresor, dan memegang 68,68% PT Raharja Energi Cepu Tbk (RATU), pemilik hak di Blok Jabung, Cepu, dan Madura [1]. Pada harga pasar, saham RATU itu saja bernilai {f(E['stake']/mc*100,0)}% dari seluruh harga RAJA (hitungan bagian 3).

Keunggulannya sedang: kontraknya panjang (pasokan gas Medco sampai 2033, pipa minyak Rokan sampai 2041, Jabung sampai 2043) [1], tetapi pelanggannya sedikit dan blok migasnya dioperasikan pihak lain."""
md['kinerja']=f"""### Lima tahun terakhir

Angka dalam US$ juta dari laporan keuangan resmi di BEI [1][2][3][4][5]. "12 bln" adalah 12 bulan sampai September 2026.

| US$ juta | 2021 | 2022 | 2023 | 2024 | 2025 | 12 bln |
|---|---|---|---|---|---|---|
{row('Pendapatan','rev')}
| Margin kotor | {' | '.join(f(gm(y))+'%' for y in yy)} | {f(T['gp']/T['rev']*100)}% |
{row('Laba bersih total','np')}
{row('Laba inti','core')}
{row('Laba milik pemegang saham RAJA','par')}
{row('Arus kas operasi','ocf')}
{row('Belanja modal','capex')}
{row('Arus kas bebas','fcf')}
| Utang berbunga | {' | '.join(f(Y[y]['debt']) for y in yy)} | {f(Y['9M26']['debt'])} |
| ROE | – | {' | '.join(f(roe[y])+'%' for y in yy[1:])} | {f(R['roe'])}% |

**Laba inti** adalah laba bersih dikurangi laba kurs dan keuntungan akuisisi (hitungan penulis). **Arus kas bebas** adalah arus kas operasi dikurangi belanja modal, sebelum akuisisi. **ROE** adalah laba dibagi rata-rata modal pemegang saham.

- Pendapatan tumbuh rata-rata {f(((266.667/98.147)**.25-1)*100,0)}% per tahun (2021–2025), tetapi laba milik pemegang saham RAJA praktis datar sejak 2023: US$25,6 jt, US$25,6 jt, lalu US$27,2 jt.
- Laba 2025 terbantu keuntungan akuisisi US$10,0 jt dari pembelian 49% perusahaan Hafar [2]. Tanpa itu, laba milik pemegang saham RAJA tahun 2025 hanya sekitar US${f(Y['2025']['parcore'])} jt.
- Lonjakan yang nyata baru terjadi pada 2026, saat HCML mulai dicatat.

### Delapan kuartal terakhir

| US$ juta | {' | '.join(Q)} |
|{'---|'*9}
{tb('Pendapatan','rev')}
| Margin kotor | {' | '.join(f(x)+'%' for x in qgm)} |
{tb('Laba inti','core')}
{tb('Laba milik pemegang saham RAJA','par')}
{tb('Arus kas operasi','ocf')}

- **Kuartal IV 2025 lemah.** Laba inti hanya US${f(QT['core'][4])} jt; laba yang dilaporkan tertolong keuntungan akuisisi.
- **Kuartal III 2026 campuran.** Laba inti tertinggi (US${f(QT['core'][7])} jt), tetapi porsi pemegang saham RAJA turun dan kasnya negatif.

### Sembilan bulan 2026

| Metrik | Terbaru (9M 2026) | Pembanding (9M 2025) | Perubahan | Kenapa penting |
|---|---|---|---|---|
| Pendapatan | US$203,86 jt [1] | US$196,05 jt [1] | +4,0% | Bisnis gas hampir datar |
| Laba kotor | US$71,21 jt [1] | US$56,29 jt [1] | +26,5% | Biaya beli gas turun, kompresi naik |
| Laba asosiasi | US$18,57 jt [1] | US$4,02 jt [1] | +362% | Termasuk HCML US$13,18 jt |
| Beban umum | US$22,27 jt [1] | US$16,13 jt [1] | +38,0% | Gaji naik; imbalan pensiun direksi US$1,88 jt dari US$0,58 jt |
| Beban bunga | US$13,88 jt [1] | US$7,49 jt [1] | +85,4% | Akibat utang akuisisi |
| Laba inti | Asumsi: US$36,21 jt | Asumsi: US$26,27 jt | +37,8% | Tanpa kurs dan keuntungan akuisisi |
| Laba milik pemegang saham RAJA | US$31,08 jt [1] | US$17,75 jt [1] | +75,1% | Dari laba total US$43,81 jt; angka ini dipakai menghitung PER |
| Arus kas operasi | US$12,35 jt [1] | US$30,76 jt [1] | −59,9% | Kas masuk tertinggal |

Laba juga menanggung penurunan nilai: investasi LNG US$1,87 jt, goodwill US$0,54 jt, dan cadangan piutang US$0,46 jt [1]. Pos ini **tidak** ditambahkan kembali ke laba inti supaya hitungannya hati-hati."""
def cell(k,v): return v
md['valuasi']=f"""### Kisaran nilai wajar

Dua cara dipakai lalu dirata-ratakan. Semua masukan adalah asumsi yang bisa Anda ubah.

| Cara hitung | Pesimis | Dasar | Optimis |
|---|---|---|---|
| Laba inti pemegang saham | Asumsi: {us(L['pes'])} | Asumsi: {us(L['dasar'])} | Asumsi: {us(L['opt'])} |
| PER yang dibayar pasar | Asumsi: 10x | Asumsi: 15x | Asumsi: {f(M['opt'])}x |
| Nilai dari laba | Rp{f(A['pes'],0)} | Rp{f(A['dasar'],0)} | Rp{f(A['opt'],0)} |
| Nilai dari bagian-bagian | Rp{f(S['pes'],0)} | Rp{f(S['dasar'],0)} | Rp{f(S['opt'],0)} |
| **Rata-rata, dibulatkan** | **Rp{HR['pes']}** | **Rp{HR['dasar']}** | **Rp{HR['opt']}** |

- **Laba inti.** Dasar: 12 bulan terakhir, US$40,6 jt dikurangi keuntungan akuisisi US$11,4 jt. Pesimis: tanpa laba kurs dan harga migas turun 10%. Optimis: 9 bulan 2026 disetahunkan, tanpa laba kurs.
- **PER.** 15x adalah batas bawah kebiasaan RAJA sendiri sejak 2022; {f(M['opt'])}x adalah PER RATU sekarang; 10x di antara RATU dan pesaing.
- **Bagian-bagian.** Porsi 68,68% di RATU dinilai pada harga pasar US${f(E['stake'],0)} jt (pesimis: 12x laba RATU; optimis: harga RATU naik 20%), ditambah bisnis di luar RATU dengan laba inti US${f(nrc)} jt dikali PER pesaing: ELSA {f(P['ELSA']['pe'])}x, PGAS {f(P['PGAS']['pe'])}x, atau 15x.
- Rumus: US$ juta × kurs Rp18.379 [11] ÷ 21,06 miliar saham beredar [1].

### Harga sekarang menuntut apa?

Pada Rp462, seluruh RAJA dihargai US${f(mc,0)} jt: **{f(R['pe'])}x laba yang dilaporkan, tetapi {f(R['pecore'])}x laba inti**.

- **Pertumbuhan.** Asumsi: agar harga ini pas, laba inti harus tumbuh sekitar **{f(imp(.12),0)}% per tahun selama 10 tahun** (imbal hasil yang diminta 12%, separuh laba dibagikan, lalu tumbuh 3%). Bila diminta 11%, tuntutannya {f(imp(.11),0)}%; bila 13%, {f(imp(.13),0)}%. Pembanding: laba pemegang saham RAJA tahun 2023–2025 hanya naik {f(((27.24/25.607)**.5-1)*100,0)}% per tahun.
- **Bisnis di luar RATU.** Setelah nilai RATU dikurangkan, sisanya dihargai US${f(stub,0)} jt atau {f(stub/nrc,0)}x laba intinya, dua kali PER PGAS dan AKRA. Pasar sudah membayar proyek yang belum menghasilkan.

### Dibanding kebiasaan RAJA sendiri

Dari 16 akhir kuartal, Maret 2022 sampai September 2026 (tiga kuartal tidak dihitung karena datanya tidak lengkap) [1][2][3][4][5][10]:

| Ukuran | Sekarang | Seperempat terendah | Nilai tengah | Seperempat tertinggi |
|---|---|---|---|---|
| PER, laba dilaporkan | {pr(R['pe'])} | {pr(pq[0])} | {pr(pq[1])} | {pr(pq[2])} |
| PBV | {pr(R['pb'])} | {pr(bq[0])} | {pr(bq[1])} | {pr(bq[2])} |

RAJA memang murah dibanding kebiasaannya. Namun kebiasaan itu terbentuk saat harganya melonjak, dan sejak akhir November 2026 RAJA sudah keluar dari indeks MSCI [17]. Karena itu skenario dasar memakai batas bawahnya, bukan nilai tengahnya.

### Dibanding pesaing, tanggal yang sama

Harga semua emiten per 22 Des 2026 [10], laba 12 bulan sampai Sep 2026 dari laporan resmi [1][6][7][8][9].

| Metrik | RAJA | PGAS | AKRA | ELSA | RATU |
|---|---|---|---|---|---|
| Kapitalisasi pasar | {' | '.join('Rp'+f(P[k]['rp'],2)+' T' for k in('RAJA','PGAS','AKRA','ELSA','RATU'))} |
| P/E | {' | '.join(pr(P[k]['pe']) for k in('RAJA','PGAS','AKRA','ELSA','RATU'))} |
| P/BV | {' | '.join(pr(P[k]['pb']) for k in('RAJA','PGAS','AKRA','ELSA','RATU'))} |
| Margin laba bersih | {' | '.join(f(P[k]['nm'])+'%' for k in('RAJA','PGAS','AKRA','ELSA','RATU'))} |
| Pertumbuhan pendapatan (9M) | {' | '.join(f(P[k]['g'],1,True)+'%' for k in('RAJA','PGAS','AKRA','ELSA','RATU'))} |

RAJA lebih mahal dari PGAS, AKRA, dan ELSA. Alasannya margin lebih tinggi dan aset hulu; harganya wajar hanya bila aset hulu itu terus menghasilkan. MEDC tidak dimasukkan karena data laporan kuartal III-nya di BEI tidak terbaca."""
md['pendorong']=f"""### Dari mana uangnya

| Sumber pendapatan (9M 2026) | US$ juta | 9M 2025 | Yang menggerakkan |
|---|---|---|---|
| Jual beli gas | 107,1 | 106,4 | Volume dan selisih harga beli-jual; biaya beli gas US$77,9 jt |
| Bagi hasil migas (Jabung) | 40,3 | 37,6 | Harga minyak dan gas, produksi |
| Pipa minyak Rokan | 26,3 | 25,8 | Kontrak tarif sampai 2041 |
| Kompresi dan transmisi | 9,7 | 1,3 | Proyek Sengkang mulai berjalan |
| Angkutan gas, operasi, lain-lain | 20,4 | 25,0 | Kontrak jasa |

Semua angka dari catatan pendapatan laporan 30 September 2026 [1]. Di luar pendapatan ada laba asosiasi US$18,6 jt: HCML (Madura) US$13,2 jt dan PJUC (Cepu) US$6,1 jt, dikurangi rugi bersih perusahaan asosiasi lain.

### Kalau keadaan berubah

Pengaruh ke laba inti pemegang saham RAJA setahun. Kolom rupiah memakai PER 15x.

| Perubahan | Laba inti setahun | Nilai per saham |
|---|---|---|
| Harga saham RATU ±10% | tidak langsung | Asumsi: ±Rp{f(ps(E['stake']*.1),0)} |
| PER yang dibayar pasar ±1x | tidak berubah | Asumsi: ±Rp{f(ps(L['dasar']),0)} |
| Rupiah melemah atau menguat 10% | tidak berubah dalam US$ | Asumsi: ±Rp{f(ps(L['dasar']*15)*.1,0)} |
| Harga migas Jabung ±10% | Asumsi: ±{us(d_mig)} | Asumsi: ±Rp{sR(d_mig)} |
| Harga gas HCML ±10% (paling besar) | Asumsi: ±{us(d_hc)} | Asumsi: ±Rp{sR(d_hc)} |
| Selisih harga gas atau volume ±10% | Asumsi: ±{us(d_dist)} | Asumsi: ±Rp{sR(d_dist)} |
| Bunga pinjaman ±1 poin | Asumsi: ±{us(d_int)} | Asumsi: ±Rp{sR(d_int)} |

- **Cara baca:** laba RAJA dalam US$, jadi rupiah yang melemah menaikkan nilai per saham dalam rupiah. Selain itu, pelemahan 7,2% selama 9 bulan 2026 memberi laba kurs US$3,7 jt [1] karena sebagian utangnya rupiah. Laba kurs ini tidak dihitung sebagai laba inti.
- **Asumsi hitungan:** pajak hulu 40%, pajak lain 22%, hak pemegang saham RAJA 68,68% untuk RATU, 7,0% untuk HCML, dan 69% untuk bisnis lain (rasio laba inti 12 bulan terakhir). HCML menjual gas lewat kontrak, jadi angka itu batas atas. Cepu (PJUC) tidak dihitung karena rincian biayanya tidak ada.

### Proyek yang belum masuk laba

| Proyek | Porsi RAJA | Status |
|---|---|---|
| LNG terapung Kasuri | 5% PT LNG dan rencana 5% hak blok | Sudah keluar US$53,3 jt [1]; hak blok menunggu izin pemerintah sampai 28 Feb 2027, separuh uang muka hangus bila gagal |
| Pipa BBM Tanjung Batu–Samarinda | 75% | Masa bangun diperpanjang menjadi 3 tahun; perkiraan selesai awal 2027 [1] |
| Kapal LNG (Kapalindo) | 90% | Diakuisisi November 2026, nilainya tidak diungkap [19] |

Nilai proyek ini tidak dimasukkan ke kisaran harga karena belum ada angka laba yang bisa dipakai."""
RF=[('Utang naik lebih cepat dari laba',f"Utang US$153,6 jt → US$322,8 jt dalam 9 bulan [1][2]; utang bersih {f(R['lev'])}x EBITDA; bunga kuartal III setahun sekitar US$26 jt",7),
('Kas tertinggal dari laba','Arus kas operasi 9 bulan US$12,4 jt dari US$30,8 jt; kuartal III −US$9,5 jt [1]',7),
('Transaksi dengan pihak berelasi','Pinjaman pemegang saham US$20,4 jt ke PT Layar Nusantara Gas sampai 2043; proyek untuk Petrosea US$3,0 jt [1]',6),
('Laba sekali jadi','Keuntungan akuisisi US$10,0 jt (2025) dan US$3,9 jt (2026), laba kurs US$3,7 jt [1][2]',6),
('Bergantung pada operator lain','ExxonMobil berencana keluar dari Cepu [15]; kontrak Madura perlu diperpanjang [16]',6),
('Pelanggan dan pemasok sedikit','Dua pelanggan menyumbang US$53,1 jt atau 26% pendapatan; Indah Kiat turun 29% [1]',5),
('Akuisisi tanpa harga','Nilai pembelian Kapalindo tidak diungkap [19]',5),
('Piutang usaha','Naik 8,9% ke US$36,0 jt; 90% belum jatuh tempo [1]',3),
('Opini auditor','Wajar tanpa pengecualian untuk 2025 [2]',1)]
md['redflag']=f"""### Peta risiko

Keparahan 1 (ringan) sampai 10 (berat), penilaian penulis dari bukti di tabel.

| Temuan | Bukti | Keparahan |
|---|---|---|
{N.join(f'| {a} | {b} | {c} |' for a,b,c in RF)}

**Skor keseluruhan: 6/10**, sama dengan laporan lama, tetapi alasannya berbeda. Kekhawatiran soal piutang ternyata keliru (lihat bagian 10); gantinya kas kuartal III yang negatif dan pinjaman ke pihak berelasi.

### Utang yang jatuh tempo

| Utang | Jumlah | Jatuh tempo | Catatan |
|---|---|---|---|
| Mandiri, pinjaman berjangka 5 | US$37,9 jt | 10 Jan 2027 | Dijamin gadai saham RAJA milik Sentosa Bersama Mitra [1] |
| Shinhan | US$25,0 jt | 30 Apr 2027 | Bunga 6,5% [1] |
| Mandiri untuk pembelian HCML | US$109,2 jt | 30 Sep 2032 | Bunga 7,5%, ditanggung anak usaha [1] |
| Obligasi dan sukuk RAJA | Rp1,20 T | mulai Nov 2029 | Terbit November 2026 untuk melunasi pinjaman bank [1][31] |

Obligasi baru cukup untuk menutup kedua pinjaman yang jatuh tempo paling dekat. Yang perlu dicek: apakah pelunasannya benar terjadi dan gadai sahamnya dilepas."""
md['manajemen']="""### Penilaian

| Area | Skor (1–5) | Bukti |
|---|---|---|
| Eksekusi proyek | 3 | Sengkang dan HCML sudah menghasilkan; pipa Tanjung Batu mundur [1] |
| Alokasi modal | 3 | HCML sudah membayar dividen US$17,0 jt dari harga beli US$104,8 jt [1]; tetapi hampir semua ekspansi memakai utang |
| Keterbukaan | 3 | Laporan keuangan rinci; nilai Kapalindo tidak diungkap [19] |
| Pihak berelasi | 2 | Pinjaman pemegang saham dan proyek untuk perusahaan terafiliasi [1] |
| Biaya pimpinan | 2 | Imbalan pensiun direksi tiga kali lipat, gaji naik 33%, saat pendapatan naik 4% [1] |

**Rata-rata: 2,6/5.** Dua direktur membeli saham Rp3,5 miliar pada Januari 2026 di harga Rp4.999 sebelum pemecahan saham [23], setara Rp1.000 sekarang. Komisaris independen Rachmad Gobel wafat 10 Juli 2026 [1]."""
md['kepemilikan']="""### Siapa pemiliknya

| Pemegang | Jumlah saham | % | Tanggal data | Sumber |
|---|---|---|---|---|
| PT Sentosa Bersama Mitra (milik Hapsoro) | ±7,55 miliar | 35,73% | 30 Sep 2026 | [1] |
| Hapsoro (langsung) | ±6,66 miliar | 31,52% | 17 Des 2026 | [14] |
| Publik | ±5,08 miliar | 24,02% | 30 Sep 2026 | [1] |
| PT Tirta Orisa Yasa (dulu Basis Utama Prima) | ±1,77 miliar | 8,38% | 17 Des 2026 | [14] |
| Saham dibeli kembali perusahaan | 73,7 juta | 0,35% | 30 Sep 2026 | [1] |

Hapsoro dan Sentosa bersama memegang 67,25%. Bila Tirta Orisa ikut dihitung, 75,63%. Pemegang saham publik tidak bisa memengaruhi keputusan sendirian.

### Transaksi penting

| Tanggal | Pelaku | Beli/Jual | Jumlah | Harga | Sebelum → sesudah | Sumber |
|---|---|---|---|---|---|---|
| 3 Jul 2025 | Hapsoro | Jual | 500 juta | tidak diungkap | 28,23% → 16,41% | [26] |
| 9 Jul 2025 | Hapsoro | Beli | 500 juta | tidak diungkap | 16,41% → 28,23% | [27] |
| 11 Des 2025 | Hapsoro | Jual | 7,5 juta | tidak diungkap | 27,70% → 27,52% | [28] |
| 13 Mar 2026 | Sentosa Bersama Mitra | Beli | 8,1 juta | Rp2.975 | 35,25% → 35,45% | [24] |
| 20 Mei 2026 | Sentosa Bersama Mitra | Beli | ±12,0 juta | Rp2.900–3.010 | 35,45% → 35,73% | [25] |
| 17 Des 2026 | Hapsoro, dari Tirta Orisa | Beli | 845 juta | Rp386 | 27,52% → 31,52% | [14] |

Jumlah dan harga sebelum Juli 2026 belum disesuaikan dengan pemecahan saham 1:5.

**Skor sinyal orang dalam: 3/5 (netral).** Pembelian Desember adalah perpindahan antarpihak yang saling terkait, bukan uang baru dari pasar. Perusahaan membeli kembali saham senilai Rp57,8 miliar dari rencana Rp250 miliar [1]. Saham baru RATU sampai 10% sudah disetujui dan bisa mengecilkan porsi RAJA di sana [18]."""
md['katalis']="""### Yang ditunggu

| Katalis | Waktu | Yang diuji | Keyakinan | Sumber |
|---|---|---|---|---|
| Pinjaman Mandiri jatuh tempo | 10 Jan 2027 | Dilunasi dari obligasi, gadai saham dilepas | Tinggi | [1] |
| Batas izin hak blok Kasuri | 28 Feb 2027 | Disetujui, atau separuh uang muka hangus | Sedang | [1] |
| Laporan keuangan 2026 (audit) | Perkiraan: akhir Mar 2027 | Kas kuartal IV, laba inti, hasil perkiraan di bagian 9 | Tinggi | [2] |
| Pinjaman Shinhan jatuh tempo | 30 Apr 2027 | Pelunasan atau perpanjangan | Tinggi | [1] |
| Rapat pemegang saham dan dividen | Perkiraan: Juni 2027 | Dividen naik atau dipangkas untuk utang | Sedang | [21] |
| Kontrak Madura | Sebelum 30 Jun 2027 | Diperpanjang; bila ya, ada bayaran tambahan sampai US$19,5 jt | Sedang | [16][1] |
| Peninjauan peringkat utang | Jul 2027 | Pefindo menyebut utang di atas perkiraan sebagai pemicu turun | Sedang | [20] |
| Pipa Tanjung Batu selesai | Perkiraan: awal 2027 | Pendapatan sewa pertama | Rendah | [1] |"""
lo=min(QT['rev']),max(QT['rev']);lp=min(QT['par']),max(QT['par']);lc=min(QT['ocf']),max(QT['ocf'])
conv=(T['ocf']+T['divin'])/T['np']
md['tesis']=f"""### Pilar tesis

| # | Pilar | Benar bila | Salah jika | Data terakhir | Status | Kapan dicek |
|---|---|---|---|---|---|---|
| 1 | Laba inti tumbuh | Laba inti 12 bulan naik >20% | Laba inti turun | US${f(T['core'])} jt, dari US${f(Y['2025']['core'])} jt tahun 2025 | 🟢 | Laporan 2026 |
| 2 | Aset hulu membayar kas | Dividen HCML dan PJUC ≥US$20 jt setahun | <US$10 jt | US$22,3 jt dalam 9 bulan [1] | 🟢 | Laporan 2026 |
| 3 | Laba menjadi kas | Arus kas operasi positif tiap kuartal dan, bersama dividen asosiasi, ≥0,9x laba | <0,7x laba | {f(conv,2)}x laba, tetapi kuartal III negatif | 🟡 | Laporan 2026 |
| 4 | Utang terkendali | Utang bersih ≤2,5x EBITDA | >3,5x atau peringkat turun | {f(R['lev'])}x; idA+ stabil [13] | 🟡 | Laporan 2026 |
| 5 | Kontrak hulu aman | Madura diperpanjang | Tidak diperpanjang | Belum ada keputusan [16] | 🟡 | Juni 2027 |
| 6 | Pihak berelasi wajar | Pinjaman PT LNG dibayar sesuai jadwal, tidak ada pinjaman baru | Pinjaman baru atau diturunkan nilainya | US$20,4 jt, baru diberikan 2026 [1] | 🟡 | Laporan 2026 |
| 7 | Harga memberi ruang | Harga di bawah skenario dasar | Harga di atas skenario dasar | Rp462 vs Rp{HR['dasar']} | 🔴 | Setiap hari |

Hasilnya 2 terbukti, 4 perlu dicek, 1 bertentangan.

### Perkiraan yang bisa diuji

Perkiraan ini dikunci pada 23 Desember 2026. Setelah laporan 2026 keluar, kolom hasil diisi apa adanya, termasuk yang meleset. Rentangnya: angka 9 bulan ditambah kuartal terendah atau tertinggi dari delapan kuartal terakhir. Untuk bunga dipakai kuartal II dan III 2026; untuk utang, posisi September dengan ruang gerak yang diasumsikan.

| Perkiraan untuk tahun 2026 | Rentang | Hasil |
|---|---|---|
| Pendapatan | US${f(203.857+lo[0],0)}–{f(203.857+lo[1],0)} jt | menunggu laporan |
| Laba milik pemegang saham RAJA | US${f(31.077+lp[0],0)}–{f(31.077+lp[1],0)} jt | menunggu laporan |
| Arus kas operasi | US${f(12.35+lc[0],0)}–{f(12.35+lc[1],0)} jt | menunggu laporan |
| Beban bunga | US$18–20 jt | menunggu laporan |
| Utang bersih dibagi EBITDA | 2,5–3,2x | menunggu laporan |

### Yang membatalkan tesis

- Arus kas operasi setahun penuh 2026 negatif, atau opini auditor bukan wajar tanpa pengecualian.
- Pefindo menurunkan peringkat dari idA+.
- Kontrak Madura tidak diperpanjang per 30 Juni 2027."""
md['koreksi']="""### Koreksi atas laporan 21 Desember 2026

| Yang tertulis dulu | Yang benar menurut laporan resmi |
|---|---|
| Piutang naik 56%, penjualan dicurigai belum jadi kas | Piutang usaha hanya naik 8,9%. Kenaikan besar berasal dari pinjaman US$20,4 jt ke PT Layar Nusantara Gas [1] |
| Basis Utama Prima 12,42% dan Tirta Orisa 8,38% adalah dua pemegang | Satu perusahaan yang berganti nama [1] |
| Rachmat Gobel masih komisaris | Wafat 10 Juli 2026 [1] |
| Opini auditor 2025 tidak ditemukan | Wajar tanpa pengecualian [2] |
| Realisasi pembelian kembali saham tidak ditemukan | Rp57,8 miliar [1] |
| Beda angka total aset antarsumber | Total aset US$653,9 jt; US$375,7 jt adalah total kewajiban [1] |
| Tanpa catatan soal laba 2025 | Laba 2025 memuat keuntungan akuisisi US$10,0 jt [2] |

### Batas laporan ini

- Laporan 9 bulan 2026 tidak diaudit. Harga beli HCML dan pembagian nilainya masih sementara [1].
- Laba kurs dan keuntungan akuisisi dibagi ke pemegang saham RAJA memakai porsi kepemilikan, jadi angkanya perkiraan.
- Kisaran nilai sangat bergantung pada harga saham RATU. Bila RATU sendiri terlalu mahal, kisaran ini ikut terlalu tinggi.
- Laporan ini tidak memakai wawancara manajemen atau perkiraan analis lain."""
JD={'laporan':'Kesimpulan satu halaman','kinerja':'Kinerja lima tahun dan delapan kuartal','valuasi':'Berapa nilai wajarnya','pendorong':'Penggerak laba dan kepekaan','redflag':'Risiko','manajemen':'Manajemen','kepemilikan':'Kepemilikan','katalis':'Kalender','tesis':'Tesis dan perkiraan yang diuji','koreksi':'Koreksi dan batasan'}
JD=dict(JD)
secs=[{'id':k,'judul':JD[k],'tj':True,'md':md[k]} for k in JD]
tl=lambda n,k,d,s='':{'n':n,'v':[rd(x,d) for x in k],'t':[f(x,d)+s for x in k]}
Yl=yy+['12 bln']
ser5=lambda k:[Y[y][k] for y in yy]+[T[k]]
hk=list(H);hl=[k[2:]+" '"+k[:2] for k in hk]
inf=[
{'id':'nilai0','sec':'laporan','di':'Jawaban singkat','jenis':'nilai','judul':'Harga sekarang dibanding kisaran nilai','harga':{'v':462,'t':'Rp462','n':'Harga 22 Des 2026'},'rows':[{'n':'Kisaran nilai per saham','a':HR['pes'],'b':HR['dasar'],'c':HR['opt'],'ta':f"Rp{HR['pes']}",'tb':f"Rp{HR['dasar']}",'tc':f"Rp{HR['opt']}"}],'catatan':'Hitungan penulis dari asumsi di bagian 3, bukan target harga.','sumber':[1,10]},
{'id':'alur','sec':'laporan','di':'Bisnis dalam satu gambar','jenis':'alur','judul':'Dari aset sampai laba pemegang saham RAJA','kolom':[
 {'judul':'Aset','item':[{'n':'Pipa, kompresor, kontrak gas','t':'Dipegang langsung dan lewat anak usaha'},{'n':'RATU (68,68%)','t':'Hak di Blok Jabung, Cepu, dan Madura'}]},
 {'judul':'Sembilan bulan 2026','item':[{'n':'Pendapatan US$203,86 jt','t':'Lebih dari separuh dari jual beli gas'},{'n':'Laba asosiasi US$18,57 jt','t':'HCML dan PJUC'}]},
 {'judul':'Hasil','item':[{'n':'Laba total US$43,81 jt','t':'Termasuk porsi pemilik lain'},{'n':'Milik pemegang saham RAJA US$31,08 jt','t':'Angka yang dipakai menghitung PER'}]}],'catatan':'Disusun dari laporan keuangan 30 September 2026.','sumber':[1]},
{'id':'riwayat','sec':'kinerja','di':'Lima tahun terakhir','jenis':'tren','kol':2,'judul':'Lima tahun dalam enam grafik (US$ juta)','label':Yl,'seri':[tl('Pendapatan',ser5('rev'),1),tl('Laba inti',ser5('core'),1),tl('Laba pemegang saham RAJA',ser5('par'),1),tl('Arus kas operasi',ser5('ocf'),1),tl('Arus kas bebas',ser5('fcf'),1),tl('Utang berbunga',[Y[y]['debt'] for y in yy]+[Y['9M26']['debt']],1)],'catatan':'12 bln = 12 bulan sampai September 2026. Laba inti dan arus kas bebas dihitung penulis.','sumber':[1,2,3,4,5]},
{'id':'kuartal','sec':'kinerja','di':'Delapan kuartal terakhir','jenis':'tren','kol':2,'judul':'Delapan kuartal terakhir (US$ juta)','label':Q,'seri':[tl('Pendapatan',QT['rev'],1),tl('Laba inti',QT['core'],1),tl('Laba pemegang saham RAJA',QT['par'],1),tl('Arus kas operasi',QT['ocf'],1)],'catatan':'Kuartal dihitung dari selisih laporan kumulatif.','sumber':[1,2,3]},
{'id':'nilai','sec':'valuasi','di':'Kisaran nilai wajar','jenis':'nilai','judul':'Dua cara hitung dibanding harga','harga':{'v':462,'t':'Rp462','n':'Harga 22 Des 2026'},'rows':[
 {'n':'Dari laba inti dan PER','a':rd(A['pes'],0),'b':rd(A['dasar'],0),'c':rd(A['opt'],0),'ta':'Rp'+f(A['pes'],0),'tb':'Rp'+f(A['dasar'],0),'tc':'Rp'+f(A['opt'],0)},
 {'n':'Dari bagian-bagian (RATU + lainnya)','a':rd(S['pes'],0),'b':rd(S['dasar'],0),'c':rd(S['opt'],0),'ta':'Rp'+f(S['pes'],0),'tb':'Rp'+f(S['dasar'],0),'tc':'Rp'+f(S['opt'],0)},
 {'n':'Rata-rata, dibulatkan','f':1,'a':HR['pes'],'b':HR['dasar'],'c':HR['opt'],'ta':f"Rp{HR['pes']}",'tb':f"Rp{HR['dasar']}",'tc':f"Rp{HR['opt']}"}],'catatan':'Ujung kiri pesimis, titik tengah dasar, ujung kanan optimis.','sumber':[1,6,10]},
{'id':'pita','sec':'valuasi','di':'Dibanding kebiasaan RAJA sendiri','jenis':'pita','judul':'PER dan PBV RAJA tiap akhir kuartal','label':hl+['Kini'],'seri':[
 {'n':'PER, laba 12 bulan','asm':1,'v':[rd(x) for x in pes]+[rd(R['pe'])],'t':[pr(x) for x in pes]+[pr(R['pe'])],'q':[rd(x) for x in pq],'tq':[pr(x) for x in pq]},
 {'n':'PBV','asm':1,'v':[rd(x) for x in pbs]+[rd(R['pb'])],'t':[pr(x) for x in pbs]+[pr(R['pb'])],'q':[rd(x) for x in bq],'tq':[pr(x) for x in bq]}],'catatan':'Pita menunjukkan separuh nilai di tengah; garis putus-putus nilai tengahnya. Dihitung dari harga penutupan, kurs, dan laporan tiap kuartal; tanpa data Mar 2023, Mar 2024, dan Sep 2024.','sumber':[1,2,3,4,5,10]},
{'id':'campuran','sec':'pendorong','di':'Dari mana uangnya','jenis':'porsi','judul':'Porsi pendapatan sembilan bulan 2026','rows':[{'n':n,'v':rd(v/203.857*100,1),'t':f(v/203.857*100)+'%','asm':1} for n,v in(('Jual beli gas',107.12),('Bagi hasil migas (Jabung)',40.31),('Pipa minyak Rokan',26.30),('Kompresi dan transmisi',9.69),('Angkutan gas, operasi, lain-lain',203.857-107.12-40.31-26.30-9.69))],'catatan':'Persentase dihitung dari tabel di bawah.','sumber':[1]},
{'id':'sens','sec':'pendorong','di':'Kalau keadaan berubah','jenis':'sens','judul':'Pengaruh ke nilai per saham','rows':[{'n':n,'v':rd(v,0),'t':'±Rp'+f(v,0)} for n,v in sorted([('Rupiah ±10%',ps(L['dasar']*15)*.1),('Harga saham RATU ±10%',ps(E['stake']*.1)),('Harga migas Jabung ±10%',ps(d_mig*15)),('Selisih harga gas atau volume ±10%',ps(d_dist*15)),('Harga gas HCML ±10%',ps(d_hc*15)),('PER ±1x',ps(L['dasar'])),('Bunga pinjaman ±1 poin',ps(d_int*15))],key=lambda x:-x[1])],'catatan':'Tiap baris diubah sendiri-sendiri, yang lain tetap. Hitungan penulis.','sumber':[1,6]}]
rep={'id':RID,'kode':'RAJA','nama':'PT Rukun Raharja Tbk','at':AT,'model':'Claude Opus 5.6','format':2,
'ringkas':f"Laba inti RAJA 9 bulan 2026 naik 38% berkat Blok Madura, tetapi utang berlipat dua ke US$322,8 jt dan kas kuartal III negatif. Harga Rp462 setara {f(R['pecore'])}x laba inti. Kisaran nilai hitungan laporan ini Rp{HR['pes']}–Rp{HR['opt']}, dasar Rp{HR['dasar']}; bukan target harga dan bukan ajakan beli atau jual.",
'takeaways':[f"**Kisaran nilai Rp{HR['pes']}–Rp{HR['opt']}, dasar Rp{HR['dasar']}.** Harga Rp462 berada di atas skenario dasar; semua asumsinya terbuka di bagian 3.",
f"**PER terlihat {f(R['pe'])}x, sebenarnya {f(R['pecore'])}x.** Selisihnya karena laba 12 bulan terakhir memuat keuntungan akuisisi [1][2].",
"**Laba inti naik 38%** dalam 9 bulan 2026, sebagian besar dari Blok Madura (HCML) dan kompresi gas [1].",
f"**Utang berlipat dua ke US$322,8 jt.** Utang bersih {f(R['lev'])}x EBITDA dan bunga kuartal III US$6,5 jt [1].",
"**Arus kas operasi kuartal III −US$9,5 jt.** Dividen dari Madura dan Cepu US$22,3 jt menutup sebagian [1].",
f"**{f(E['stake']/mc*100,0)}% harga RAJA adalah saham RATU.** Membeli RAJA sebagian besar berarti membeli RATU; tiap 10% gerak RATU setara ±Rp{f(ps(E['stake']*.1),0)} per saham RAJA.",
"**Kekhawatiran piutang di laporan lama keliru.** Piutang usaha hanya naik 8,9%; sisanya pinjaman US$20,4 jt ke PT Layar Nusantara Gas [1]."],
'cover':{'tanggal':'23 DESEMBER 2026','ticker':'RAJA','nama_emiten':'PT Rukun Raharja Tbk','sektor':'Energi – Gas, Pipa, dan Hulu Migas','judul_tesis':'Laba inti naik, harga sudah menghitungnya',
'harga':{'nilai':'Rp462','tanggal':'22 Des 2026','catatan':'±71% di bawah puncak Rp1.620 (9 Jan 2026)'},
'valuasi':{'pe':f"{f(R['pe'])}x; inti {f(R['pecore'])}x",'pbv':f"{f(R['pb'])}x",'margin_ebitda':f"{f(mg)}% (12 bln Sep 2026)"},'skor':{'red_flag':'6','manajemen':'2,6','orang_dalam':'3'},
'ringkasan':[{'label':'Kinerja','isi':'Laba inti 9 bulan 2026 naik 38% ke US$36,2 jt; pendapatan naik 4% ke US$203,9 jt.'},
{'label':'Pendorong','isi':'Blok Madura (HCML) menyumbang US$13,2 jt; kompresi gas naik dari US$1,3 jt ke US$9,7 jt.'},
{'label':'Risiko','isi':'Arus kas operasi kuartal III −US$9,5 jt; pinjaman US$20,4 jt ke PT Layar Nusantara Gas.'},
{'label':'Utang','isi':f"US$322,8 jt, dua kali Des 2025; utang bersih {f(R['lev'])}x EBITDA; peringkat idA+ stabil."},
{'label':'Kepemilikan','isi':'Hapsoro dan Sentosa Bersama Mitra 67,25%; publik 24,02%.'},
{'label':'Perlu dicek','isi':'Pinjaman jatuh tempo 10 Jan 2027, laporan 2026, dan kontrak Madura Juni 2027.'}],
'kpi':[{'label':'Kisaran nilai','nilai':f"Rp{HR['pes']}–{HR['opt']}",'catatan':f"Dasar Rp{HR['dasar']} (asumsi)"},{'label':'PER laba inti','nilai':f"{f(R['pecore'])}x",'catatan':f"Dilaporkan {f(R['pe'])}x"},{'label':'Utang bersih/EBITDA','nilai':f"{f(R['lev'])}x",'catatan':'30 Sep 2026'},{'label':'ROE','nilai':f(R['roe'])+'%','catatan':'12 bulan sampai Sep 2026'}],'ilustrasi':'energi'},
'sections':secs,'skor':{'redflag':6,'manajemen':2.6,'orangdalam':3},
'hitung':{'harga':462,'tgl':'22 Des 2026','saham':21061699000,'kurs':18379,'laba':rd(L['dasar'],1),'pe':15,'sk':[{'n':'Pesimis','laba':rd(L['pes'],1),'pe':10},{'n':'Dasar','laba':rd(L['dasar'],1),'pe':15},{'n':'Optimis','laba':rd(L['opt'],1),'pe':rd(M['opt'],1)}],'rentang':[HR['pes'],HR['dasar'],HR['opt']],'balik':{'n':10,'bagi':.5,'akhir':.03,'bagiAkhir':.75},'lk':'2026-09-30','berikut':'Laporan tahun 2026, perkiraan akhir Maret 2027'},
'sumber':[{'n':i+1,'judul':a,'media':b,'tanggal':c,'url':d} for i,(a,b,c,d) in enumerate(SRC)],'infografis':inf}
if __name__=='__main__':
    p=ROOT+f'/data/riset/{RID}.json'
    json.dump(rep,open(p,'w'),ensure_ascii=False,indent=1);print(RID,sum(len(s['md']) for s in secs))
    if '-p' in sys.argv: print('\n\n'.join('## '+s['judul']+'\n'+s['md'] for s in secs))
