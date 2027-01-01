#!/usr/bin/env python3
"""Carte des restos sans gluten : OpenStreetMap (ODbL) + villes GeoNames (CC BY 4.0) -> public/data + src/data.

  curl -A gf-map-build --data-urlencode 'data=[out:json][timeout:100];nwr["diet:gluten_free"~"^(only|yes)$"];out center tags;' \
    https://overpass-api.de/api/interpreter -o osm.json
  curl -O https://download.geonames.org/export/dump/cities15000.zip && unzip cities15000.zip
  python3 outils/carte-restos.py osm.json cities15000.txt sites.jsonl photos.tsv dossier-photos

sites.jsonl : une ligne par site lu une fois, {u, gf, cel, img}. photos.tsv : nom, part de texte, part de visage, classes
(Vision, sur le Mac). Une photo vient du site du resto, affichée à côté du lien vers ce site, retirée sur demande.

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

CUISINES = ['pizza', 'burger', 'italian', 'coffee_shop', 'regional', 'sandwich', 'american', 'breakfast', 'salad', 'vietnamese', 'mexican', 'indian', 'ice_cream', 'asian', 'seafood', 'cake', 'international', 'pasta', 'mediterranean', 'chicken', 'dessert', 'french', 'brunch', 'thai', 'japanese', 'sushi', 'chinese', 'juice', 'steak_house', 'fish_and_chips', 'tea', 'kebab', 'pancake', 'pastry', 'soup', 'greek', 'crepe', 'barbecue', 'spanish', 'tapas', 'korean', 'lebanese', 'vegan', 'bagel', 'donut', 'ramen', 'noodle', 'middle_eastern', 'german', 'british', 'turkish', 'ethiopian', 'tacos', 'bakery', 'poke', 'arepa']
ALIAS = {'fish': 'seafood', 'burgers': 'burger', 'coffee': 'coffee_shop', 'bbq': 'barbecue', 'creperie': 'crepe', 'bubble_tea': 'tea', 'grill': 'barbecue', 'steak': 'steak_house', 'pasteleria': 'pastry', 'noodles': 'noodle', 'hamburger': 'burger', 'bread': 'bakery', 'friture': 'fish_and_chips', 'wings': 'chicken', 'fried_chicken': 'chicken', 'tex-mex': 'mexican', 'vegetarian': 'vegan', 'arab': 'middle_eastern', 'falafel': 'middle_eastern', 'bavarian': 'german'}
ALIAS.pop('vegetarian')
JOURS = ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su']

def horaires(t):
    """« Mo-Fr 11:00-22:00; Sa off » -> un jour par case, du lundi au dimanche, en minutes. Illisible = vide, jamais deviné."""
    t = (t or '').strip()
    if t == '24/7': return '|'.join(['0-1440'] * 7)
    sem = [None] * 7
    for bloc in re.split(r';|\|\|', re.sub(r',\s+(?=(?:Mo|Tu|We|Th|Fr|Sa|Su|PH)\b)', ';', t)):
        bloc = bloc.strip()
        if not bloc or re.match(r'(PH|SH)\b[^0-9]*(off|closed|[\d:,\- ]+)?$', bloc): continue
        bloc = re.sub(r'(,\s*PH|PH\s*,\s*)', '', bloc)
        m = re.match(r'((?:(?:Mo|Tu|We|Th|Fr|Sa|Su)(?:\s*-\s*(?:Mo|Tu|We|Th|Fr|Sa|Su))?\s*,?\s*)*)\s*(off|closed|[\d:,\-\s]+)$', bloc)
        if not m: return ''
        js = set()
        for a, b in re.findall(r'(Mo|Tu|We|Th|Fr|Sa|Su)(?:\s*-\s*(Mo|Tu|We|Th|Fr|Sa|Su))?', m[1]):
            i, j = JOURS.index(a), JOURS.index(b or a)
            while True:
                js.add(i)
                if i == j: break
                i = (i + 1) % 7
        v = ''
        if m[2] not in ('off', 'closed'):
            pl = []
            for h in re.split(r'\s*,\s*', m[2].strip()):
                x = re.fullmatch(r'(\d{1,2}):(\d\d)\s*-\s*(\d{1,2}):(\d\d)', h)
                if not x: return ''
                d, e = int(x[1]) * 60 + int(x[2]), int(x[3]) * 60 + int(x[4])
                if e <= d: e += 1440
                if d >= 1440 or e > 2880: return ''
                pl.append(f'{d}-{e}')
            v = ','.join(pl)
        for i in js or range(7): sem[i] = v
    return '|'.join(x or '' for x in sem) if any(sem) else ''

sites = {}
for l in open(sys.argv[3], encoding='utf8'):
    o = json.loads(l); a = sites.setdefault(o['u'], {})
    a.update({k: v for k, v in o.items() if v})
BON = {'food', 'tableware', 'restaurant', 'interior_room', 'interior_shop', 'storefront', 'building', 'bar', 'dessert', 'baked_goods', 'drink', 'pizza', 'bowl', 'plate', 'furniture', 'bread', 'cake', 'coffee', 'table', 'house'}
NON = {'bed', 'bedroom', 'pillow', 'bedding', 'document', 'screenshot', 'illustrations', 'chart', 'map', 'computer', 'phone', 'logo', 'crowd', 'handwriting', 'printed_page', 'diagram', 'automobile', 'cartoon', 'comics', 'body_of_water', 'wedding', 'computer_monitor'}
photos = set()
for l in open(sys.argv[4], encoding='utf8'):
    n, texte, face, k = l.rstrip('\n').split('\t'); k = set(k.split(','))
    if float(texte) < .025 and float(face) < .03 and k & BON and not k & NON: photos.add(n)
# Une même photo sur les sites de plusieurs noms : image de modèle de site, pas le resto.
qui = defaultdict(set)
DRAP = [('gf', 1), ('cel', 2)]
lieux = []
for e in json.load(open(sys.argv[1]))['elements']:
    t = e['tags']; nom = t.get('name', '').strip()
    sorte = SORTE.get(t.get('amenity'), BOUTIQUE.get(t.get('shop')))
    if not nom or sorte is None or t.get('opening_hours') in ('closed', 'off') : continue
    p = e if 'lat' in e else e['center']
    rue = ' '.join(x for x in (t.get('addr:housenumber'), t.get('addr:street')) if x)
    if t.get('addr:country') not in ('US', 'GB', 'FR', 'CA', 'AU', 'IE', 'NZ') and t.get('addr:street'):
        rue = ' '.join(x for x in (t.get('addr:street'), t.get('addr:housenumber')) if x)
    so = sites.get(site(t), {})
    cu = []
    for c in re.split(r'[;,]', t.get('cuisine', '')):
        c = c.strip().lower().replace(' ', '_'); c = ALIAS.get(c, c)
        if c in CUISINES and CUISINES.index(c) not in cu: cu.append(CUISINES.index(c))
    oui = lambda *k: any(t.get(x) in ('yes', 'only', 'limited') for x in k)
    dr = sum(b for k, b in DRAP if so.get(k)) + 4 * oui('diet:vegan') + 8 * oui('diet:lactose_free', 'diet:dairy_free') + 16 * oui('takeaway') + 32 * oui('outdoor_seating') + 64 * (t.get('wheelchair') == 'yes') + 128 * oui('delivery')
    tel = re.split(r'[;,]', t.get('phone') or t.get('contact:phone') or '')[0].strip()
    img = so.get('img', '') if so.get('img') in photos else ''
    if img: qui[img].add(nom.lower())
    lieux.append([round(p['lat'], 5), round(p['lon'], 5), nom[:80], sorte, int(t['diet:gluten_free'] == 'only'), rue[:80], t.get('addr:city', '')[:50], site(t), img, cu[:3], dr, tel if re.fullmatch(r'[+\d][\d\s().\-/]{5,24}', tel) else '', horaires(t.get('opening_hours')), 'brand:wikidata' in t and 'gluten' not in nom.lower() and nom not in SANS_GLUTEN])
# « 100 % sans gluten » engage la santé des gens : jamais sur une chaîne (McDonald's et IHOP l'avaient à Plano, Texas,
# où un contributeur l'a mis partout). Ces adresses restent sur la carte, en « options ».
noms = Counter(l[2].lower() for l in lieux)
for l in lieux:
    if l.pop() or noms[l[2].lower()] >= 8 or plano(l[0], l[1]): l[4] = 0
    if len(qui.get(l[8], ())) > 2: l[8] = ''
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
    ici.sort(key=lambda i: (-lieux[i][4], not lieux[i][8], km(la, lo, lieux[i][0], lieux[i][1])))
    pages.append({'slug': s, 'nom': {'en': nom, 'fr': FR.get(nom, nom)}, 'region': region, 'pays': pays, 'lat': round(la, 4), 'lon': round(lo, 4),
                  'total': len(ici), 'only': sum(lieux[i][4] for i in ici), 'lieux': [lieux[i] for i in ici[:60]]})

meta = {'source': '© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright', 'cities': 'GeoNames, CC BY 4.0', 'date': date.today().isoformat()}
def ecrire(f, o): open(f, 'w', encoding='utf8').write(json.dumps(o, ensure_ascii=False, separators=(',', ':')))
import os; os.makedirs('public/data', exist_ok=True)
heures = sorted({l[12] for l in lieux}); rang = {h: i for i, h in enumerate(heures)}
ecrire('public/data/gluten-free-places.json', {**meta, 'hours': heures, 'places': [l[:12] + [rang[l[12]]] for l in lieux]})
import shutil
shutil.rmtree('public/restos', ignore_errors=True); os.makedirs('public/restos/s')
for n in {l[8] for l in lieux if l[8]}:
    for d in ('', 's/'): shutil.copy(f'{sys.argv[5]}/{d}{n}.webp', f'public/restos/{d}{n}.webp')
print('photos', len({l[8] for l in lieux if l[8]}), 'lieux avec photo', sum(bool(l[8]) for l in lieux), 'dont 100 %', sum(bool(l[8]) for l in lieux if l[4]), '| horaires', sum(bool(l[12]) for l in lieux), '| site dit sans gluten', sum(l[10] & 1 for l in lieux))
ecrire('public/data/gluten-free-cities.json', {**meta, 'cities': villes})
ecrire('src/data/villes.json', {'date': meta['date'], 'total': len(lieux), 'only': sum(l[4] for l in lieux), 'villes': pages})
print(len(lieux), 'lieux', sum(l[4] for l in lieux), '100 %', len(villes), 'villes cherchables', len(pages), 'pages')
