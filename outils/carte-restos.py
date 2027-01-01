#!/usr/bin/env python3
"""Carte des restos sans gluten : OpenStreetMap (ODbL) + villes GeoNames (CC BY 4.0) -> public/data + src/data.

  curl -A gf-map-build --data-urlencode 'data=[out:json][timeout:100];nwr["diet:gluten_free"~"^(only|yes)$"];out center tags;' \
    https://overpass-api.de/api/interpreter -o osm.json
  curl -O https://download.geonames.org/export/dump/cities15000.zip && unzip cities15000.zip
  python3 outils/carte-restos.py osm.json cities15000.txt

Supermarchés et autres boutiques écartés : on cherche où manger. Une ville a sa page à partir de MIN adresses.
"""
import json, math, re, sys, unicodedata
from collections import Counter, defaultdict
from datetime import date
from urllib.parse import urlparse

MIN, RAYON = 15, 12  # adresses, km
SORTE = {'restaurant': 0, 'fast_food': 1, 'cafe': 2, 'ice_cream': 3, 'pub': 4, 'bar': 4, 'biergarten': 4, 'food_court': 0}
BOUTIQUE = {'bakery': 5, 'pastry': 5, 'ice_cream': 3}
# Petites chaînes entièrement sans gluten.
SANS_GLUTEN = {'Copains', 'Modern Bread and Bagel'}
FR = {'Geneva': 'Genève', 'Brussels': 'Bruxelles', 'Montréal': 'Montréal', 'Basel': 'Bâle', 'Bern': 'Berne', 'Zurich': 'Zurich', 'Zürich': 'Zurich'}

# Banlieues et quartiers : personne ne cherche « restaurant sans gluten à Mokotów ».
SANS_PAGE = {'Mokotów', 'Üsküdar', 'Basildon', 'South Shields', 'Santa Ana', 'Zeist', 'Arona', 'Overland Park'}
EN = {'Köln': 'Cologne', 'Sevilla': 'Seville', 'Zaragoza': 'Zaragoza', 'Frankfurt am Main': 'Frankfurt', 'Zürich': 'Zurich'}

def plano(la, lo): return 32.85 < la < 33.3 and -97.2 < lo < -96.4

def slug(s):
    s = unicodedata.normalize('NFKD', s.replace('ł', 'l').replace('Ł', 'L')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def km(a, b, c, d):
    x = math.radians(d - b) * math.cos(math.radians((a + c) / 2))
    return 6371 * math.hypot(x, math.radians(c - a))

def site(t):
    u = (t.get('website') or t.get('contact:website') or '').split(';')[0].strip()
    if u and not re.match(r'https?://', u, re.I): u = 'https://' + u
    try: p = urlparse(u)
    except ValueError: return ''
    return u if p.scheme.lower() in ('http', 'https') and '.' in p.netloc and not re.search(r'[\s"<>]', u) and len(u) < 160 else ''

lieux = []
for e in json.load(open(sys.argv[1]))['elements']:
    t = e['tags']; nom = t.get('name', '').strip()
    sorte = SORTE.get(t.get('amenity'), BOUTIQUE.get(t.get('shop')))
    if not nom or sorte is None or t.get('opening_hours') in ('closed', 'off') : continue
    p = e if 'lat' in e else e['center']
    rue = ' '.join(x for x in (t.get('addr:housenumber'), t.get('addr:street')) if x)
    if t.get('addr:country') not in ('US', 'GB', 'FR', 'CA', 'AU', 'IE', 'NZ') and t.get('addr:street'):
        rue = ' '.join(x for x in (t.get('addr:street'), t.get('addr:housenumber')) if x)
    lieux.append([round(p['lat'], 5), round(p['lon'], 5), nom[:80], sorte, int(t['diet:gluten_free'] == 'only'), rue[:80], t.get('addr:city', '')[:50], site(t), 'brand:wikidata' in t and 'gluten' not in nom.lower() and nom not in SANS_GLUTEN])
# « 100 % sans gluten » engage la santé des gens : jamais sur une chaîne (McDonald's et IHOP l'avaient à Plano, Texas,
# où un contributeur l'a mis partout). Ces adresses restent sur la carte, en « options ».
noms = Counter(l[2].lower() for l in lieux)
for l in lieux:
    if l[4] and (plano(l[0], l[1]) or noms[l[2].lower()] >= 8 or l[8]): l[4] = 0
    l.pop()
lieux.sort(key=lambda l: (-l[4], l[2].lower()))

grille = defaultdict(list)
for i, l in enumerate(lieux): grille[int(l[0] * 5), int(l[1] * 5)].append(i)
def autour(la, lo):
    dl = int(RAYON / 111 * 5) + 1; dg = int(RAYON / (111 * max(.2, math.cos(math.radians(la)))) * 5) + 1
    a, b = int(la * 5), int(lo * 5)
    return [i for x in range(a - dl, a + dl + 1) for y in range(b - dg, b + dg + 1) for i in grille.get((x, y), []) if km(la, lo, lieux[i][0], lieux[i][1]) <= RAYON]

villes, pages, vus = [], [], set()
rows = [r.rstrip('\n').split('\t') for r in open(sys.argv[2], encoding='utf8')]
rows.sort(key=lambda r: -int(r[14]))
pris = []
for r in rows:
    if r[7] in ('PPLX', 'PPLH', 'PPLQ'): continue
    nom, la, lo, pays, region, pop = r[1], float(r[4]), float(r[5]), r[8], r[10] if r[8] == 'US' else '', int(r[14])
    nom = EN.get(nom, nom)
    ici = autour(la, lo)
    if not ici: continue
    villes.append([nom, region or pays, round(la, 3), round(lo, 3), len(ici)])
    # Pas de page pour une banlieue dont la grande ville a déjà la sienne.
    if nom in SANS_PAGE or plano(la, lo) or len(ici) < MIN or pop < 50000 or any(km(la, lo, a, b) < 30 for a, b in pris): continue
    pris.append((la, lo))
    s = slug(nom)
    if s in vus: s += '-' + (region or pays).lower()
    vus.add(s)
    ici.sort(key=lambda i: (-lieux[i][4], km(la, lo, lieux[i][0], lieux[i][1])))
    pages.append({'slug': s, 'nom': {'en': nom, 'fr': FR.get(nom, nom)}, 'region': region, 'pays': pays, 'lat': round(la, 4), 'lon': round(lo, 4),
                  'total': len(ici), 'only': sum(lieux[i][4] for i in ici), 'lieux': [lieux[i] for i in ici[:60]]})

meta = {'source': '© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright', 'cities': 'GeoNames, CC BY 4.0', 'date': date.today().isoformat()}
def ecrire(f, o): open(f, 'w', encoding='utf8').write(json.dumps(o, ensure_ascii=False, separators=(',', ':')))
import os; os.makedirs('public/data', exist_ok=True)
ecrire('public/data/gluten-free-places.json', {**meta, 'places': lieux})
ecrire('public/data/gluten-free-cities.json', {**meta, 'cities': villes})
ecrire('src/data/villes.json', {'date': meta['date'], 'total': len(lieux), 'only': sum(l[4] for l in lieux), 'villes': pages})
print(len(lieux), 'lieux', sum(l[4] for l in lieux), '100 %', len(villes), 'villes cherchables', len(pages), 'pages')
