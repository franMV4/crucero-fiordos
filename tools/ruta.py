# Ruta del barco por agua (A* sobre la rejilla de alturas de terreno.py) -> JSON de puntos (u,v) 0..1
# uso: python ruta.py <cache_tiles>
import sys, os, math, heapq, json
import numpy as np
from PIL import Image

CACHE = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terreno import load, BASE, DET, mx as MX, my as MY
H, bb = load(BASE, CACHE); h, w = H.shape; px0, py0 = bb[0], bb[1]
mx = lambda lon: MX(lon, 8); my = lambda lat: MY(lat, 8)
water = H <= 0.5
# los fiordos solo existen a zoom 10: una celda z8 es agua si al menos 3 de sus 16 subceldas z10 lo son
Hd, db = load(DET, CACHE)
fx, fy = int(round(db[0] / 4 - px0)), int(round(db[1] / 4 - py0))
dh, dw = Hd.shape[0] // 4, Hd.shape[1] // 4
frac = (Hd[:dh * 4, :dw * 4] <= 2).reshape(dh, 4, dw, 4).mean(axis=(1, 3))
water[fy:fy + dh, fx:fx + dw] = frac >= 0.19
# distancia a tierra (en píxeles, tope 12) para ir por el centro del canal
d = np.zeros((h, w), np.float32); cur = water.copy()
for i in range(12):
    d += cur
    p = np.pad(cur, 1, constant_values=False)
    cur = cur & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
cost = 1 + 8 / (1 + d)

def pix(lon, lat): return int(mx(lon) - px0), int(my(lat) - py0)
def snap(p):
    x, y = p
    best = min(((abs(i) + abs(j), x + i, y + j) for i in range(-30, 31) for j in range(-30, 31)
                if 0 <= x + i < w and 0 <= y + j < h and water[y + j, x + i] and d[y + j, x + i] >= 2), default=None)
    assert best, p
    return best[1], best[2]

def astar(a, b):
    nb = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    g = {a: 0}; came = {}; q = [(0, a)]
    while q:
        _, c = heapq.heappop(q)
        if c == b: break
        gc = g[c]
        for dx, dy, s in nb:
            n = (c[0] + dx, c[1] + dy)
            if not (0 <= n[0] < w and 0 <= n[1] < h) or not water[n[1], n[0]]: continue
            ng = gc + s * cost[n[1], n[0]]
            if ng < g.get(n, 1e18):
                g[n] = ng; came[n] = c
                heapq.heappush(q, (ng + 1.2 * math.hypot(b[0] - n[0], b[1] - n[1]), n))
    path = [b]
    while path[-1] != a: path.append(came[path[-1]])
    return path[::-1]

def rdp(pts, eps):
    pts = np.array(pts, np.float64); keep = np.zeros(len(pts), bool); keep[[0, -1]] = True; st = [(0, len(pts) - 1)]
    while st:
        i, j = st.pop()
        if j <= i + 1: continue
        a, b = pts[i], pts[j]; ab = b - a; L = np.hypot(*ab) or 1
        dd = np.abs(ab[0] * (pts[i + 1:j, 1] - a[1]) - ab[1] * (pts[i + 1:j, 0] - a[0])) / L
        k = int(dd.argmax()) + i + 1
        if dd.max() > eps: keep[k] = True; st += [(i, k), (k, j)]
    return pts[keep]

def chaikin(a, n=3):
    for _ in range(n):
        q = a[:-1] * .75 + a[1:] * .25; r = a[:-1] * .25 + a[1:] * .75
        a = np.vstack([a[:1], np.column_stack([q, r]).reshape(-1, 2), a[-1:]])
    return a

def smooth(pts):
    return chaikin(rdp(pts, 1.2))

def _old_smooth(pts, k=4):
    a = np.array(pts, np.float32)
    for _ in range(k):  # media móvil, extremos fijos
        a[1:-1] = (a[:-2] + a[1:-1] * 2 + a[2:]) / 4
    return a

ports = [("Copenhague", 12.625, 55.712), ("Hellesylt", 6.868, 62.087), ("Geiranger", 7.205, 62.103),
         ("Ålesund", 6.152, 62.472), ("Flåm", 7.113, 60.864), ("Kiel", 10.24, 54.45), ("Copenhague", 12.625, 55.712)]
pp = [snap(pix(lon, lat)) for _, lon, lat in ports]
route, idx = [], []
for i in range(len(pp) - 1):
    seg = smooth(astar(pp[i], pp[i + 1]))
    if route: seg = seg[1:]
    idx.append(len(route))
    route.extend(seg.tolist())
idx.append(len(route) - 1)
# reducir a ~1 punto cada 2 px
out, last = [route[0]], route[0]
for p in route[1:]:
    if math.hypot(p[0] - last[0], p[1] - last[1]) >= 1.5 or p == route[-1]: out.append(p); last = p
keep = {tuple(route[i]) for i in idx}
res = {"pts": [[round(x / w, 5), round(y / h, 5)] for x, y in out],
       "ports": [[n, round(pp[i][0] / w, 5), round(pp[i][1] / h, 5)] for i, (n, _, _) in enumerate(ports)]}
print(len(route), "->", len(out), "puntos", file=sys.stderr)
print(json.dumps(res, separators=(",", ":")))
