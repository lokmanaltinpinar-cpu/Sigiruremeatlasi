import json,re,sys
sys.path.insert(0,'.');from src import K,EK
R='/home/claude/atlas/'
TR=str.maketrans('çğıöşüâîûÇĞİÖŞÜI','cgiosuaiucgiosui')
slug=lambda s:re.sub(r'[^a-z0-9]+','-',s.translate(TR).lower()).strip('-')
import subprocess
k=json.loads(subprocess.check_output(['git','-C',R,'show','07ae9e6:kutuphane.json']))
OLD={p['id']:p for p in k['sayfalar']}
NOT='Bu sayfanın çoğu genel mesleki bilgiden yazıldı. Kaynaklar konuyla ilgilidir, ama cümleler ve sayılar tek tek karşılaştırılmadı. Kontrolde öncelik verin.'
NOT2='Doz ve arınma değerleri aşağıdaki prospektüslerden alındı; kutudakiyle karşılaştırın. Diğer bölümler genel mesleki bilgidir.'
N={};hata=[]
for f in ['u1','u2','k1','k2','o1','p1','t1','z1']:
    p=None
    for l in open(f+'.txt'):
        l=l.rstrip()
        if not l: continue
        c,r=l[0],l[1:]
        if c=='@':
            t,_,en=r.partition('|');p=dict(id=slug(t),ders='',t=t,en=en,durum='bekliyor',ozet='',bolum=[],kaynak=[],ilgili=[]);N[t]=p;b=None
        elif c=='>': p['ozet']=r
        elif c=='#': b={'b':r};p['bolum'].append(b)
        elif c=='=':
            for s in r.split(','):
                if s not in K: hata.append((p['t'],'kaynak yok',s));continue
                if list(K[s]) not in p['kaynak']: p['kaynak'].append(list(K[s]))
        else:
            if b is None: b={'b':''};p['bolum'].append(b)
            if c=='|':
                h=re.split(r'\|(?![^\[\]]*\]\])',r)
                if 'l' in b or 'p' in b and 'tb' not in b: b={'b':''};p['bolum'].append(b)
                if 'tb' not in b: b['tb']={'bas':h,'sat':[]}
                else:
                    if len(h)!=len(b['tb']['bas']): hata.append((p['t'],'sütun',l))
                    b['tb']['sat'].append(h)
            elif c=='-':
                if 'tb' in b or 'p' in b: b={'b':''};p['bolum'].append(b)
                b.setdefault('l',[]).append(r)
            else:
                if 'tb' in b or 'l' in b: b={'b':''};p['bolum'].append(b)
                b.setdefault('p',[]).append(l)
for p in N.values():
    if not p['kaynak']: p['kaynak']=[list(K[EK[p['t']]])]
    p['bolum'].append({'b':'Kontrol için not','p':[NOT2 if any('etila' in a[0] or 'Vet Rehberi' in a[0] for a in p['kaynak']) else NOT]})
ID={'Anatomi':'anatomi','Fizyoloji':'fizyoloji','Farmakoloji':'farmakoloji','Cerrahi ve anestezi':'cerrahi','Bulaşıcı hastalıklar':'bulasici','Parazitoloji':'parazit','Hayvan besleme':'besleme','Buzağı hastalıkları':'buzagi','Meme sağlığı':'meme','Ayak ve hareket sistemi':'ayak','İç hastalıkları':'dahiliye','Suni tohumlama ve senkronizasyon':'tohumlama','Doğum ve doğum sonrası':'dogum','Genetik ve ıslah':'genetik','Mevzuat, etik ve meslek':'mevzuat','Klinik patoloji ve laboratuvar':'lab','Görüntüleme':'goruntuleme','Patoloji':'nekropsi','Sürü sağlığı ve epidemiyoloji':'suru'}
KISA={'Üreme: fizyoloji ve jinekoloji':'Üreme ve jinekoloji','Embriyo transferi ve biyoteknoloji':'Embriyo transferi'}
GR=['Üreme','Klinik bilimler','Klinik öncesi','Temel bilimler','Zootekni ve besleme','Sürü, gıda ve halk sağlığı']
SEC=[];G=None
for l in open('/home/claude/agac/agac.txt'):
    l=l.rstrip()
    if not l: continue
    if l[0]=='!': G=l[2:]
    elif l[:3]=='## ': SEC[-1][2].append((l[3:],[]))
    elif l[0]=='#': SEC.append((G,l[2:],[]))
    else: SEC[-1][2][-1][1].append(l)
SEC.sort(key=lambda s:GR.index(s[0]))
ATL={} # atlas çizimleri
D=[];S=[];say=dict(yeni=0,eski=0,kismen=0,atlas=0,link=0)
for g,ad,alt in SEC:
    did=ID.get(ad,'ders-'+slug(ad));D.append(dict(id=did,ad=KISA.get(ad,ad),plan=[]))
    for bn,L in alt:
        rows=[];pg=[]
        for l in L:
            t,_,r=l.partition('|')
            if t in N:
                p=N.pop(t);say['yeni']+=1
                if r[:1]=='~': p['ilgili']=[r[1:].split(':')[0]]
            elif r and r[0] not in '~>@': p=OLD[r];say['eski']+=1
            elif r[:1]=='>': say['link']+=1;rows.append(f'[[{r[1:]}|{t}]]');continue
            elif r[:1]=='~': say['kismen']+=1;i=r[1:].split(':')[0];rows.append(f'{t}: [[{i}|{OLD[i]["t"]}]] sayfasında');continue
            elif r[:1]=='@': say['atlas']+=1;rows.append(f'{t}: uygulamanın Bölümler kısmında, çizimli');continue
            else: hata.append(('yazılmamış',t));continue
            p['ders']=did+'\t';pg.append(p);rows.append(f'[[{p["id"]}|{p["t"]}]]')
        for i,p in enumerate(pg):
            if p['id'] not in OLD: p['ilgili']=p['ilgili']+[q['id'] for q in (pg[i+1:]+pg[:i])[:4]]
        S.append(dict(id='b-'+did.replace('ders-','')+'-'+slug(bn),ders=did,t=bn,en=f'{len(rows)} konu',durum='onayli',tip='baslik',ozet=f'<b>{ad}</b> dersinin alt bölümü. Açmak istediğiniz konuya dokunun.',bolum=[{'b':'Konular','l':rows}],kaynak=[['Ders düzeni: MAKÜ Veteriner Fakültesi öğretim planı 2026-2027','https://depo2.mehmetakif.edu.tr/storage/veteriner/contents/17652/26_17652_2026-07-09-16-46-57-413897_2-262-27-ogretim-plani.pdf']],ilgili=[]))
        S+=pg
if N: hata.append(('ağaçta olmayan',list(N)))
ids={p['id'] for p in S}
hata+=[('eski kayıp',i) for i in OLD if i not in ids]
print(say,len(D),'ders',len(S),'kayıt');[print('!',h) for h in hata]
o='{"surum":2,"guncelleme":"2027-01-02",\n"dersler":'+json.dumps(D,ensure_ascii=False,separators=(',',':'))+',\n"sayfalar":[\n'+',\n'.join(json.dumps(p,ensure_ascii=False,separators=(',',':')) for p in S)+'\n]}\n'
open(R+'kutuphane.json','w').write(o)
subprocess.run([sys.executable,R+'terim.py'],cwd=R,check=True) # veteriner terminolojisi
