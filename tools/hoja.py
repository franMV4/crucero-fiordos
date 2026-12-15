# Hoja de contactos: una fila por tema con sus candidatas, para elegir a ojo.
# uso: python -I hoja.py <carpeta_cand> <salida.jpg> [tema1,tema2,...]
import sys, os, re
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
want = sys.argv[3].split(",") if len(sys.argv) > 3 else None
files = sorted(f for f in os.listdir(src) if f.endswith(".jpg"))
keys = []
for f in files:
    k = re.sub(r"_\d+\.jpg$", "", f)
    if k not in keys and (not want or k in want): keys.append(k)
W, H = 240, 150
sheet = Image.new("RGB", (W * 3 + 130, H * len(keys)), "white")
d = ImageDraw.Draw(sheet)
for r, k in enumerate(keys):
    d.text((4, r * H + 60), k, fill="black")
    for i in range(3):
        p = os.path.join(src, f"{k}_{i}.jpg")
        if os.path.exists(p):
            im = Image.open(p).convert("RGB"); im.thumbnail((W - 4, H - 4))
            sheet.paste(im, (130 + i * W, r * H))
            d.text((132 + i * W, r * H + 2), str(i), fill="yellow")
sheet.save(out, quality=80)
print(len(keys), "temas")
