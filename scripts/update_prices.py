"""Aggiorna i prezzi di higher-lower/data.json con i prezzi di mercato TCGplayer (via TCGCSV).

Lo lancia ogni giorno l'automazione di GitHub (.github/workflows/update-prices.yml).
Scarica i dati una volta sola per esecuzione, come chiedono le regole di TCGCSV.
"""
import json, os, re, sys, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'higher-lower', 'data.json')
SETS = ['OGN', 'OGS', 'SFD', 'UNL', 'VEN', 'RAD']
LOCAL = os.environ.get('LOCAL_TCGCSV_DIR')  # solo per prove: legge file gia' scaricati


def get(path):
    if LOCAL:
        name = {'categories': 'categories.json'}.get(path) or (
            'groups.json' if path.endswith('/groups') else path.split('/')[-2] + '-' + path.split('/')[-1] + '.json')
        with open(os.path.join(LOCAL, name), encoding='utf-8') as f:
            return json.load(f)
    req = urllib.request.Request('https://tcgcsv.com/tcgplayer/' + path, headers={'User-Agent': 'daily-rift-price-update'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


def main():
    with open(DATA, encoding='utf-8-sig') as f:
        data = json.load(f)
    cards = data['cards']
    cid = next(c['categoryId'] for c in get('categories')['results'] if 'Riftbound' in c['name'])
    groups = get(f'{cid}/groups')['results']
    num2id, price = {}, {}
    for abbr in SETS:
        g = next((g for g in groups if g.get('abbreviation') == abbr), None)
        if not g:
            print('set non trovato:', abbr); continue
        gid = g['groupId']
        for p in get(f'{cid}/{gid}/products')['results']:
            n = next((e['value'] for e in p.get('extendedData', []) if e['name'] == 'Number'), None)
            if n:
                num2id[(abbr, n.strip())] = p['productId']
        for x in get(f'{cid}/{gid}/prices')['results']:
            if x.get('marketPrice') is not None:
                price.setdefault(x['productId'], {})[x['subTypeName']] = float(x['marketPrice'])
        print('ok', g['name'])
    updated = changed = 0
    for c in cards:
        m = re.match(r'^([a-z]+)-([0-9a-z]+)(-star)?-(\d+)$', c[0])
        if not m:
            continue
        num = m.group(2) + ('*' if m.group(3) else '') + '/' + m.group(4)
        pp = price.get(num2id.get((m.group(1).upper(), num)), {})
        v = pp.get('Normal') or pp.get('Foil')
        if v:
            v = round(v, 2)
            changed += v != c[8]
            c[8] = v
            updated += 1
    if updated < len(cards) * 0.8:
        sys.exit(f'Aggiornate solo {updated} carte su {len(cards)}: non salvo nulla.')
    data['updated'] = datetime.now(ZoneInfo('Europe/Rome')).strftime('%Y-%m-%d')
    with open(DATA, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print(f'Prezzi letti per {updated} carte, cambiati {changed}. Da 2$ in su: {sum(1 for c in cards if c[8] >= 2)}')


if __name__ == '__main__':
    main()
