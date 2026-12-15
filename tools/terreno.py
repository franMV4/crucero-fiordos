# Alturas reales (AWS Terrain Tiles, terrarium) -> mallas y texturas del mapa 3D.
#   base   : todo el recorrido (zoom 8)          -> alt.png  mapa.jpg
#   detalle: fiordos del oeste de Noruega (z10)  -> alt2.png mapa2.jpg
# Imprime META (JSON) para pegar en la página.  uso: python terreno.py <cache_tiles> <salida_img>
import sys, os, math, time, json, urllib.request
import numpy as np
from PIL import Image

BASE = dict(z=8, lon0=4.0, lon1=13.3, lat0=53.9, lat1=63.4)
DET = dict(z=10, lon0=4.6, lon1=7.75, lat0=60.55, lat1=63.1)

def mx(lon, z): return (lon + 180) / 360 * 2 ** z * 256
def my(lat, z):
    s = math.sin(math.radians(lat)); return (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * 2 ** z * 256

def load(r, cache):
    os.makedirs(cache, exist_ok=True)
    z = r["z"]; px0, px1, py0, py1 = mx(r["lon0"], z), mx(r["lon1"], z), my(r["lat1"], z), my(r["lat0"], z)
    tx0, tx1, ty0, ty1 = int(px0 // 256), int(px1 // 256), int(py0 // 256), int(py1 // 256)
    H = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), np.float32)
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            f = os.path.join(cache, f"{z}_{tx}_{ty}.png")
            if not os.path.exists(f):
                url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{tx}/{ty}.png"
                for i in range(4):
                    try:
                        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "terrain-map/1.0"}), timeout=60).read(); break
                    except Exception:
                        if i == 3: raise
                        time.sleep(2)
                open(f, "wb").write(data); time.sleep(0.1)
            a = np.asarray(Image.open(f).convert("RGB"), np.float32)
            H[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    x0, y0 = int(px0 - tx0 * 256), int(py0 - ty0 * 256)
    return H[y0:y0 + int(py1 - py0), x0:x0 + int(px1 - px0)], (px0, py0, px1, py1)

def minf(a, n):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = np.min([p[i:i + a.shape[0], j:j + a.shape[1]] for i in range(3) for j in range(3)], axis=0)
    return a

def blur(a, n):  # media 3x3 repetida: borra los bloques de la batimetría de origen
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = sum(p[i:i + a.shape[0], j:j + a.shape[1]] for i in range(3) for j in range(3)) / 9
    return a

def ramp(v, stops):
    xs = np.array([s[0] for s in stops], np.float32); cs = np.array([s[1] for s in stops], np.float32) / 255
    out = np.empty(v.shape + (3,), np.float32)
    for c in range(3): out[..., c] = np.interp(v, xs, cs[:, c])
    return out

def texture(H, r, cw, sea, path, depth=None):
    h, w = H.shape; ch = round(cw * h / w)
    Hs = np.asarray(Image.fromarray(H).resize((cw, ch), Image.BILINEAR), np.float32)
    cell = w / cw * 40075016 / (2 ** r["z"] * 256) * math.cos(math.radians((r["lat0"] + r["lat1"]) / 2))
    gy, gx = np.gradient(np.clip(Hs, 0, None) * 2.2, cell)
    slope = np.arctan(np.hypot(gx, gy)); aspect = np.arctan2(-gx, gy)
    az, el = math.radians(315), math.radians(42)
    shade = np.clip(0.55 + 0.75 * (np.sin(el) * np.cos(slope) + np.cos(el) * np.sin(slope) * np.cos(az - aspect)), 0.45, 1.25)[..., None]
    landc = ramp(Hs, [(0, (176, 190, 146)), (150, (140, 166, 110)), (500, (112, 136, 92)), (900, (138, 136, 112)),
                      (1250, (168, 160, 150)), (1550, (236, 238, 236)), (2200, (255, 255, 255))]) * shade
    D = Hs if depth is None else np.asarray(Image.fromarray(depth).resize((cw, ch), Image.BILINEAR), np.float32)
    waterc = ramp(-D, [(0, (64, 132, 142)), (40, (40, 104, 118)), (200, (26, 78, 92)), (600, (17, 56, 68))])
    img = np.where((Hs > sea)[..., None], landc, waterc)
    Image.fromarray(np.clip(img * 255, 0, 255).astype(np.uint8)).save(path, quality=80, optimize=True, progressive=True)

def heights(H, mw, sea, widen, path):
    h, w = H.shape; mh = round(mw * h / w)
    land = minf(np.where(H > sea, np.clip(H, 0, 2200), 0), widen)
    Image.fromarray((land / 2200 * 255).round().astype(np.uint8)).resize((mw, mh), Image.LANCZOS).save(path, optimize=True)
    return mh

if __name__ == "__main__":
    CACHE, OUT = sys.argv[1], sys.argv[2]
    Hb, bb = load(BASE, CACHE)
    Db = blur(np.minimum(Hb, 0), 10)
    bh = heights(Hb, 384, 0.5, 0, os.path.join(OUT, "alt.png")); texture(Hb, BASE, 2048, 0.5, os.path.join(OUT, "mapa.jpg"), Db)
    Hd, db = load(DET, CACHE)
    s = 2 ** (DET["z"] - BASE["z"]); W, Hh = bb[2] - bb[0], bb[3] - bb[1]
    rect = [(db[0] / s - bb[0]) / W, (db[1] / s - bb[1]) / Hh, (db[2] / s - bb[0]) / W, (db[3] / s - bb[1]) / Hh]
    sub = Db[round(rect[1] * Hb.shape[0]):round(rect[3] * Hb.shape[0]), round(rect[0] * Hb.shape[1]):round(rect[2] * Hb.shape[1])]
    dw = 600; dh = heights(Hd, dw, 2, 2, os.path.join(OUT, "alt2.png")); texture(Hd, DET, 1600, 2, os.path.join(OUT, "mapa2.jpg"), sub)
    print(json.dumps({"aspect": round(Hh / W, 5), "base": [384, bh], "det": [dw, dh], "rect": [round(v, 5) for v in rect],
                      "km": round(W * 40075.016 / 2 ** 16 * math.cos(math.radians(58)))}))
