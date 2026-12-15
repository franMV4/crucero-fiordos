# Busca en Wikimedia Commons 3 candidatas por tema y las baja a 960 px.
# uso: python -I fotos.py <carpeta_salida>
import json, sys, os, re, time, urllib.request, urllib.parse, html

OUT = sys.argv[1]
UA = {"User-Agent": "travel-guide-builder/1.0 (personal use)"}
Q = {
 "nyhavn": "Nyhavn Copenhagen", "sirenita": "Little Mermaid statue Copenhagen",
 "sietehermanas": "Seven Sisters waterfall Geirangerfjord", "geirangerfjord": "Geirangerfjord cruise ship",
 "hellesylt": "Hellesylt", "briksdal": "Briksdalsbreen", "dalsnibba": "Dalsnibba Geirangerfjord view",
 "aguila": "Ørnesvingen Geiranger", "kayakgei": "kayak Geirangerfjord", "rib": "RIB boat fjord Norway",
 "fjordsenter": "Geiranger village church", "zipline": "zipline Norway fjord", "ebike": "Geiranger road serpentine",
 "storseter": "Storseterfossen", "aksla": "Ålesund from Aksla", "artnouveau": "Ålesund Brosundet Art Nouveau",
 "alnes": "Alnes fyr", "atlanterhav": "Atlanterhavsparken Ålesund", "hjorund": "Hjørundfjorden",
 "sunnmore": "Sunnmøre museum", "vigra": "Vigra Giske coast", "gudbrandsjuvet": "Gudbrandsjuvet",
 "muldal": "Muldalsfossen", "signalen": "Sukkertoppen Ålesund", "rollo": "Viking ship replica Norway",
 "ferrata": "via ferrata Norway", "skodje": "Skodje bru", "bici": "cycling coast Norway road",
 "flamsbana": "Flåmsbana train", "kjosfossen": "Kjosfossen", "naeroy": "Nærøyfjorden",
 "stegastein": "Stegastein viewpoint", "borgund": "Borgund stave church", "stalheim": "Stalheimskleiva",
 "undredal": "Undredal", "vikingvalley": "Njardarheimr Gudvangen", "rallarvegen": "Rallarvegen cycling",
 "aurland": "Aurlandsfjorden", "otternes": "Otternes", "kayakflam": "kayak Nærøyfjord",
 "flam": "Flåm village harbour", "holstentor": "Holstentor Lübeck", "elbphil": "Elbphilharmonie Hamburg",
 "kiel": "Kieler Förde Kiel", "laboe": "Laboe Marine-Ehrenmal", "kielbici": "Kiel coast beach Schilksee",
 "copenhague": "Copenhagen Christiansborg panorama",
}
def get(url):
    for t in range(5):
        time.sleep(3)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(20 * (t + 1))
    raise RuntimeError("429 persistente")
def clean(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()
mp = os.path.join(OUT, "meta.json")
meta = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {}
os.makedirs(OUT, exist_ok=True)
for key, q in Q.items():
    if any(k.startswith(key + "_") for k in meta): continue
    p = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": "6",
         "gsrsearch": q + " filetype:bitmap", "gsrlimit": "25", "prop": "imageinfo",
         "iiprop": "url|size|mime|extmetadata", "iiurlwidth": "960"}
    try:
        for t in range(6):
            d = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)))
            if "error" not in d: break
            time.sleep(30 * (t + 1))
        else:
            print(key, "ERR ocupado", flush=True); continue
    except Exception as e:
        print(key, "ERR", e); continue
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 99))
    n = 0
    for pg in pages:
        ii = (pg.get("imageinfo") or [{}])[0]
        if ii.get("mime") != "image/jpeg" or ii.get("width", 0) < 1000 or ii.get("width", 0) < ii.get("height", 1) * 1.1:
            continue
        em = ii.get("extmetadata", {})
        f = f"{key}_{n}.jpg"
        try:
            open(os.path.join(OUT, f), "wb").write(get(ii["thumburl"]))
        except Exception as e:
            print(key, "img ERR", e); continue
        meta[f] = {"title": pg["title"], "page": ii.get("descriptionurl"),
                   "author": clean(em.get("Artist", {}).get("value"))[:80],
                   "lic": clean(em.get("LicenseShortName", {}).get("value"))}
        n += 1
        if n == 3: break
    print(key, n, flush=True)
    json.dump(meta, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
