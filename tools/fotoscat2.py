# Como fotos.py pero por categorías de Commons (la búsqueda está saturada).
# uso: python -I fotoscat.py <carpeta_cand>
import json, sys, os, re, time, urllib.request, urllib.parse, urllib.error, html
OUT = sys.argv[1]
UA = {"User-Agent": "travel-guide-builder/1.0 (personal use)"}
C = {
 "sietehermanas": ["Seven Sisters Waterfall", "Seven Sisters waterfall (Norway)", "Knivsflå"],
 "borgund": ["Borgund stavkyrkje", "Borgund Stave Church exterior", "Borgund stave church"],
 "kiel": ["Port of Kiel", "Kiel harbour", "Kiellinie"],
 "storseter": ["Storsæterfossen", "Storseterfossen waterfall"],
 "artnouveau": ["Ålesund city centre", "Buildings in Ålesund"],
}
def get(url):
    for t in range(6):
        time.sleep(2)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(20 * (t + 1))
    raise RuntimeError("429")
clean = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()
mp = os.path.join(OUT, "meta.json")
meta = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {}
for key, cats in C.items():
    have = sum(1 for k in meta if re.fullmatch(re.escape(key) + r"_\d+\.jpg", k))
    if have >= 2: continue
    ok = []
    for cat in cats:
        p = {"action": "query", "format": "json", "generator": "categorymembers", "gcmtitle": "Category:" + cat,
             "gcmtype": "file", "gcmlimit": "60", "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": "960"}
        try:
            d = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)))
        except Exception as e:
            print(key, cat, "ERR", e, flush=True); continue
        pages = list(d.get("query", {}).get("pages", {}).values())
        ok += [pg for pg in pages if (pg.get("imageinfo") or [{}])[0].get("mime") == "image/jpeg"
               and pg["imageinfo"][0].get("width", 0) >= 1200 and pg["imageinfo"][0]["width"] >= pg["imageinfo"][0].get("height", 1) * 1.15]
        if len(ok) >= 3: break
    # repartidas por la categoría, no las tres primeras del alfabeto
    picks = [ok[int(i * len(ok) / 3)] for i in range(3)] if len(ok) >= 3 else ok
    n = have
    for pg in picks:
        ii = pg["imageinfo"][0]; em = ii.get("extmetadata", {}); f = f"{key}_{n}.jpg"
        try:
            open(os.path.join(OUT, f), "wb").write(get(ii["thumburl"]))
        except Exception as e:
            print(key, "img ERR", e, flush=True); continue
        meta[f] = {"title": pg["title"], "page": ii.get("descriptionurl"),
                   "author": clean(em.get("Artist", {}).get("value"))[:80], "lic": clean(em.get("LicenseShortName", {}).get("value"))}
        n += 1
    print(key, n, flush=True)
    json.dump(meta, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
