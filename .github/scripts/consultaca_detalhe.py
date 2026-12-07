# Análise global (Victor 04/12): lê a página do consultaca de cada CA e guarda os campos que a base do MTE não traz (Observação com ensaios, Normas, fotos)
import urllib.request, re, html, json, sys, time, os
part, parts = int(sys.argv[1]), int(sys.argv[2])
cas = open('.github/consultaca_todos.txt').read().split()
cas = [c for i, c in enumerate(cas) if i % parts == part]
def campo(t, a, bs):
    i = t.find(a)
    if i < 0: return ''
    j = min([k for k in (t.find(b, i + len(a)) for b in bs) if k > 0] or [len(t)])
    return t[i + len(a):j].strip()
out = {}; t0 = time.time()
for c in cas:
    try:
        r = urllib.request.Request(f'https://consultaca.com/{c}', headers={'User-Agent': 'Mozilla/5.0 (Chamae conversor-ca; contato chamaeescritorio1)'})
        h = urllib.request.urlopen(r, timeout=25).read().decode('utf-8', 'ignore')
        imgs = list(dict.fromkeys(re.findall(r'/files/fotos_ca/[\w.-]+\.(?:jpe?g|png|webp)', h, re.I)))
        b = re.sub(r'(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>', ' ', h)
        b = re.sub(r'(?i)<br\s*/?>|</(p|div|li|tr|h\d|dt|dd|td|th)>', '\n', b); b = re.sub(r'<[^>]+>', ' ', b); b = html.unescape(b)
        b = '\n'.join(re.sub(r'[ \t\xa0]+', ' ', l).strip() for l in b.split('\n')); b = re.sub(r'\n{2,}', '\n', b)
        out[c] = {'obs': campo(b, 'Observação:\n', ['\nLaudos', '\nNormas', '\nHistórico']), 'normas': campo(b, 'Normas\n', ['\nHistórico']),
                  'lab': campo(b, 'Razão Social:\n', ['\n']) if 'Laudos' in b else '', 'img': imgs[:4],
                  's': (re.search(r'Situação:\n(\S+)', b) or [None, ''])[1], 'v': (re.search(r'Validade:\n(\d\d/\d\d/\d{4})', b) or [None, ''])[1]}
    except Exception as e:
        print(c, e, file=sys.stderr)
    time.sleep(1.5)
    if time.time() - t0 > 5.3 * 3600: break
json.dump(out, open(f'det_{part}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'de', len(cas), file=sys.stderr)
