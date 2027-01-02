"""Uygulama metinlerini klinikte kullanılan veteriner terminolojisine çevirir (Türkçe ekleri düzelterek).
Kullanım: import terim; terim.cevir(metin, ureme=True)   ya da   python3 -I terim.py  (bütün json dosyaları)
Bağlantılara, kimliklere ve adreslere dokunmaz. Tekrar çalıştırılması sonucu değiştirmez."""
import json,re,os,sys
HARF='a-zA-ZçğıöşüâîûÇĞİÖŞÜ'
kucuk=lambda s:s.replace('İ','i').replace('I','ı').lower()
def buyuk(s): return ({'i':'İ','ı':'I'}.get(s[0],s[0].upper())+s[1:]) if s else s
# --- ek çözümleme -------------------------------------------------
EK={}
def _ek(s,*m): EK.setdefault(s,m)
for c,m in {'':(), 'I':('ACC',),'yI':('ACC',),'A':('DAT',),'yA':('DAT',),'DA':('LOC',),'DAn':('ABL',),'In':('GEN',),'nIn':('GEN',),'lA':('INS',),'ylA':('INS',),
  'DIr':('DIR',),'lI':('LI',),'sIz':('SIZ',),'DAki':('LOC','ki'),'DAsA':('LOC','SA'),'DAysA':('LOC','SA'),'DAyken':('LOC','yken'),'DADIr':('LOC','DIR'),'sA':('SA',),'ysA':('SA',),'lIDIr':('LI','DIR'),'sIzsA':('SIZ','SA'),
  'nDA':('LOC',),'nDAn':('ABL',),'nA':('DAT',),'nI':('ACC',),'nDAki':('LOC','ki'),'nDADIr':('LOC','DIR')}.items(): _ek(c,*m)
for c,m in {'sI':(),'InI':('ACC',),'InA':('DAT',),'InDA':('LOC',),'InDAn':('ABL',),'InIn':('GEN',),'IylA':('INS',),'IDIr':('DIR',),'InDAki':('LOC','ki'),'InDADIr':('LOC','DIR'),
  'sInI':('ACC',),'sInA':('DAT',),'sInDA':('LOC',),'sInDAn':('ABL',),'sInIn':('GEN',),'sIylA':('INS',),'sIDIr':('DIR',),'sInDAki':('LOC','ki')}.items(): _ek(c,'POSS',*m)
for c,m in {'lAr':(),'lArA':('DAT',),'lArDA':('LOC',),'lArDAn':('ABL',),'lArIn':('GEN',),'lArlA':('INS',),'lArDIr':('DIR',),'lArDAki':('LOC','ki'),'lArDAysA':('LOC','SA'),'lArI':('POSS',),'lArInI':('POSS','ACC'),
  'lArInA':('POSS','DAT'),'lArInDA':('POSS','LOC'),'lArInDAn':('POSS','ABL'),'lArInIn':('POSS','GEN'),'lArIylA':('POSS','INS'),'lArIDIr':('POSS','DIR')}.items(): _ek(c,'PL',*m)
ARS=str.maketrans('aeıiuüdt','AAIIIIDD')
def ars(s): # ki ve yken sabit kalır
    t=s.translate(ARS)
    return re.sub('kI$','ki',t) if t!='yken' else t
def ekle(k,ms,izaf=False):
    w=k;p=izaf
    if k.endswith('uteri') and ms[:1]==('POSS',): ms=ms[1:]
    if re.search('[iıuü]k$',k) and ms and ms[0] in('POSS','ACC','DAT','GEN'): w=k[:-1]+'ğ'
    for i,m in enumerate(ms):
        l=kucuk(w);v=[c for c in l if c in 'aeıioöuü'][-1];un=l[-1] in 'aeıioöuü'
        A='a' if v in 'aıou' else 'e';I={'a':'ı','ı':'ı','e':'i','i':'i','o':'u','u':'u','ö':'ü','ü':'ü'}[v]
        D='t' if l[-1] in 'fstkçşhpx' else 'd'
        n='n' if p else ('y' if un else '')
        if m=='PL': w+='l'+A+'r'
        elif m=='POSS': w+=('s' if un else '')+I;p=True;continue
        elif m=='ACC': w+=n+I
        elif m=='DAT': w+=n+A
        elif m=='GEN': w+=('n' if un else '')+I+'n'
        elif m=='LOC': w+=('n' if p else '')+(D if not p else 'd')+A
        elif m=='ABL': w+=('n' if p else '')+(D if not p else 'd')+A+'n'
        elif m=='INS': w+=('y' if un else '')+'l'+A
        elif m=='DIR': w+=D+I+'r'
        elif m=='LI': w+='l'+I
        elif m=='SIZ': w+='s'+I+'z'
        elif m=='SA': w+=('y' if un else '')+'s'+A
        else: w+=('y' if m=='yken' and False else '')+m
        p=False
    return w
KALAN={}
K=[]
def T(src,tgt,sart=None,ham=False,ada=None,izaf=False,iye=False):
    # izaf: karşılık iyelik ekiyle biter; iye: ünlüyle biten karşılıkta yalın 'ı' iyeliktir
    """src: gövde düzeni; tgt: karşılık; ham=True ise ek aranmaz (düz değiştirme)."""
    K.append((re.compile(r'(?<!['+HARF+r'])(?:'+src+r')'+('(?!['+HARF+r'])' if ham else r'(?P<ek>['+HARF+r']*)'),re.I),tgt,sart,ham,ada,izaf,iye))
X=lambda a,b,s=None:T(a,b,s,True)
# ------------------------------------------------------------------ cümle kalıpları
X('yumurtalık iltihabı ve yapışıklıklar','ooforitis ve periovaryan adezyonlar')
X('rahim ve genital kanal hastalıkları','uterus ve genital kanal hastalıkları')
X('rahim yapışıklıkları ve apsesi','uterus adezyonları ve apsesi')
X('serviks iltihabı ve serviks bozuklukları','servisitis ve serviks anomalileri')
X('rahim tembelliği \\(uterus atonisi\\)','atonia uteri (uterus atonisi)')
X('rahim tembelliği','uterus atonisi')
X('serviks iltihaplanır','servisitis gelişir')
T('kalp iç zarı iltihabı','endokarditis');T('kalp zarı iltihabı','perikarditis');T('karın zarı iltihabı','peritonitis');T('karın iltihabı','peritonitis')
T('göbek iltihabı','omfalitis');T('eklem iltihabı','artritis');T('göz iltihabı','keratokonjunktivitis')
X('damar iltihabı \\(tromboflebit\\)','tromboflebitis');T('damar iltihabı','flebitis')
T('kese bezi iltihabı \\(vezikülitis\\)','veziküler adenitis (vesiculitis seminalis)');T('kese bezleri','vesicula seminalisler');T('kese bezi','vesicula seminalis')
X('ağrı kesici ve iltihap gidericiler','analjezik ve antiinflamatuar ilaçlar')
T('iltihap giderici','antiinflamatuar');T('ağrı kesici','analjezik');T('ateş düşürücü','antipiretik');T('idrar söktürücü','diüretik');T('(?:pıhtı|pıhtılaşma) önleyici','antikoagülan')
X('iltihaplanır','yangılanır')
T('serviks iltihabı','servisitis');T('vajina iltihabı','vaginitis');T('rahim iltihabı','metritis');T('bağırsak iltihabı','enteritis');X('orta kulak iltihabı','otitis media');T('kulak iltihabı','otitis');T('abomazum iltihabı','abomasitis')
T('iltiha[pb]','yangı',iye=True)
# sekundinalar
T('sonunun atılamaması|sonun atılamaması','retentio secundinarum');
X('sonun atılması','fötal membranların atılması');X('sonun izlenir','fötal membranlar izlenir');X('sonun çoğunlukla','fötal membranlar çoğunlukla');X('(?<=3\\. )sonun','sekundinalar')
# yavru
X('mumya ve masere yavru','mumifiye ve masere fetus');T('mumya yavru','mumifiye fetus');X('mumyada yavru','mumifikasyonda fetus');T('mumya','mumifiye fetus');X('mumyalaşmış','mumifiye olmuş')
X('yavru suyu artışı \\(hidrops\\)','hidroallantois ve hidramniyon (hidrops)');T('yavru suyu','fötal sıvı')
X('yavru attırır mı','aborta yol açar mı');X('yavru attırır','aborta yol açar');X('yavru atığına','abort materyaline');X('yavru atan','abort yapan');X('yavru atabilir','abort yapabilir')
T('yavru atma','abort');T('atılan yavru','aborte fetus');T('yavru atı[kğ]','abort materyali')
T('yavru zar(?=ları)','fötal membran');T('yavru zarı','fötal membran')
X('yavru büyüklüğü uyumsuzluğu','fetopelvik uyumsuzluk')
T('iri yavru','iri fetus');T('ölü yavru','ölü fetus');T('kusurlu yavru','konjenital anomalili yavru');T('yavru kusuru','konjenital anomali')
T('yavru(?=(?:\\w{0,4}) (?:mide içeriği|dokusundan|kaybı|beyni))','fetus')
T('ilk yavrulayan','primipar')
T('yavru(?!\\w*la)(?! kedi)','fetus',lambda c:c.get('dogum'))
X('güç doğum ve geliş düzeltme','distosi ve geliş anomalilerinin düzeltilmesi')
T('güç doğum','distosi')
T('doğum fel(?:ci|çleri)','obstetrik paralizi');
# uterus boynuzu
X('derin boynuz içi tohumlama','derin intrakornual tohumlama')
X('iki boynuz','iki cornu uteri',lambda c:c.get('ureme'));X('gebe boynuz','gebe cornu uteri')
X('rahim çatalı, boynuzlar','bifurcatio uteri, cornua uteri')
T('(?:uterus|rahim) boynuzlar(?:ı|(?=ın))','cornua uteri');T('(?:uterus|rahim) boynuzu','cornu uteri')
B=lambda c:c.get('ureme')
X('boynuzları küçülüyor','cornua uteri küçülüyor',B);T('boynuzlar','cornua uteri',B)
T('koç boynuzu','koç boynuz\x02u',ada='');T('(?<=sağ )boynuz|(?<=sol )boynuz','cornu uteri');T('boynuz(?!suz|lu|\x02u| köreltme| sineğ| kesim| ve kastrasyon)','cornu uteri',B)
# yumurta
T('yumurta kanalları','oviduktlar');T('yumurta (?:kanal|yol)(?=ları)','ovidukt');T('yumurta (?:kanalı|yolu)','ovidukt')
T('yumurtalı[kğ]','ovaryum')
X('yumurta ve sperma?(?!\\w)','oosit ve sperm');X('yumurta ve spermlerde','oosit ve spermlerde');X('gelişen yumurtanın','gelişen oositin');X('yumurta iki-üç ay','oosit iki-üç ay');X('yumurtadaki etki','oositteki etki');X('tek yumurta ikizi','monozigotik ikiz')
X('döllenmemiş ve dejenere yumurta','fertilize olmamış (UFO) ve dejenere oosit')
O=lambda c:c.get('ureme') and not re.search(r'dışkı|sayım|gram|sarısı|çürük|köpek',c['cev'])
T('yumurta(?! sarısı| sayım)','oosit',O)
# sarı cisim
X('progesteron üreten sarı cisimdir','progesteron üreten geçici endokrin yapıdır');T('genç sarı cisi?m','genç corpus luteum');T('sarı cisi?m','corpus luteum');T('korpus luteum','corpus luteum');T('korpus hemorajikum','corpus hemorrhagicum');T('korpus albikans','corpus albicans')
# östrus
T('kızgınlık döngüsü','östrus siklusu');T('kızgınlı[kğ]','östrus')
X('kızgın(?= (?:inek|ineğ|hayvan|düve))','östrustaki');T('kızgındır(?=)','östrustadır',ada='')
X('“kızgın” değil','“östrus” değil');X('kızgın(?! demir)','östrusta')
X('döngüsüz(?=ler)','asiklik',B);T('döngüsüz','asiklik',B);T('döngüsüzler','asiklik hayvanlar',B);T('döngülü','siklik',B)
T('(?<!yaşam )(?<!üre )(?<!kalp )döngü','siklus',B)
# fertilizasyon
X('döllenmemiş','fertilize olmamış');X('döllenmiş','fertilize');X('döllenir','fertilize olur');X('döllenebilir','fertilize olabilir');X('döllenen','fertilize olan');X('döllenmeyenlerinki','fertilize olmayanlarınki')
X('döllenmediğini','fertilize olmadığını');X('döller','fertilize eder');X('dölleyebiliyor','fertilize edebiliyor');X('dölleyemiyor','fertilize edemiyor');X('dölleyemez','fertilize edemez')
X('dölleme yeteneği','fertilizasyon yeteneği');T('döllenme','fertilizasyon');T('dölleme','fertilizasyon')
X('döl tutmama \\(repeat breeder\\)','repeat breeder (döl tutmama)');T('(?<![(])döl tutmama','repeat breeder')
X('çok sayıda inek döl tutmuyorsa','çok sayıda inek gebe kalmıyorsa')
T('(?:(?<=[iıuü]n )|(?<=sperma ))döl verimi','fertilitesi',izaf=True);T('döl verimi','fertilite');T('döl verim(?=inde|ine|ini)','fertilite')
T('kısırlı[kğ]','infertilite',iye=True);T('kısır(?!laş)','infertil')
# uterus
X('rahim dönmesi','torsio uteri');X('rahmin dönmesi','torsio uteri')
T('uterus prolapsusu','prolapsus uteri');T('vajina prolapsusu','prolapsus vaginae')
X('uterusun toparlanması','uterus involüsyonu');X('rahmin toparlanması','uterus involüsyonu')
T('rahim iltihabı','metritis');X('(?:rahim|uterus) gövdesindeydi','corpus uterideydi');T('(?:rahim|uterus) gövdesi','corpus uteri')
T('orta rahim atardamarı','arteria uterina media');T('rahim atardamarı','arteria uterina');T('rahim toplardamarı','vena uterina')
X('rahim içi','intrauterin')
T('rahi?m','uterus')
T('vajina atardamarı','arteria vaginalis')
X('suni vajen','suni vagina');X('vajinitis ve vulvovajinitis','vaginitis ve vulvovaginitis');T('vulvovajinitis','vulvovaginitis');T('vajinitis','vaginitis');T('ürovajina','urovagina');T('pnömovajina','pneumovagina');X('vajinal','vaginal');T('vajina','vagina')
T('kızlık zarı','hymen')
# damar ve kalp
T('(?:arka ana|arka büyük) toplardamar','vena cava caudalis')
T('boyun toplardamarı','vena jugularis');T('kapı toplardamarı','vena portae');T('göbek toplardamarı','vena umbilicalis');T('göbek atardamarları','arteriae umbilicales')
X('büyük karın altı toplardamarı \\(süt damarı\\)','vena subcutanea abdominis (süt veni)');T('meme toplardamarı','vena subcutanea abdominis');T('süt damarı','süt veni (v. subcutanea abdominis)')
T('yumurtalık atardamarı|ovaryum atardamarı','arteria ovarica');T('toplardamar','ven');T('atardamar','arter')
T('boyun damarı','vena jugularis');T('kuyruk damarı','vena coccygea');T('kılcal damar','kapiller damar')
X('yaygın damar içi pıhtılaşma','dissemine intravasküler koagülasyon (DIC)');X('akciğere pıhtı atması','pulmoner tromboemboli');X('akciğere pıhtı','pulmoner emboli');X('tromboz ve pıhtı atması','tromboz ve emboli')
T('pıhtılaşma bozukluğu','koagülopati');T('pıhtılaşma bozuklukları','koagülopatiler');T('pıhtılaşma','koagülasyon')
# uygulama yolları
X('damar içinden','intravenöz yoldan');X('damar içi(?:ne)?(?! bölgesel)','intravenöz');X('damar içi bölgesel anestezi','intravenöz rejyonal anestezi')
X('(?:derin )?kas içi yağ','intramüsküler yağ');X('kas içi(?:ne)?','intramüsküler');X('damar içinde(?= 1, )','intravenöz uygulamada');X('kas içinde(?= 4 )','intramüsküler uygulamada')
X('alt deri, deri altı','alt deri, subkutis');X('deri altına uygun','subkutan uygulamaya uygun');X('deri altına iner','subkutan dokuya iner');X('deri altından(?= hızlı)','subkutandan');X('deri altı(?:na)?(?! doku)','subkutan');X('deri altında','subkutan dokuda')
X('meme içi','intramammer');X('eklem içi','intraartiküler');X('karın içi(?! elle)','intraabdominal')
T('makattan muayene','rektal muayene');X('makattan termometre','rektal termometre');X('makattan(?= (?:pıht|kan ))','rektumdan');X('makattan(?= (?:ele|büyü|sert|gergin|şiş|dolu|konur|çıtır|geniş|gebelik|normal))','rektal palpasyonda');X('makattan dolu','rektal palpasyonda dolu');T('makat muayenesi','rektal muayene');X('makattan leğen ölçer','rektal pelvimetre');X('makattan alınmış','rektumdan alınmış');X('makattan alınır','rektumdan alınır')
X('makat probu','rektal prob');X('makat eldiveni','rektal muayene eldiveni');T('makat sarkması','rektum prolapsusu');X('makat duvarı','rektum duvarı');X('makat felci','anüs paralizisi');X('makattan','rektal yolla');
X('makat ile vagina','rektum ile vagina');X('makatla','rektumla');X('makat ve vagina','rektum ve vagina');X('makat duvarına','rektum duvarına');T('makat(?! geliş)','anüs')
# sindirim, solunum
X('yemek borusu oluğu','sulcus reticuli (özofageal oluk)');T('yemek borusu','özofagus');X('soluk borusu açma \\(trakeotomi\\)','trakeotomi');X('soluk borusu açma','trakeotomi');T('soluk borusu','trakea')
T('yuta[kğ]','farinks');T('gırtla[kğ]','larinks')
T('karın boşluğu','abdominal boşluk');T('karın ağrısı','abdominal ağrı');T('karın sıvısı','periton sıvısı',izaf=True);T('karın zarı','periton');T('göğüs boşluğu','toraks boşluğu',izaf=True);T('göğüs sıvısı','plevra sıvısı',izaf=True)
X('karın ve göğüs sıvısı','periton ve plevra sıvısı');T('göğüs kafesi','toraks');T('göğüs kemiği','sternum');T('kalp zarı','perikard')
T('hazımsızlı[kğ]','indigesyon');X('ön mideler','ön mideler');X('sancı zayıf kalabilir','kontraksiyonlar zayıf kalabilir');T('(?<!doğum )sancı','kolik')
T('nefes darlığı','dispne')
# idrar
T('idrar (?:kesesi|torbası)','vesica urinaria');T('mesane','vesica urinaria');T('idrar deliği','ostium urethrae externum');X('kör kese vard','diverticulum suburethrale vard',None);T('böbrek leğeni','pelvis renalis')
T('böbrek ?üstü bez','adrenal bez');T('işeme','ürinasyon')
# kemik, eklem
X('kalça çıkığı ve bağ kopmaları','coxofemoral luksasyon ve ligament rupturları');T('kalça çıkığı','coxofemoral luksasyon');T('kalça çıkıntısı','tuber coxae');T('oturak çıkıntısı','tuber ischii')
X('leğen ve doğum yolu','pelvis ve doğum yolu');T('leğen','pelvis')
T('kürek kemiği','scapula');X('kürek önü','prescapular');X('kürek, pazu, ön kol \\(radius, ulna\\), bilek, tarak','scapula, humerus, antebrachium (radius, ulna), carpus, metacarpus');X('kürekle','scapulayla')
X('uyluk, diz kapağı, kaval, topuk, tarak','femur, patella, tibia, tarsus, metatarsus');T('diz kapağı','patella')
X('kaburga arası','interkostal aralık');X('kaburga arasına','interkostal aralığa');X('kaburga aralarında','interkostal aralıklarda');X('kaburgalar arası','costalar arası');X('kaburga boncukları','costa boncukları (rachitic rosary)');T('kaburga','costa')
X('omurga kireçlenmesini','spondilozu');X('omurilik hasarı ve omurga apsesi','medulla spinalis hasarı ve vertebral apse');T('omurga apsesi','vertebral apse');T('omurga(?!lı)','columna vertebralis')
X('bel omuru çıkıntılarının','lumbal processus transversusların');X('bel omuru çıkıntıları','lumbal processus transversuslar');X('boyun omurları','cervical vertebralar');X('kuyruk omuru','coccygeal vertebra');X('kuyruk sokumu omurları','sacral vertebralar')
T('kafatası','cranium');T('alt çene','mandibula');T('üst çene','maxilla');X('çene altı ödemi','submandibular ödem');X('çene altı','submandibular');T('çene kemiği','mandibula');X('çene kilidi','trismus')
T('eklem sıvısı','sinovya sıvısı',izaf=True);T('kiriş','tendo');X('burkulma','distorsiyon')
# sinir
X('beyin omurilik sıvısı','serebrospinal sıvı (BOS)');X('beyin ve omurilik','beyin ve medulla spinalis');X('boyun omuriliği','servikal medulla spinalis');T('omurili[kğ]','medulla spinalis');T('beyinci[kğ]','serebellum');T('yüz siniri','nervus facialis');X('felçli','paralitik');T('fel[çc]','paralizi',iye=True)
T('göz bebeği','pupilla')
# kan ve bağışıklık
X('kansızlık: ayırıcı tanı','anemi: ayırıcı tanı');X('ağır kansızlık','ağır anemi');T('kansızlı[kğ]','anemi');X('çok kansız hayvan','ağır anemili hayvan');T('sarılı[kğ]','ikterus');T('akyuvar','lökosit');T('alyuvar','eritrosit');T('kan nakli','kan transfüzyonu')
T('lenf (?:düğümü(?!l)|yumrusu)','lenfonodül');T('lenf (?:düğümleri|yumruları)','lenfonodüller')
# genel
T('fötüs','fetus');T('fetüs','fetus');X('bilekten bükülü','carpustan bükülü');X('diz yerine topuk','carpus yerine tarsus');X('diz yerine tarsal eklem','carpus yerine tarsal eklem');X('diz yerine topuk eklemi','carpus yerine tarsal eklem');X('bilek bükük','carpus fleksiyonu');X('bilek bükülü','carpus fleksiyonlu');X('bileğin üstünde','fetlock ekleminin üstünde');X('omurilikteyken','medulla spinalisteyken')
X('hipokalsemi \\(süt humması\\)','hipokalsemi (puerperal parezi, süt humması)');T('(?<!parezi, )süt humması','puerperal hipokalsemi');X('süt hummalı','puerperal hipokalsemili')
T('ağız sütü','kolostrum');T('yağlı karaciğer','hepatik lipidozis');T('göbek fıtığı','hernia umbilicalis');T('fıtı[kğ]','herni')
X('mikropsuz','steril biçimde');T('mikrop proteini','mikrobiyal protein');T('mikro[pb](?!iyo)','mikroorganizma');X('doğuştan(?! belirli)','konjenital');X('süreğende','kronikte');X('süreğen','kronik')
T('yara kurtlanması \\(miyaz\\)','miyazis (yara kurtlanması)')
# eklem adı: aynı kelime iki yeri anlatıyordu
X('ön diz \\(karpus\\), ökçe \\(tarsus\\) ve diz eklemi','carpus, tarsus ve articulatio genus');X('diz ve ökçenin altındaki','carpus ve tarsusun altındaki');X('diz veya ökçenin hemen','carpus veya tarsusun hemen');X('diz ve topukta','carpus ve tarsusta');X('dizin ve topuğun','carpus ve tarsusun')
X('diz-topuk lezyonu','carpus-tarsus lezyonu');X('\\(ökçe\\)','(tarsus)');X('ön ayaktır \\(diz\\)','ön ayaktır (carpus)')
X('ökçe bükülür, tırnak','tarsus bükülür, tırnak')
X('topuktan sonraki eklem','fetlock ekleminden sonraki eklem');X('topuğun üstünden ilmek','fetlock ekleminin üstünden ilmek');X('topuk eklemine çıkmışsa','fetlock eklemine çıkmışsa');X('topuğun üstüne turnike','fetlock ekleminin üstüne turnike')
T('topuk eklemi','tarsal eklem');T('topu[kğ]','tarsus')
# ------------------------------------------------------------------
BASLIK={ # yalnız sayfa ve alt bölüm başlıkları
'Yumurtalık bozuklukları':'Ovaryum bozuklukları','Yumurtalık kistleri':'Kistik ovaryum hastalığı (ovaryum kistleri)','Sessiz kızgınlık':'Suböstrus (sessiz östrus)','Düvede ergenlik ve ilk tohumlama yaşı':'Düvede puberte ve ilk tohumlama yaşı',
'Genç boğada ergenlik ve gelişim':'Genç boğada puberte ve gelişim','Yavru atma':'Abort','Gebeliğin sonlandırılması':'Gebeliğin sonlandırılması (abort indüksiyonu)','Doğuştan üreme organı bozuklukları':'Genital organların konjenital anomalileri',
'Doğumun başlatılması':'Doğumun indüksiyonu (partus indüksiyonu)','Serviksin açılmaması':'Serviks dilatasyon yetersizliği','Uzamış gebelik':'Uzamış gebelik (prolonge gestasyon)','Doğum sonrası kanama':'Postpartum hemoraji','Perine ve vajina yırtıkları':'Perineum ve vagina rupturları',
'Boğa kısırlığı ve cinsel isteksizlik':'Boğa infertilitesi ve libido yetersizliği','Oosit olgunlaştırma, dölleme ve kültür':'Oosit maturasyonu (IVM), fertilizasyon (IVF) ve kültür (IVC)','İri buzağı sendromu':'İri buzağı sendromu (LOS)',
'Yatan inek':'Downer cow (yatan inek) sendromu','Yabancı cisim hastalığı (RPT)':'Retikuloperitonitis travmatika (RPT)','Basit hazımsızlık':'Basit indigesyon','Vagus hazımsızlığı (Hoflund)':'Vagal indigesyon (Hoflund sendromu)',
'Pıhtılaşma bozuklukları':'Koagülopatiler','Abomazum tıkanması':'Abomazum impaksiyonu','Çekum genişlemesi ve dönmesi':'Sekum dilatasyonu ve torsiyonu','Bağırsak düğümlenmesi':'Bağırsak volvulusu','Kanamalı bağırsak sendromu':'Hemorajik bağırsak sendromu (HBS)','Kış dizanterisi':'Kış dizanterisi','Işığa duyarlılık (fotosensitizasyon)':'Fotosensitizasyon',
'Yavru büyüklüğü uyumsuzluğu':'Fetopelvik uyumsuzluk','Kemik yumuşaması':'Osteomalazi','Raşitizm ve kemik yumuşaması':'Raşitizm ve osteomalazi','Kalça çıkığı ve bağ kopmaları':'Coxofemoral luksasyon ve ligament rupturları','Vücut ısısı düşmesi':'Hipotermi','Diz ve tarsal eklem şişlikleri':'Carpal ve tarsal higroma ve şişlikler',
'Taban ülseri':'Taban ülseri (pododermatitis circumscripta)','Taban incelmesi':'İnce taban','Burgu tırnak':'Burgu tırnak (corkscrew claw)','Ayak çürüğü':'İnterdigital flegmon (ayak çürüğü)','Ökçe çürümesi':'Ökçe erozyonu (erosio ungulae)','Tırnak çatlakları':'Tırnak çatlakları (fissura ungulae)',
'Mide-bağırsak kurtları':'Gastrointestinal nematodlar','Akciğer kurdu':'Akciğer kılkurdu (Dictyocaulus viviparus)','Karaciğer kelebeği':'Fasciolosis (karaciğer kelebeği)','Küçük karaciğer kelebeği (Dicrocoelium)':'Dicrocoeliosis (küçük karaciğer kelebeği)','Rumen kelebeği (Paramphistomum)':'Paramphistomosis (rumen kelebeği)','Göz kurdu (Thelazia)':'Thelaziosis (göz kurdu)','Kist hidatik':'Kistik ekinokokkozis (kist hidatik)',
'Hipoderma (nokra)':'Hypodermosis (nokra)','Mantar (trikofiti)':'Trikofitozis (dermatofitoz)','Gangrenli nezle (CGK)':'Coryza gangrenosa bovum (CGB, MCF)','Üç gün hastalığı':'Ephemeral fever (üç gün hastalığı)','Mavidil':'Mavidil (Bluetongue)','Şarbon':'Antraks (şarbon)','Yanıkara':'Yanıkara (gangraena emphysematosa)','Aktinobasilloz (tahta dil)':'Aktinobasilloz (tahta dil)',
'Fare zehiri':'Antikoagülan rodentisit zehirlenmesi','Kırmızı idrar: ayırıcı tanı':'Hematüri ve hemoglobinüri: ayırıcı tanı','Omurilik hasarı ve omurga apsesi':'Medulla spinalis hasarı ve vertebral apse','Yüz ve kulak siniri bozuklukları':'N. facialis ve n. vestibulocochlearis bozuklukları',
'Karaciğer yetmezliği ve sarılık':'Karaciğer yetmezliği ve ikterus','Safra yolu hastalıkları':'Safra kanalı hastalıkları (kolanjitis, kolelitiazis)','Parmak ucu ülseri ve nekrozu':'Parmak ucu ülseri ve nekrozu (toe ulcer)','Meme ödemi':'Meme ödemi','Kanlı süt':'Hemolaktia (kanlı süt)','Meme nekrozu ve çıkarılması':'Meme nekrozu ve mastektomi',
'Kanamayı durdurma':'Hemostaz','Ameliyat sonrası bakım':'Postoperatif bakım','Ameliyat sonrası ağrı kontrolü':'Postoperatif analjezi','Karın ameliyatları':'Abdominal cerrahi','Yemek borusu cerrahisi':'Özofagus cerrahisi','Nefes darlığında ayırıcı tanı':'Dispnede ayırıcı tanı','Buzağıda demir eksikliği':'Buzağıda demir eksikliği anemisi',
'Doğal bağışıklık ve iltihap hücreleri':'Doğal bağışıklık ve yangı hücreleri','Üreme organı ve yavru zarı lezyonları':'Genital organ ve plasenta lezyonları','Yavru atmada örnek':'Abort olgusunda örnek alma','Aspergillus ve mantar kaynaklı yavru atma':'Aspergillus ve mikotik abort','Embriyonun uzaması ve yerleşmesi':'Embriyonun elongasyonu ve implantasyonu','Organ taslaklarının oluşumu':'Organogenez','Yumurta ve sperma oluşumu':'Oogenez ve spermatogenez','Döllenme':'Fertilizasyon',
'Rektal muayenede ele gelen yapılar':'Rektal palpasyonda ele gelen yapılar','Boşaltım ve denge':'Boşaltım ve homeostaz','Kızgınlık takibi':'Östrus takibi','Aşırı duyarlılık ve alerji':'Aşırı duyarlılık (hipersensitivite) ve alerji','Döl verimi sorunları':'Fertilite sorunları','Böbrek ve idrar yolu':'Böbrek ve üriner sistem','Böbrek ve idrar yolları':'Böbrek ve üriner sistem',
'Dişi üreme organları':'Dişi genital organları','Boğa üreme organları':'Boğa genital organları','Kese bezi iltihabı (vezikülitis)':'Veziküler adenitis (vesiculitis seminalis)'}
KORU=re.compile(r'<[^>]*>|https?://\S+|(\[\[[\w-]+\|)([^\]]*)\]\]|\S+\.(?:png|jpg|html)\b')
def _bir(s,c):
    for r,tgt,sart,ham,ada,izaf,iye in K:
        def f(m):
            c['cev']=kucuk(s[max(0,m.start()-45):m.end()+45])
            if sart and not sart(c): return m[0]
            src=m[0]
            if ham or ada is not None: out=tgt
            else:
                e=kucuk(m['ek']);ms=EK.get(ars(e))
                if ms is None: KALAN[src.lower()]=KALAN.get(src.lower(),0)+1;return src
                if iye and ms==('ACC',) and not re.match(r'(?:</b>)? (?:dışla|göster|ara|artır|önle|düşün|azalt)',s[m.end():]): ms=('POSS',)
                out=ekle(tgt,ms,izaf)
            if re.match(r' (?:d[ae]|m[ıiuü])(?!['+HARF+'])',s[m.end():]): out+='\x01'
            i=next((x for x in src if x.isalpha()),'')
            return buyuk(out) if i and i==i.upper() and i!=i.lower() else out
        s=r.sub(f,s)
    def uy(m):
        v=[c for c in kucuk(m[1]) if c in 'aeıioöuü'][-1]
        return m[1]+' '+(('da' if v in 'aıou' else 'de') if m[2][0]=='d' else 'm'+{'a':'ı','ı':'ı','e':'i','i':'i','o':'u','u':'u','ö':'ü','ü':'ü'}[v])
    s=s.replace('\x02','')
    return re.sub(r'(\S+?)\x01+ (d[ae]|m[ıiuü])',uy,s).replace('\x01','')
def cevir(s,**c):
    """Korunan parçaları çıkarıp yalnız metni çevirir; kalıplar kalın yazı işaretinin üstünden aşmaz."""
    o=[];i=0
    for m in KORU.finditer(s):
        o.append(_bir(s[i:m.start()],dict(c)))
        if m[1]: o.append(m[1]+baslik(m[2],**c)+']]')
        else: o.append(m[0])
        i=m.end()
    return ''.join(o)+_bir(s[i:],dict(c))
def baslik(s,**c): return BASLIK.get(s) or cevir(s,**c)
ATLA={'id','ders','durum','tip','en','ilgili','url','img','sekil','s','tarih','resim'}
def gez(o,k='',**c):
    if isinstance(o,str): return o if k in ATLA or o.startswith('http') else baslik(o,**c)
    if isinstance(o,list): return [gez(v,k,**c) for v in o]
    if isinstance(o,dict): return {a:gez(v,a,**c) for a,v in o.items()}
    return o
UDERS={'ders-ureme-fizyoloji-ve-jinekoloji','tohumlama','ders-embriyo-transferi-ve-biyoteknoloji'}
URE=re.compile(r'ureme|yumurta|dollen|uterus|rahim|gebelik|embriyo|dogum|ovul|folikul|boga|sperma|prostaglandin|fsh|rektal|ikiz|oosit')
def kitap(k):
    for d in k['dersler']: d['ad']=cevir(d['ad'])
    for i,p in enumerate(k['sayfalar']):
        if p['id']=='mesleki-terimler-sozlugu': continue
        d=p['ders'].strip();u=d in UDERS or 'androloji' in d or 'dogum' in d or 'sperma' in d or bool(URE.search(p['id'])) and 'parazit' not in d
        g=(d in UDERS and d!='tohumlama') or 'dogum' in d or 'dogum' in p['id']
        k['sayfalar'][i]=gez(p,ureme=u,dogum=g)
    return k
if __name__=='__main__':
    sys.path.insert(0,'.')
    for f in('kutuphane','notlar','ekler'):
        h=open(f+'.json',encoding='utf-8').read();d=json.loads(h);J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
        if f=='kutuphane':
            d=kitap(d);y='{'+','.join(J(a)+':'+J(d[a]) for a in d if a not in('dersler','sayfalar'))+',\n"dersler":'+J(d['dersler'])+',\n"sayfalar":[\n'+',\n'.join(map(J,d['sayfalar']))+'\n]}\n'
        else: y=json.dumps(gez(d,ureme=True,dogum=False),ensure_ascii=False,indent=1)+('\n' if h.endswith('\n') else '')
        open(f+'.json','w',encoding='utf-8').write(y)
    print('Eki çözülemeyen:',KALAN)
