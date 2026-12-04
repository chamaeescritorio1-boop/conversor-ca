# Base semanal pelo consultaca (Victor 04/12): a base do MTE parou em 16/10 e não traz a Observação (ensaios).
# 1) CAs novos: lê os números depois do maior conhecido até 80 seguidos sem página;
# 2) relê os CAs válidos (calçados e luvas) mais antigos, ~1/4 por semana (situação, validade, ensaios, fotos);
# 3) baixa miniatura das fotos que ainda não têm cópia local. Depois rode enriquecer.py.
import urllib.request, re, html, json, sys, time, os, io, datetime
ROOT = 'https://consultaca.com/'
UA = {'User-Agent': 'Mozilla/5.0 (Chamae conversor-ca; contato chamaeescritorio1)'}
hoje = datetime.date.today().isoformat(); t0 = time.time()
LIM = float(os.environ.get('HORAS', '4.5')) * 3600

def pagina(c):
    h = urllib.request.urlopen(urllib.request.Request(ROOT + str(c), headers=UA), timeout=25).read().decode('utf-8', 'ignore')
    imgs = list(dict.fromkeys(re.findall(r'/files/fotos_ca/[\w.-]+\.(?:jpe?g|png|webp)', h, re.I)))
    b = re.sub(r'(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>', ' ', h)
    b = re.sub(r'(?i)<br\s*/?>|</(p|div|li|tr|h\d|dt|dd|td|th)>', '\n', b); b = re.sub(r'<[^>]+>', ' ', b); b = html.unescape(b)
    b = '\n'.join(re.sub(r'[ \t\xa0]+', ' ', l).strip() for l in b.split('\n')); b = re.sub(r'\n{2,}', '\n', b)
    L = b.split('\n'); L = [l for k, l in enumerate(L) if not (l.endswith('comprar') or (k + 1 < len(L) and L[k + 1].endswith('comprar')))]
    return '\n'.join(L), imgs

def campo(t, a, bs):
    i = t.find(a)
    if i < 0: return ''
    j = min([k for k in (t.find(b, i + len(a)) for b in bs) if k > 0] or [len(t)])
    return t[i + len(a):j].strip()

def detalhe(b, imgs):
    return {'obs': campo(b, 'Observação:\n', ['\nLaudos', '\nNormas', '\nHistórico']), 'normas': campo(b, 'Normas\n', ['\nHistórico']),
            'lab': campo(b, 'Razão Social:\n', ['\n']) if 'Laudos' in b else '', 'img': imgs[:4],
            's': (re.search(r'Situação:\n(\S+)', b) or [None, ''])[1], 'v': (re.search(r'Validade:\n(\d\d/\d\d/\d{4})', b) or [None, ''])[1], 'ts': hoje}

DP, PP = 'analise/consultaca_detalhes.json', 'analise/consultaca.json'
det = json.load(open(DP)); pags = json.load(open(PP)) if os.path.exists(PP) else {}
base = {x['c']: x for f in ('caepi.json', 'caepi_luvas.json') for x in json.load(open(f))}
st = {'novos': 0, 'relidos': 0, 'fotos': 0, 'erros': 0}

# 1) CAs novos
n = max(int(c) for c in list(base) + list(pags) + list(det)) + 1; falta = 0
while falta < 80 and time.time() - t0 < LIM:
    c = str(n); n += 1
    try:
        b, imgs = pagina(c)
        if f'\nCA {c} - ' in b and 'Descrição Completa' in b:
            pags[c] = {'img': imgs[:6], 't': b[:15000]}; det[c] = detalhe(b, imgs); st['novos'] += 1; falta = 0
        else: falta += 1
    except Exception as e:
        falta += 1
    time.sleep(1.2)

# 2) reler os válidos mais antigos
val = [c for c, x in base.items() if (x.get('s') or '').upper().startswith('V\u00c1LIDO') or (x.get('s') or '').upper() == 'VALIDO']
val.sort(key=lambda c: (det.get(c, {}).get('ts', '2026-12-04') if c in det else '0000'))
for c in val[:int(os.environ.get('RELER', '2200'))]:
    if time.time() - t0 > LIM: break
    try:
        b, imgs = pagina(c)
        if 'Descrição Completa' in b: det[c] = detalhe(b, imgs); st['relidos'] += 1
    except Exception as e:
        st['erros'] += 1
    time.sleep(1.2)

json.dump(det, open(DP, 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(pags, open(PP, 'w'), ensure_ascii=False)
print(st, 'último número lido', n - 1, file=sys.stderr)
