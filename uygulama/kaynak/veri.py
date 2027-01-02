import json,os,re,subprocess
from urllib.parse import quote
old=open('atlas53.html').read()
core=old[old.index('/* ---- çizim'):old.index('/* ---- uygulama')]
def rep(a,b):
    global core
    assert core.count(a)==1,a; core=core.replace(a,b)
core=core.replace('Halkalar pipetin yolunu','Halkalar pistolenin yolunu').replace('Pipeti zorlamayın. Serviksi elinizle pipetin üzerine geçirin.','Pistoleyi zorlamayın. Serviksi elinizle pistolenin üzerine geçirin.').replace('Tabancanın','Pistolenin').replace('Tabanca','Pistole').replace('tabancayı','pistoleyi')
rep("Yaygın ölçüt: CL yokken yaklaşık 20-25 mm’nin üzerinde olması ve tekrar muayenede sürmesi.","Birleşik Krallık’taki mezbaha araştırmasının ölçütü: çap 25 mm ya da üzeri, duvar 3 mm’den ince ve luteal doku yok.")
rep("60. günde cinsiyet belirlenebilir.","60. günde cinsiyet belirlenebilir. 2026 tarihli bir derleme, sığırda en güvenilir aralığı 56-98. günler olarak veriyor.")
rep("Zarlar normalde doğumdan sonraki ilk saatlerde atılır.","Zarlar normalde doğumdan sonra 3-8 saat içinde atılır.")
rep("['son-atamama','Sonun atılamaması'","['endometrit','Uterusta irin: endometritis','Endometritis',null,'Doğumdan sonra bakteri, doku hasarı ve bağışıklık yanıtı birlikte uterus hastalığına yol açabilir. Metritis ilk 21 günde, çoğunlukla ilk 7-10 günde görülür. Endometritis daha sonra, uterusun iç yüzünde sürer ve bazen dışarıdan akıntı görülmez.','Ultrasonda boşluktaki parlak noktalı sıvı irin olabilir; berrak ve siyah sıvıyı gebelikle karıştırmadan önce embriyoyu arayın.','uterine-involution',0],\n['son-atamama','Sonun atılamaması'")
P='https://pmc.ncbi.nlm.nih.gov/articles/'
ref={
'rmcp':('Ultrasonla üreme olayları: folikül, CL, embriyo (derleme, 2022)','https://scielo.org.mx/j/rmcp/a/5xzSy3nZ7JTxW8kHXNDp7xD/?lang=en'),
'dop':('Doppler ile CL kan akımı ve erken gebelik teşhisi (derleme)',P+'PMC8202456'),
'dop2':('Doppler ile gebe olmayanı bulma ve alıcı seçimi (derleme, 2023)','https://repositorio.usp.br/bitstreams/affc9edd-1f18-4527-ad07-e8c83cb00aff'),
'ivfo':('Evcil hayvanlarda IVF: kısa bakış (derleme)',P+'PMC7721027'),
'eval':('Sığır embriyosunun değerlendirilmesi (derleme, 2023)',P+'PMC10339960'),
'prot':('In vivo gelişen sığır embriyolarında protein değişimi (2022)',P+'PMC8979002'),
'rna':('In vivo erken embriyonun gen etkinliği (2014)',P+'PMC4162962'),
'viv':('Benzer görünen in vivo ve in vitro blastosistlerin farkı',P+'PMC3368723'),
'oct':('Embriyonun üç boyutlu canlı görüntülenmesi (OCT)',P+'PMC8107228'),
'oct2':('OCT ile embriyo kalitesini ölçmek ve transfer sonucu',P+'PMC8075722'),
'ivp':('In vitro embriyolarda kalite ve dondurmaya dayanıklılık',P+'PMC7234140'),
'loss':('Embriyo transferinden sonraki gebelik kayıpları (derleme, 2023)',P+'PMC10251927'),
'szen':('Erken gebelik ve embriyo ölümünün teşhisi (derleme, 2021)',P+'PMC8229416'),
'sex':('Büyük hayvanlarda ultrasonla fetüs cinsiyeti (derleme, 2026)',P+'PMC13318662'),
'early':('Geviş getirenlerde erken gebelik tespiti (derleme)',P+'PMC12511779'),
'fail':('Sığırda üreme başarısızlığını teşhis etmek (derleme, 2020)',P+'PMC7534570'),
'est':('Süt sığırında kızgınlık tespiti: yöntemler ve teknolojiler (derleme, 2026)',P+'PMC13251696'),
'ut':('Süt ineklerinde uterus hastalıkları (derleme, 2024)',P+'PMC10893454'),
'leb':('Doğum çevresi yangısı ve üreme sağlığı (LeBlanc, 2023)',P+'PMC10285243'),
'msd':('MSD Veteriner El Kitabı: sonun atılamaması','https://www.msdvetmanual.com/en-au/reproductive-system/retained-fetal-membranes-in-large-animals-retained-placenta/retained-fetal-membranes-in-cows'),
'rp':('Sığırda sonun atılamaması: tedavi ve korunma (derleme)','https://hrcak.srce.hr/en/327520'),
'vd':('Doğum sonrası vajinal akıntı puanı ve ilişkili etkenler (2026)','https://www.mdpi.com/2673-933X/6/3/68'),
'perry':('Boğa fertilitesinde sperm morfolojisi standartları (2021)',P+'PMC8187580'),
'koz':('Sperm morfolojisi bize ne söyler? (AABP, 2021)','https://bovine-ojs-tamu.tdl.org/AABP/article/view/8286/8170'),
'ana':('Boğada sperm kusurlarının fotoğrafları (BMC Vet Res, 2022, Şekil 3)','https://bmcvetres.biomedcentral.com/articles/10.1186/s12917-022-03470-7/figures/3'),
'sem':('Dondurma sırasında oluşan sperm kusurları, elektron mikroskobu',P+'PMC6161860/figure/f0005'),
'uk':('680 inekte üreme organı bozuklukları (mezbaha araştırması, 2019)',P+'PMC6920171'),
'ovd':('Yumurta kanalı hastalıkları (2022)',P+'PMC9251803'),
'did':('Çift uterus ve serviks: doğuştan kusur (2024)','https://www.frontiersin.org/journals/veterinary-science/articles/10.3389/fvets.2024.1419234/full'),
'elo':('Uzayan konseptusun transferi ve cinsiyet tayini',P+'PMC4085385'),
'fao5':('FAO embriyo transferi kılavuzu, 5. bölüm','https://www.fao.org/4/t0117e/T0117E05.htm'),
'fao7':('FAO embriyo transferi kılavuzu, 7. bölüm: değerlendirme','https://www.fao.org/4/t0117e/T0117E07.htm'),
'uga':('Tohumlama tekniğini iyileştirmek (Georgia Üniversitesi)','https://fieldreport.caes.uga.edu/publications/B1325/improving-artificial-insemination-techniques/'),
'uf':('Üremede ultrason kullanımı (Florida Üniversitesi)','https://ask.ifas.ufl.edu/publication/AN113'),
'dcrc':('DCRC: süt sığırı senkronizasyon protokolleri','https://www.dcrcouncil.org/protocols/'),
'dcrv':('DCRC: nasıl yapılır videoları','https://www.dcrcouncil.org/how-to-videos/'),
'dcrr':('DCRC: kaynaklar','https://www.dcrcouncil.org/resources/'),
'btf':('Beef Reproduction Task Force: protokoller','https://beefrepro.org/resources/'),
'ietm':('IETS el kitabı','https://www.iets.org/Publications/IETS-Manual'),
'ieto':('IETS: sığır yumurta ve embriyo eğitimleri','https://www.iets.org/Career-Development/Bovine-Ova-Tutorials')}
M={
'genital-kanal':('uk ovd did rmcp',[]),'serviks':('did uga uk',[25]),'folikul':('rmcp uf dcrc',[1,2,3]),'korpus-hemorajikum':('rmcp dop',[]),'korpus-luteum':('dop dop2 rmcp',[16,22,23]),
'kaviteli-cl':('rmcp dop uk',[]),'gerileyen-cl':('rmcp dop2',[]),'inaktif':('uk rmcp dcrc',[6]),'folikul-kisti':('uk rmcp',[3]),'luteal-kist':('uk rmcp',[]),
'dongu':('est rmcp dcrc btf',[2,8]),'durma':('est dcrv',[7]),'zamanlama':('est dcrv uga',[9,10,11]),
'dollenmemis':('fao7 ieto eval',[10,12]),'iki-hucre':('rna prot eval',[15]),'dort-hucre':('rna prot eval',[15]),'sekiz-hucre':('rna prot',[15]),
'erken-morula':('eval fao7 ieto',[16]),'morula':('eval fao7 oct',[29]),'erken-blastosist':('eval fao7 oct2',[]),'blastosist':('viv eval oct2',[]),
'genislemis':('viv oct eval',[]),'cikan':('ivfo eval ietm',[]),'cikmis':('elo ivfo ietm',[17]),
'kalite-1':('eval ieto oct2',[29]),'kalite-2':('eval fao7 ieto',[29]),'kalite-3':('eval fao7 ieto',[29]),'kalite-4':('eval fao7',[10,14]),
'usg-28':('szen early rmcp uf',[28]),'usg-35':('szen rmcp loss',[28,23]),'usg-45':('rmcp loss fail',[23]),'usg-60':('sex uf',[]),
'boy':('rmcp szen',[17]),'plasentom':('early msd',[27]),'fetus-boyu':('uf sex',[4,31]),
'normal-gelis':('dcrr msd',[]),'arka-gelis':('dcrr',[]),'bilek-bukulu':('dcrr',[]),'bas-donuk':('dcrr',[]),'makat':('dcrr',[]),
'involusyon':('ut leb vd',[6]),'endometrit':('ut leb rmcp vd',[13,20]),'son-atamama':('msd rp ut',[13]),
'normal-sperm':('perry koz',[18,30]),'bas-kusuru':('ana koz perry',[]),'proksimal-damla':('ana koz perry',[]),'distal-damla':('koz perry',[]),'kivrik-kuyruk':('ana sem koz',[18]),'ayrik-bas':('ana sem koz',[]),
'tohumlama':('uga dcrv btf',[25,30,18]),'yikama':('fao5 ietm ieto',[5,12,19,24]),'transfer':('dop2 loss ietm',[14,16]),'opu':('ivfo ivp',[5]),'ivf':('ivfo ivp viv loss',[14])}
SC='https://minio.scielo.org.mx/upload/2448-6698/rmcp/13/02/452/2448-6698-rmcp-13-02-452-gf%d.png'
sc=lambda n,c:(SC%n,c,'Torres-Lechuga ve González-Maldonado, 2022, CC BY-NC',ref['rmcp'][1])
B='https://cdn.ncbi.nlm.nih.gov/pmc/blobs/'
pu=lambda f,c:(B+'6e31/8202456/'+f,c,'Animal Reproduction dergisi, CC BY',ref['dop'][1])
fe=lambda f,c:(B+'17d8/7721027/'+f,c,'PMC7721027, CC BY 4.0',ref['ivfo'][1])
def wm(f,c,who): return ('https://commons.wikimedia.org/wiki/Special:FilePath/'+quote(f)+'?width=1000',c,who+', Wikimedia Commons','https://commons.wikimedia.org/wiki/File:'+quote(f.replace(' ','_')))
F2='7370d9b277d2/IUPS_A_1697911_F0002_C.jpg';F1='4989f94479db/IUPS_A_1697911_F0001_C.jpg';F3='d614f31df622/IUPS_A_1697911_F0003_C.jpg'
mix='8. gün in vitro embriyolar: genişlemiş blastosistler, farklı evrelerin karışımı ve zonadan çıkmış blastosistler.'
e34='34. günden 55. güne embriyonun gelişmesi, ultrason.'
ph={
'folikul':[sc(2,'Kızgınlıkta iki ve üç ovulasyon folikülü, ultrason.')],
'dongu':[sc(1,'Folikül dalgasının kızgınlıktan 11. güne kadar büyümesi, ultrason.')],
'korpus-hemorajikum':[sc(4,'Ovulasyondan sonra korpus luteumun büyümesi, ultrason.')],
'korpus-luteum':[sc(5,'Kızgınlıktan 9 gün sonra farklı biçimlerde korpus luteumlar.'),pu('c90a6a1add99/1984-3143-ar-15-3-239-gf03.jpg','Kan akımı düşük, orta ve yüksek korpus luteum, Doppler.')],
'gerileyen-cl':[sc(6,'Prostaglandinden sonra korpus luteumun gerilemesi.'),sc(7,'Kızgınlık günü korpus luteumdan kalan doku.')],
'folikul-kisti':[sc(3,'Ovulasyon folikülleri ve büyük folikül kisti, ultrason.')],
'dollenmemis':[fe(F2,mix)],'blastosist':[fe(F2,mix)],'genislemis':[fe(F2,mix)],'cikmis':[fe(F2,mix)],
'cikan':[fe(F3,'Zonadan çıkan 8 günlük sığır blastosisti (domuz blastosistiyle birlikte), konfokal mikroskop.')],
'usg-35':[sc(8,e34)],'usg-45':[sc(8,e34)],'boy':[sc(8,e34)],'endometrit':[sc(9,'Uterusta irin, ultrason.')],
'transfer':[pu('ca2d2dbcff4f/1984-3143-ar-15-3-239-gf01.jpg','Aktif olmayan ve aktif korpus luteum: normal görüntü ve Doppler.')],
'opu':[fe(F1,'Uygun ve uygun olmayan oositler, olgunlaşmış oositlerle birlikte.')],
'ivf':[fe(F1,'Olgunlaşmamış ve olgunlaştırılmış sığır oositleri.'),fe(F2,mix),wm('Fert3.JPG','Sığır oositine giren sperm, mikroskop.','Mtengows')],
'plasentom':[wm('Placental cotyledon from a cow - 1.jpg','İnek plasentasından bir kotiledon.','Fotoğraf sayfasındaki yazar')],
'normal-gelis':[wm('Amniotic sac cow.jpg','Amniyon kesesi içinde gelen buzağı.','Larry Lamsa, CC BY 2.0'),wm('Cow giving birth, in Laos (step by step).jpg','Doğumun aşamaları, adım adım.','Basile Morin')],
'son-atamama':[wm('Kuh mit Nachgeburt.jpg','Zarları sarkan inek.','Fotoğraf sayfasındaki yazar')],
'tohumlama':[wm('Artificial insemination of a dairy cow.jpg','Süt ineğinde suni tohumlama.','Aleks')],
'normal-sperm':[wm('Sperm Cells of Bull (430 times magnification).jpg','Boğa spermleri, 430 büyütme.','Jlipuma1')]}
open('core.js','w').write(core)
open('/tmp/l.js','w').write("const V='';"+core+";console.log(JSON.stringify(A.map(([k,r])=>[k,r.map(x=>x.map((v,i)=>i==3?(v?1:0):v))])))")
L=json.loads(subprocess.check_output(['node','/tmp/l.js'],text=True))
import sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));import terim
ce=lambda t:terim.baslik(t,ureme=True,dogum=True)
L=[[ce(k),[[ce(v) if i in(1,3+1,5) and isinstance(v,str) else v for i,v in enumerate(x)] for x in r]] for k,r in L]
ref={k:(ce(a),b) for k,(a,b) in ref.items()};ph={k:[(a,ce(b),c,d) for a,b,c,d in v] for k,v in ph.items()}
g=next(x for k,r in L for x in r if x[0]=='genital-kanal');assert 'Fertilizasyon oviduktta olur.' in g[4]
g[4]=g[4].replace('Fertilizasyon oviduktta olur.','İnfundibulum ovulasyonla atılan oositi yakalar; fertilizasyon oviduktun ampulla bölümünde olur.')
ids={x[0] for k,r in L for x in r};print(len(L),len(ids),'fark',ids^set(M),set(ph)-ids,'metinde tabanca',core.count('abanca'))
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
open('data.js','w').write('const LIST=%s,REF=%s,MAP=%s,PH=%s;'%(J(L),J(ref),J({k:[v[0].split(),v[1]] for k,v in M.items()}),J(ph)))
