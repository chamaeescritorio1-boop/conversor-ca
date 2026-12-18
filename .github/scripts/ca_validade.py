# Gera ca_validade.json (CA -> "dd/mm/aaaa|situação") a partir das bases de calçados e luvas, para o
# alerta de CA vencendo do Sistema Chamae (Pós-venda). Arquivo pequeno: o Sistema não precisa baixar as bases inteiras.
import json
out = {}
for f in ['caepi.json', 'caepi_luvas.json', 'caepi_outros.json']:
    try:
        base = json.load(open(f, encoding='utf-8'))
    except FileNotFoundError:
        continue
    for x in base:
        c = str(x.get('c') or '').strip()
        if c and x.get('v'):
            out[c] = f"{x['v']}|{(x.get('s') or '')[:1]}"
json.dump(out, open('ca_validade.json', 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
print('ca_validade.json:', len(out), 'CAs')
