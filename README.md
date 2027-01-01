# Sığır Üreme Atlası: veri deposu

Telefondaki Sığır Üreme Atlası uygulamasının güncel notları burada durur.

- `notlar.json`: uygulamanın okuyacağı notlar (`n` numara, `tarih`, `t` başlık, `k` kategori, `p` paragraflar)
- `donustur.py`: not arşivinden `notlar.json` üretir
- `kontrol.py`: yüklemeden önce biçimi ve özel bilgi olup olmadığını denetler

Kural: Buraya yalnızca genel bilimsel bilgi konur. İşletmeye, kişilere veya hayvan kayıtlarına ait hiçbir bilgi konmaz.

Uygulamanın okuyacağı adres (depo herkese açık olduğunda çalışır):
`https://raw.githubusercontent.com/lokmanaltinpinar-cpu/Sigiruremeatlasi/main/notlar.json`
