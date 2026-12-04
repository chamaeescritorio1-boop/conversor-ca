# Miniatura local (img_ca/CA.jpg) das fotos que o enriquecer.py trouxe do consultaca e ainda só têm link.
import json, os, sys, io, time, urllib.request
from PIL import Image
os.makedirs('img_ca', exist_ok=True); n = 0; lim = int(os.environ.get('LIMIT', '800'))
for p in ('caepi_fotos.json', 'caepi_luvas_fotos.json'):
    F = json.load(open(p))
    for c, l in F.items():
        if n >= lim: break
        if not l or any(not u.startswith('http') for u in l): continue
        try:
            b = urllib.request.urlopen(urllib.request.Request(l[0], headers={'User-Agent': 'Mozilla/5.0', 'Referer': f'https://consultaca.com/{c}'}), timeout=20).read()
            im = Image.open(io.BytesIO(b)).convert('RGB'); im.thumbnail((420, 420)); im.save(f'img_ca/{c}.jpg', 'JPEG', quality=72, optimize=True)
            l.insert(0, f'img_ca/{c}.jpg'); n += 1
        except Exception as e:
            print('img', c, e, file=sys.stderr)
        time.sleep(0.6)
    json.dump(F, open(p, 'w'), separators=(',', ':'))
print(n, 'miniaturas', file=sys.stderr)
