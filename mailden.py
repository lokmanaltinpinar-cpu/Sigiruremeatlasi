"""Günlük not mailinden ekler.json ve şekilleri üretir: İngilizce metin, makale, öneri, sınav, vaka.
Kullanım: python3 -I mailden.py <get_thread sonucunun kaydedildiği dosya> [mailin PDF eki]
PDF için pymupdf gerekir (pip install pymupdf). Aynı gün yeniden çalıştırılırsa o günün kaydı yenilenir."""
import html, json, os, re, sys
from urllib.parse import parse_qs, urlsplit
KOK = os.path.dirname(os.path.abspath(__file__)); HEDEF = os.path.join(KOK, "ekler.json")
AY = dict(Ocak=1, Şubat=2, Mart=3, Nisan=4, Mayıs=5, Haziran=6, Temmuz=7, Ağustos=8, Eylül=9, Ekim=10, Kasım=11, Aralık=12)
d = json.JSONDecoder().raw_decode(open(sys.argv[1], encoding="utf-8").read().lstrip())[0]
ms = [m for m in d["messages"] if "SENT" in m.get("labelIds", []) and re.match(r"Sığır Üreme Notları – \d", m["subject"])]
if not ms: sys.exit("Durduruldu: dosyada günlük not maili yok")
m = re.search(r"(\d+) (\w+) (\d{4})$", ms[-1]["subject"].strip()); tarih = f"{m[3]}-{AY[m[2]]:02d}-{int(m[1]):02d}"
def baglanti(u):
    q = urlsplit(u)
    if q.netloc.endswith("google.com") and q.path == "/url": u = parse_qs(q.query)["q"][0]
    return re.sub(r"%25(?=[0-9A-Fa-f]{2})", "%", u)
def metin(s):
    s = s.strip()
    # kayıt programının adını çıkar, işletmeye bağlanan cümleyi at
    s = re.sub(r"Farm\s*360[’']?[a-zçğıöşü]*\s+bakılacak", "Bakılacak", s); s = re.sub(r"\s+in Farm\s*360", "", s)
    s = " ".join(c for c in re.split(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ“*])", s) if not re.search(r"Farm\s*360|kendi sürü|your own herd|işletmen", c, re.I))
    for a, b in [("abancanın","istolenin"),("abancayı","istoleyi"),("abancaya","istoleye"),("abancada","istolede"),("abancası","istolesi"),("abanca","istole")]:
        s = s.replace("T"+a, "P"+b).replace("t"+a, "p"+b)
    L = []
    def al(m):
        u = baglanti(html.unescape(m[2])); L.append(u if u.startswith("https://") and not re.search(r'["\s<>]', u) else ""); return f"\x01{len(L)-1}\x02{m[1]}\x03"
    s = re.sub(r"\[([^\]]+)\]\((https?://(?:[^\s()]|\([^\s()]*\))+)\)", al, s)
    s = html.escape(html.unescape(s), quote=False)
    s = re.sub(r"\*+([^*]+)\*+", r"<b>\1</b>", s).replace("*", "")
    return re.sub(r"\x01(\d+)\x02(.*?)\x03", lambda m: f'<a href="{html.escape(L[int(m[1])])}">{m[2]}</a>' if L[int(m[1])] else m[2], s)
def tur(b):
    k = b.replace("İ", "i").lower()
    for w, t, l in [("makale","makale","tr"),("article","makale","en"),("cevap","cevap","tr"),("answer","cevap","en"),("sınav","sinav","tr"),("quiz","sinav","en"),("vaka değer","vakadeg","tr"),("vaka","vaka","tr"),("öneri","oneri","tr"),("suggestion","oneri","en")]:
        if w in k: return t, l
g = {"tarih": tarih, "en": [], "makale": {}, "oneri": {}, "sinav": {}, "cevap": {}, "vaka": {}, "vakadeg": {}, "sekil": []}
gorulen, sekilli, hedef, turkce = {}, [], None, None
for s in ms[-1]["plaintextBody"].split("\n"):
    h = re.match(r"#{2,4}\s+(.*)", s)
    if h:
        b = h[1].strip().strip("*"); n = re.match(r"(\d+)\.\s+(.*)", b); hedef = turkce = None
        if n:
            k = int(n[1]); gorulen[k] = gorulen.get(k, 0) + 1
            if gorulen[k] == 2: g["en"].append({"n": k, "t": re.sub("<[^>]+>", "", metin(n[2])), "p": []}); hedef = g["en"][-1]["p"]
            else: turkce = k
        elif tur(b): t, l = tur(b); hedef = g[t].setdefault(l, [])
        continue
    d0 = s.strip().strip("*").strip()
    if turkce and re.match(r"Şekil PDF", d0): sekilli.append(turkce)
    if hedef is None or not d0 or re.match(r"(TÜRKÇE|ENGLISH|English|Türkçe)$|#|(Kategori|Category|Aşama|Stage|Şekil PDF|The figure is|Figure in|Figure:|Cevaplar en sonda)", d0): continue
    if re.fullmatch(r"-{3,}|_{3,}", d0): continue
    x = metin(s)
    if x: hedef.append(x)
if len(sys.argv) > 2:
    import pymupdf as fitz
    pdf = fitz.open(sys.argv[2]); son = None; os.makedirs(os.path.join(KOK, "sekil"), exist_ok=True)
    for sf in pdf:
        o = [(b[1], "m", b[4]) for b in sf.get_text("blocks") if b[6] == 0]
        for im in sf.get_images(full=True):
            for r in sf.get_image_rects(im[0]):
                if r.width > 150 and r.height > 80: o.append((r.y0, "r", im[0], r))
        o.sort(key=lambda a: a[0])
        for i, a in enumerate(o):
            if a[1] == "m":
                q = re.match(r"\s*(\d+)\.\s+\w", a[2])
                if q and int(q[1]) in gorulen: son = int(q[1])
            elif son:
                ad = f"sekil/{tarih}-{son}{'' if not any(z['n']==son for z in g['sekil']) else 'b'}.png"
                fitz.Pixmap(fitz.csRGB, fitz.Pixmap(pdf, a[2])).save(os.path.join(KOK, ad))
                alt = next((re.sub(r"\s+", " ", b[2]).strip() for b in o[i+1:i+3] if b[1] == "m" and re.search(r"Temsili|Kaynak|Şekil", b[2])), "")
                g["sekil"].append({"n": son, "dosya": ad, "alt": html.escape(alt, quote=False)[:400]})
    for n in sekilli:  # iki nota ortak şekil
        if not any(z["n"] == n for z in g["sekil"]):
            e = [z for z in g["sekil"] if z["n"] < n]
            if e: g["sekil"].append({**e[-1], "n": n})
g = {k: v for k, v in g.items() if v}
j = json.load(open(HEDEF, encoding="utf-8")) if os.path.exists(HEDEF) else {"surum": 1, "gunler": []}
if "sekil" not in g: g.update({"sekil": x["sekil"] for x in j["gunler"] if x["tarih"] == tarih and "sekil" in x})
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import terim
g = terim.gez(g, ureme=True, dogum=False)
j["gunler"] = sorted([x for x in j["gunler"] if x["tarih"] != tarih] + [g], key=lambda x: x["tarih"])
json.dump(j, open(HEDEF, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(tarih, "| Türkçe not", len(gorulen), "| İngilizce", len(g.get("en", [])), "| şekil", [z["n"] for z in g.get("sekil", [])], "beklenen", sekilli, "| bölümler", [k for k in g if k not in ("tarih", "en", "sekil")])
