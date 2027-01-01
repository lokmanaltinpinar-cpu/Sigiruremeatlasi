# Sığır Üreme Atlası: veri deposu

Telefondaki Sığır Üreme Atlası uygulamasının güncel notları burada durur.

- `notlar.json`: uygulamanın okuyacağı notlar (`n` numara, `tarih`, `t` başlık, `k` kategori, `p` paragraflar)
- `ekler.json`: gün gün İngilizce metinler, makale, öneri, sınav, vaka ve şekil bilgileri
- `kutuphane.json`: sığır hekimliği kütüphanesi (dersler ve sayfalar; `durum` hekim kontrolünü gösterir; `tip: baslik` olanlar içerik değil, alt bölüm başlığıdır; konuların `ders` değeri sonda sekme taşır, böylece ders listesinde yalnız başlıklar görünür)
- `kutup-kaynak/`: kütüphane sayfalarının yazıldığı metinler, konu ağacı (`agac.txt`) ve birleştirici (`yap.py`)
- `sekil/`: notların şekilleri
- `mailden.py`: günlük not mailinden ve PDF ekinden `ekler.json` ile şekilleri üretir
- `donustur.py`: not arşivinden `notlar.json` üretir
- `kontrol.py`: yüklemeden önce biçimi ve özel bilgi olup olmadığını denetler

Kural: Buraya yalnızca genel bilimsel bilgi konur. İşletmeye, kişilere veya hayvan kayıtlarına ait hiçbir bilgi konmaz.

Uygulamanın okuduğu adres (`ekler.json` ve `sekil/` de aynı klasörden okunur):
`https://raw.githubusercontent.com/lokmanaltinpinar-cpu/Sigiruremeatlasi/main/notlar.json`
