# Base enriquecida (Victor 04/12): junta na base do MTE o que só o consultaca traz.
# - campo "o": ensaios da Observação em códigos curtos (calçado: 200J SI A E SRC FO WRU CR HRO HI CI M AN P QUIM C;
#   luva: EN388=4X44FP EN407=X2XXXX EN511=XX1 Q=J6K6L3 T374=A BIO ISOL)
# - situação/validade mais novas, CAs novos (calçados e luvas) e fotos.
# Uso: python3 .github/scripts/enriquecer.py  (lê analise/consultaca_detalhes.json e analise/consultaca.json)
import json, re, os, sys, unicodedata
norm = lambda s: unicodedata.normalize('NFD', s or '').encode('ascii', 'ignore').decode().upper()
FOOT = re.compile(r'CALCADO|BOTA|BOTINA|SAPATO|TENIS|SANDALIA|TAMANCO|COTURNO|GALOCHA|BABUCHE')
GLOVE = re.compile(r'LUVA|MANGOTE|DEDEIRA|CREME PROTETOR')
QUIM = {'METANOL': 'A', 'ACETONA': 'B', 'ACETONITRIL': 'C', 'DICLOROMETANO': 'D', 'DISSULFETO DE CARBONO': 'E', 'TOLUENO': 'F',
        'DIETILAMINA': 'G', 'TETRA': 'H', 'ACETATO DE ETILA': 'I', 'HEPTANO': 'J', 'HIDROXIDO DE SODIO': 'K', 'ACIDO SULFURICO': 'L',
        'ACIDO NITRICO': 'M', 'ACIDO ACETICO': 'N', 'HIDROXIDO DE AMONI': 'O', 'PEROXIDO DE HIDROGENIO': 'P', 'ACIDO FLUORIDRICO': 'S',
        'FORMALDEIDO': 'T', 'ISOPROPANOL': 'Q', 'HIPOCLORITO': 'R'}

def tags_calcado(obs):
    t = norm(obs); cods = set(re.findall(r'\(([A-Z0-9]{1,4})\)', t)); o = []
    def add(k, cond):
        if cond and k not in o: o.append(k)
    add('200J', re.search(r'200 ?J\b', t)); add('100J', re.search(r'100 ?J\b', t))
    add('SI', 'SI' in cods or 'OI' in cods or re.search(r'ISOLANTE ELETRIC|PROPRIEDADES DE ISOLANTE', t))
    add('C', re.search(r'CONDUTIV', t)); add('A', 'A' in cods or 'F2A' in cods or re.search(r'ANTIESTAT', t))
    add('E', 'E' in cods or re.search(r'ABSORCAO DE ENERGIA', t))
    for k in ('SRA', 'SRB', 'SRC'): add(k, k in cods)
    add('SR', 'SR' in cods and not any(k in o for k in ('SRA', 'SRB', 'SRC')))
    add('FO', 'FO' in cods or re.search(r'OLEO COMBUSTIVEL|RESISTENTE AO OLEO', t))
    add('WRU', 'WRU' in cods or 'WPA' in cods or re.search(r'PENETRACAO E (A )?ABSORCAO DE AGUA', t)); add('WR', 'WR' in cods)
    add('CR', 'CR' in cods or re.search(r'CABEDAL RESISTENTE (E )?AO CORTE', t))
    add('HRO', 'HRO' in cods or re.search(r'CONTATO COM CALOR', t))
    add('HI', any(re.fullmatch(r'HI\d?', k) for k in cods) or re.search(r'ISOLAMENTO (RESISTENTE )?(AO|CONTRA O) CALOR', t))
    add('CI', 'CI' in cods or re.search(r'ISOLAMENTO (AO|CONTRA O) FRIO|E AO FRIO', t))
    add('M', re.search(r'METATARSO', t)); add('AN', re.search(r'TORNOZELO', t)); add('P', re.search(r'PERFURA', t))
    add('QUIM', re.search(r'REAGENTES QUIMICOS|PRODUTOS QUIMICOS|QUIMICOS:', t))
    return ' '.join(o)

def tags_luva(obs, normas):
    t = norm(obs); n = norm(normas); o = []
    m = re.search(r'\b([0-5X]{4}(?:[A-FX])?P?)\s+(?:PARA|SEGUNDO|DE ACORDO COM)?\s*(?:A\s+)?(?:NORMA\s+)?(?:BS |DIN |ABNT NBR )?(?:EN|ISO) ?388', t) \
        or re.search(r'DESEMPENHO\s*:?\s*"?([0-5X]{4}(?:[A-FX])?P?)\b', t)
    if m: o.append('EN388=' + m.group(1))
    m = re.search(r'\b([0-4X]{6})\s+PARA\s+(?:A\s+)?(?:BS |DIN )?EN ?407', t)
    if m: o.append('EN407=' + m.group(1))
    m = re.search(r'\b([0-4X]{3})\s+PARA\s+(?:A\s+)?(?:BS |DIN )?EN ?511', t)
    if m: o.append('EN511=' + m.group(1))
    m = re.search(r'TIPO ([ABC])\b[^.]{0,40}374', t)
    if m: o.append('T374=' + m.group(1))
    i = t.find('PERMEACAO')
    if i >= 0:
        q = {}
        for lv, nm in re.findall(r'\b([0-6])\s*-\s*([A-Z][A-Z0-9 %,-]{2,40}?)(?=;|\.|$)', t[i:i + 1500]):
            for k, l in QUIM.items():
                if k in nm and l not in q: q[l] = lv
        if q: o.append('Q=' + ''.join(l + q[l] for l in sorted(q)))
    if re.search(r'374-5|MICRO-?ORGANISMOS|VIRUS|BACTERIA', t + ' ' + n): o.append('BIO')
    if re.search(r'ISOLANTE|60903|TENSAO MAXIMA', t + ' ' + n): o.append('ISOL')
    return ' '.join(o)

def campo(t, a, bs):
    i = t.find(a)
    if i < 0: return ''
    j = min([k for k in (t.find(b, i + len(a)) for b in bs) if k > 0] or [len(t)])
    return t[i + len(a):j].strip()

def ler_pagina(c, v):
    t = v['t']; m = re.search(r'\nCA (\d+) - (.+) - (.+?)\n', t)
    if not m or 'Descrição Completa' not in t: return None
    ap = campo(t, 'Aprovado Para:\n', ['\nObservação', '\nLaudos'])
    return dict(c=c, v=(re.search(r'Validade:\n(\d\d/\d\d/\d{4})', t) or [None, ''])[1], s=(re.search(r'Situação:\n(\S+)', t) or [None, ''])[1],
                f=m.group(3).strip(), n=m.group(2).strip(), d=campo(t, 'Descrição Completa\n', ['\nFabricante\n']) + (' | Aprovado para: ' + ap if ap else ''),
                r='', cor=campo(t, 'Cor:\n', ['\nAprovado Para']).strip(), obs=campo(t, 'Observação:\n', ['\nLaudos', '\nNormas']),
                normas=campo(t, 'Normas\n', ['\nHistórico']), img=v.get('img') or [])

def main():
    det = json.load(open('analise/consultaca_detalhes.json'))
    pags = json.load(open('analise/consultaca.json')) if os.path.exists('analise/consultaca.json') else {}
    cal, luv = json.load(open('caepi.json')), json.load(open('caepi_luvas.json'))
    fc, fl = json.load(open('caepi_fotos.json')), json.load(open('caepi_luvas_fotos.json'))
    idx = {}
    for lst, g in ((cal, 'C'), (luv, 'L')):
        for x in lst: idx[x['c']] = (x, g)
    novos = {'C': 0, 'L': 0}; st = {'o': 0, 's': 0, 'f': 0}
    for c, v in pags.items():
        p = ler_pagina(c, v)
        if not p or c in idx or not p['s']: continue
        k = norm(p['n']) + ' ' + norm(p['d'][:80])
        g = 'C' if FOOT.search(k) else 'L' if GLOVE.search(k) else None
        if not g: continue
        x = {kk: p[kk] for kk in ('c', 'v', 's', 'f', 'n', 'd', 'r', 'cor')}
        (cal if g == 'C' else luv).append(x); idx[c] = (x, g); novos[g] += 1
        det.setdefault(c, {'obs': p['obs'], 'normas': p['normas'], 'img': p['img'], 's': p['s'], 'v': p['v']})
    for c, dd in det.items():
        if c not in idx: continue
        x, g = idx[c]
        o = tags_calcado(dd.get('obs', '')) if g == 'C' else tags_luva(dd.get('obs', ''), dd.get('normas', ''))
        if o: x['o'] = o; st['o'] += 1
        if dd.get('s') and dd.get('v') and (dd['s'], dd['v']) != (x['s'], x['v']):
            x['s'], x['v'] = dd['s'], dd['v']; st['s'] += 1
        F = fc if g == 'C' else fl
        urls = ['https://consultaca.com' + u if u.startswith('/') else u for u in dd.get('img') or []]
        if urls:
            old = F.get(c) or []; loc = [u for u in old if not u.startswith('http')]
            nv = loc + list(dict.fromkeys(urls + [u for u in old if u.startswith('http')]))[:4]
            if nv != old: F[c] = nv; st['f'] += 1
    cal.sort(key=lambda x: int(x['c'])); luv.sort(key=lambda x: int(x['c']))
    for p, d in (('caepi.json', cal), ('caepi_luvas.json', luv)):
        json.dump(d, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    for p, d in (('caepi_fotos.json', fc), ('caepi_luvas_fotos.json', fl)):
        json.dump(d, open(p, 'w'), separators=(',', ':'))
    print('novos', novos, 'tags', st['o'], 'situação/validade', st['s'], 'fotos', st['f'], file=sys.stderr)

if __name__ == '__main__':
    main()
