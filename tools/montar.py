# Copia las fotos elegidas a site/img, baja en grande las de portada y mete el mapa y los créditos en index.html.
# uso: python -I montar.py <cand> <site> "tema:idx,tema:idx,..."
import sys, os, json, re, time, urllib.request, urllib.parse
from PIL import Image
cand, site, picks = sys.argv[1], sys.argv[2], dict(p.split(":") for p in sys.argv[3].split(","))
HERO = {"geirangerfjord", "nyhavn", "aguila", "artnouveau", "naeroy", "holstentor", "copenhague"}
meta = json.load(open(os.path.join(cand, "meta.json"), encoding="utf-8"))
os.makedirs(os.path.join(site, "img"), exist_ok=True)
imgs, cred, seen = {}, [], set()
for k, i in picks.items():
    f = (i if "_" in i else f"{k}_{i}") + ".jpg"; m = meta[f]; dst = os.path.join(site, "img", k + ".jpg")
    if k in HERO:
        name = m["title"].split(":", 1)[1]
        url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(name) + "?width=1920"
        time.sleep(1.5)
        open(dst, "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "travel-guide-builder/1.0"}), timeout=60).read())
    else:
        Image.open(os.path.join(cand, f)).convert("RGB").save(dst, quality=80, optimize=True)
    im = Image.open(dst)
    if im.width > 1920: im.thumbnail((1920, 1920)); im.save(dst, quality=80, optimize=True)
    imgs[k] = k + ".jpg"
    if m["page"] not in seen:
        seen.add(m["page"])
        cred.append([m["title"].split(":", 1)[1].rsplit(".", 1)[0][:60], m["author"] or "autor en Commons", m["lic"] or "ver licencia", m["page"]])
p = os.path.join(site, "index.html"); s = open(p, encoding="utf-8").read()
s = re.sub(r"/\*IMGS\*/.*?/\*END\*/", lambda _: "/*IMGS*/" + json.dumps(imgs) + "/*END*/", s, flags=re.S)
s = re.sub(r"/\*CRED\*/.*?/\*END\*/", lambda _: "/*CRED*/" + json.dumps(cred, ensure_ascii=False) + "/*END*/", s, flags=re.S)
open(p, "w", encoding="utf-8").write(s)
tot = sum(os.path.getsize(os.path.join(site, "img", f)) for f in os.listdir(os.path.join(site, "img")))
print(len(imgs), "fotos,", tot // 1024, "KB")
