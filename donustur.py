"""Arşiv belgesinden notlar.json üretir.
Kullanım: python3 -I donustur.py <Claude Docs read sonucunun kaydedildiği dosya>
Yalnızca numaralı notlar alınır; "Öneri" ve makale bölümleri alınmaz."""
import json,re,html,sys,os
HEDEF=os.path.join(os.path.dirname(os.path.abspath(__file__)),'notlar.json')
ham=open(sys.argv[1],encoding='utf-8').read()
o=json.JSONDecoder().raw_decode(ham.lstrip())[0]
if isinstance(o,list): o=json.JSONDecoder().raw_decode(o[0]['text'])[0]
def bul(o):
    if isinstance(o,dict):
        if isinstance(o.get('xml'),str): return o['xml']
        o=list(o.values())
    if isinstance(o,list):
        for v in o:
            r=bul(v)
            if r: return r
x=bul(o) or sys.exit('Belge metni bulunamadı')
def pis(t):
    for a,b in [('abancanın','istolenin'),('abancayı','istoleyi'),('abancaya','istoleye'),('abancada','istolede'),('abancası','istolesi'),('abanca','istole')]:
        t=t.replace('T'+a,'P'+b).replace('t'+a,'p'+b)
    return t
AY=dict(Ocak=1,Şubat=2,Mart=3,Nisan=4,Mayıs=5,Haziran=6,Temmuz=7,Ağustos=8,Eylül=9,Ekim=10,Kasım=11,Aralık=12)
notes=[];cur=None;date=''
for a,b in re.findall(r"<paragraph([^>]*)>(.*?)</paragraph>",x,re.S):
    h=re.search(r"heading='(\d)'",a)
    pl=html.unescape(re.sub('<[^>]+>','',b)).strip()
    if h:
        cur=None
        m=re.match(r'(\d+) (\w+) (\d{4})$',pl)
        if h[1]=='2' and m: date=f'{m[3]}-{AY[m[2]]:02d}-{int(m[1]):02d}'
        m=re.match(r'(\d+)\. (.*)',pl)
        if h[1]=='3' and m: cur={'n':int(m[1]),'tarih':date,'t':pis(m[2]),'k':'','p':[]};notes.append(cur)
        continue
    if cur is None or not pl or pl.startswith(('Aşama','Şekil')): continue
    if pl.startswith('Kategori'): cur['k']=pl.split('/')[-1].strip();continue
    s=re.sub(r"<link href='([^']*)'[^>]*>(.*?)</link>",lambda m:'\x01a href="'+m[1]+'"\x02'+m[2]+'\x01/a\x02',b,flags=re.S)
    s=s.replace('<bold>','\x01b\x02').replace('</bold>','\x01/b\x02')
    s=re.sub('<[^>]+>','',s).replace('\x01','<').replace('\x02','>')
    cur['p'].append(pis(s.strip()))
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import terim
notes=terim.gez(notes,ureme=True,dogum=False)
eski=json.load(open(HEDEF,encoding='utf-8'))['notlar'] if os.path.exists(HEDEF) else []
if len(notes)<len(eski): sys.exit(f'Durduruldu: belgede {len(notes)} not var, yayında {len(eski)}')
json.dump({'surum':1,'guncelleme':max(n['tarih'] for n in notes),'notlar':notes},open(HEDEF,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(notes),'not yazıldı, son tarih',notes[-1]['tarih'])
