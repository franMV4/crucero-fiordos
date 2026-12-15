# Como fotos.py pero por categorías de Commons (la búsqueda está saturada).
# uso: python -I fotoscat.py <carpeta_cand>
import json, sys, os, re, time, urllib.request, urllib.parse, urllib.error, html
OUT = sys.argv[1]
UA = {"User-Agent": "travel-guide-builder/1.0 (personal use)"}
C = {
 "sirenita": ["The Little Mermaid (statue)", "The Little Mermaid (Copenhagen)"],
 "sietehermanas": ["Seven Sisters (waterfall)", "Dei sju systrene", "De syv søstre"],
 "geirangerfjord": ["Geirangerfjorden"], "dalsnibba": ["Dalsnibba"],
 "kayakgei": ["Sea kayaking in Norway", "Kayaking in Norway"], "rib": ["Rigid-hulled inflatable boats in Norway"],
 "zipline": ["Zip lines in Norway", "Zip-lines in Norway"], "ebike": ["Ørnevegen", "Geiranger"],
 "storseter": ["Storseterfossen"], "aksla": ["Aksla", "Fjellstua (Ålesund)", "Views from Aksla"],
 "artnouveau": ["Brosundet", "Art Nouveau architecture in Ålesund"], "atlanterhav": ["Atlanterhavsparken"],
 "hjorund": ["Hjørundfjorden"], "vigra": ["Vigra", "Giske"], "gudbrandsjuvet": ["Gudbrandsjuvet"],
 "muldal": ["Muldalsfossen"], "signalen": ["Sukkertoppen (Ålesund)", "Sukkertoppen"],
 "ferrata": ["Via ferratas in Norway", "Via ferrata in Norway"], "skodje": ["Skodje bru", "Skodje"],
 "bici": ["Cycling in Norway"], "naeroy": ["Nærøyfjorden"], "stegastein": ["Stegastein"],
 "borgund": ["Borgund Stave Church"], "stalheim": ["Stalheimskleiva", "Stalheim"], "undredal": ["Undredal"],
 "vikingvalley": ["Njardarheimr", "Gudvangen"], "rallarvegen": ["Rallarvegen"], "aurland": ["Aurlandsfjorden"],
 "otternes": ["Otternes"], "kayakflam": ["Kayaking in Norway", "Gudvangen"], "flam": ["Flåm", "Port of Flåm"],
 "holstentor": ["Holstentor"], "elbphil": ["Elbphilharmonie"], "kiel": ["Kieler Förde"],
 "laboe": ["Marine-Ehrenmal Laboe", "Laboe"], "kielbici": ["Schilksee", "Falckenstein (Kiel)"],
 "copenhague": ["Christiansborg Palace", "Nyhavn"], "artnouveau2": ["Jugendstilsenteret"],
 "kjosfossen": ["Kjosfossen"], "fjordsenter": ["Norsk Fjordsenter", "Geiranger"],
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
