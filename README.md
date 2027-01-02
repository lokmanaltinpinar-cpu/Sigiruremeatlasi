# Sığır Üreme Atlası: veri deposu

Telefondaki Sığır Üreme Atlası uygulamasının güncel notları burada durur.

- `notlar.json`: uygulamanın okuyacağı notlar (`n` numara, `tarih`, `t` başlık, `k` kategori, `p` paragraflar)
- `ekler.json`: gün gün İngilizce metinler, makale, öneri, sınav, vaka ve şekil bilgileri
- `kutuphane.json`: sığır hekimliği kütüphanesi (dersler ve sayfalar; `durum` hekim kontrolünü gösterir; `tip: baslik` olanlar içerik değil, alt bölüm başlığıdır; konuların `ders` değeri sonda sekme taşır, böylece ders listesinde yalnız başlıklar görünür)
- `kutup-kaynak/`: kütüphane sayfalarının yazıldığı metinler, konu ağacı (`agac.txt`) ve birleştirici (`yap.py`)
- `sekil/`: notların şekilleri
- `mailden.py`: günlük not mailinden ve PDF ekinden `ekler.json` ile şekilleri üretir
- `donustur.py`: not arşivinden `notlar.json` üretir
- `terim.py`: metinleri veteriner terminolojisine çevirir (rahim boynuzu → cornu uteri); günlük notlara ve kütüphaneye kendiliğinden uygulanır, yeni karşılıklar buraya eklenir
- `kontrol.py`: yüklemeden önce biçimi ve özel bilgi olup olmadığını denetler

Kural: Buraya yalnızca genel bilimsel bilgi konur. İşletmeye, kişilere veya hayvan kayıtlarına ait hiçbir bilgi konmaz.

Uygulamanın okuduğu adres (`ekler.json` ve `sekil/` de aynı klasörden okunur):
`https://raw.githubusercontent.com/lokmanaltinpinar-cpu/Sigiruremeatlasi/main/notlar.json`

## Telefon uygulaması (7. sürümden itibaren)

`uygulama/index.html` uygulamanın arayüzüdür. Telefondaki uygulama her açılışta bu dosyaya bakar; başındaki `<!--ATLAS-UI n-->` sayısı büyükse indirir ve **bir sonraki açılışta** kullanır. Arayüzü değiştirmek için `uygulama/kaynak/ui.html` düzenlenir, hem `ATLAS-UI` hem `SURUM` sayısı artırılır, `veri.py` ve `birles.py` ile birleştirilir, `test.py` geçince yüklenir. Dosya `</html><!--SON-->` ile bitmelidir. Bölüm çizimleri (`s/`) uygulamanın içindedir.

İmza anahtarı bu depoya konmaz. Yayımlanmış bir şekil değiştirilecekse yeni dosya adı verilir, çünkü telefon eskisini saklar.
