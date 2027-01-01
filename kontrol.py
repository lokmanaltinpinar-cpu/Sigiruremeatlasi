"""notlar.json yüklenmeden önce çalıştırılır: biçimi ve özel bilgi kuralını denetler."""
import hashlib, json, re, sys
d = json.load(open("notlar.json", encoding="utf-8"))
hata = []
n = [x["n"] for x in d["notlar"]]
if n != sorted(set(n)): hata.append("Not numaraları sıralı değil veya tekrar ediyor")
GIZLI = set("""108abd9512bdb9ed 392ae6a81cef96f3 3fd0a4f2fd529e0d 47e04d1d70141c26 4d1979d2d58527f8 548c15ba5639f505 6d98c29473ea9867 a20aa25a41d5b1dd a5076db50bc36c25 f605a2eacf865ef9""".split())  # özel adların özetleri
YASAK = r"kendi sürü|işletmen|[\w.]+@[\w.]+"
def ozel(metin):
    m = re.sub(r"farm\s+(?=360)", "farm", metin.replace("İ", "i").replace("I", "ı").lower())
    for k in set(re.findall(r"\w+", m) + re.findall(r"\w+", metin.lower())):
        for i in range(3, len(k) + 1):
            if hashlib.sha256(k[:i].encode()).hexdigest()[:16] in GIZLI: yield k
for x in d["notlar"]:
    for alan in ("n", "tarih", "t", "k", "p"):
        if not x.get(alan): hata.append(f"Not {x.get('n')}: '{alan}' boş")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", x["tarih"]): hata.append(f"Not {x['n']}: tarih biçimi yanlış")
    metin = " ".join([x["t"], x["k"], *x["p"]])
    for m in re.finditer(YASAK, metin, re.I): hata.append(f"Not {x['n']}: özel bilgi olabilir: {m[0]}")
    for m in ozel(metin): hata.append(f"Not {x['n']}: özel bilgi olabilir: {m}")
    for e in re.findall(r"<[^>]*>", metin):
        if not re.fullmatch(r'</?b>|</a>|<a href="https://[^"\s]+">', e): hata.append(f"Not {x['n']}: izin verilmeyen etiket {e}")
import os
if os.path.exists("ekler.json"):
    for g in json.load(open("ekler.json", encoding="utf-8"))["gunler"]:
        ad = "Ek " + g.get("tarih", "?")
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", g.get("tarih", "")): hata.append(ad + ": tarih biçimi yanlış")
        P = [x for e in g.get("en", []) for x in [e["t"], *e["p"]]] + [z["alt"] for z in g.get("sekil", [])]
        for k in ("makale", "oneri", "sinav", "cevap", "vaka", "vakadeg"): P += [x for l in g.get(k, {}).values() for x in l]
        metin = " ".join(P)
        for m in re.finditer(YASAK + r"|own herd", metin, re.I): hata.append(f"{ad}: özel bilgi olabilir: {m[0]}")
        for m in ozel(metin): hata.append(f"{ad}: özel bilgi olabilir: {m}")
        for e in re.findall(r"<[^>]*>", metin):
            if not re.fullmatch(r'</?b>|</a>|<a href="https://[^"\s]+">', e): hata.append(f"{ad}: izin verilmeyen etiket {e}")
        for z in g.get("sekil", []):
            if not re.fullmatch(r"sekil/[\w-]+\.png", z["dosya"]) or not os.path.exists(z["dosya"]): hata.append(f"{ad}: şekil dosyası yok {z['dosya']}")
if os.path.exists("kutuphane.json"):
    k = json.load(open("kutuphane.json", encoding="utf-8")); ids = [x["id"] for x in k["sayfalar"]]; ders = {x["id"] for x in k["dersler"]}
    if len(ids) != len(set(ids)): hata.append("Kütüphane: sayfa kimliği tekrar ediyor")
    for x in re.findall(r"<[^>]*>|" + YASAK, json.dumps(k["dersler"], ensure_ascii=False), re.I): hata.append(f"Kütüphane dersleri: {x}")
    for x in k["sayfalar"]:
        ad = "Kütüphane " + x["id"]; metin = json.dumps(x, ensure_ascii=False).replace('\\"', '"')
        if x["ders"].strip() not in ders: hata.append(ad + ": ders yok")
        if x["durum"] not in ("bekliyor", "onayli"): hata.append(ad + ": durum yanlış")
        if not x["kaynak"] or any(not u.startswith("https://") for _, u in x["kaynak"]): hata.append(ad + ": kaynak eksik")
        for z in x.get("gorsel", []):
            if z["src"].startswith("sekil/"):
                if not re.fullmatch(r"sekil/[\w-]+\.png", z["src"]) or not os.path.exists(z["src"]): hata.append(f"{ad}: görsel yok {z['src']}")
            elif not z["src"].startswith("https://") or not z.get("kredi") or not z.get("url"): hata.append(f"{ad}: görselin kaynağı eksik")
        for i in x["ilgili"] + re.findall(r"\[\[([\w-]+)\|", metin):
            if i not in ids: hata.append(f"{ad}: olmayan sayfaya bağlantı {i}")
        for m in re.finditer(YASAK, metin, re.I): hata.append(f"{ad}: özel bilgi olabilir: {m[0]}")
        for m in ozel(metin): hata.append(f"{ad}: özel bilgi olabilir: {m}")
        for e in re.findall(r"<[^>]*>", metin):
            if not re.fullmatch(r"</?b>", e): hata.append(f"{ad}: izin verilmeyen etiket {e}")
print("\n".join(hata) or f"Tamam: {len(n)} not, son not {n[-1]}")
sys.exit(bool(hata))
