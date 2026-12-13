"""Map shop glass titles to catalogue models. Args: p.json (url -> [title, glass brand]) out c.json. Prints one row per model set."""
import json, re, sys, collections, os
sys.stdout.reconfigure(encoding="utf-8")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(REPO, 'data.json'), encoding='utf-8'))
idx = {}
for g in d['groups']:
    if g['brands'] == ['UNI']: continue
    for m in g['models']: idx.setdefault(m, g)
def nk(s):
    s = s.lower().replace('pocophone', 'poco').replace('plus', '+').replace(' +', '+')
    s = re.sub(r'^(samsung|google|apple|sony|oneplus(?= nord)|xiaomi(?= (redmi|poco|mi)))\s+', '', s)
    s = re.sub(r'\bmi (?=\d)', '', s)
    s = s.replace('motorola moto', 'moto')
    return re.sub(r'[^a-z0-9+]', '', s)
norm = {}
for m in idx:
    norm.setdefault(nk(m), m)
    norm.setdefault(nk('Xiaomi ' + m), m)
def find(s):
    s = s.strip()
    for v in (s, re.sub(r'\s*(4G|5G|LTE)$', '', s, flags=re.I), s + ' 5G', s + ' 4G', re.sub(r'^Xiaomi ', '', s), re.sub(r'^Motorola ', 'Moto ', s)):
        k = nk(v)
        if k and k in norm: return norm[k]
    return None
BR = r'(Xiaomi|Redmi|POCO|Poco|Pocophone|Samsung|Galaxy|Huawei|Honor|HONOR|Oppo|OPPO|Realme|realme|Vivo|vivo|Motorola|Moto|moto|OnePlus|Sony|Xperia|Nokia|Nothing|Google|Pixel|Tecno|Infinix)\b'
JUNK = r'\s*(\[[^\]]*\]|,.*|black frame|black|Black|Czarny/Black|Full Glue|\bFG\b|Clear|clear|matte|transparent|Screen Protection.*|Ultra-Wide Fit.*|2 sztuki|\+ Screen protector|smoky.*|privacy.*)\s*$'
def models_of(title):
    m = re.search(BR, title)
    if not m: return None, None
    brand = title[:m.start()].strip(); s = title[m.start():]
    if re.search(r'\d{3}\s?mm', s): return brand, 'SIZE'
    for _ in range(5): s = re.sub(JUNK, '', s)
    s = re.sub(r'\+ Plus', '+', s)
    parts = [p.strip() for p in re.split(r'\s*/\s*|\s+&\s+', s) if p.strip()]
    out, miss = [], []
    first = parts[0].split()
    prev = parts[0]
    for i, p in enumerate(parts):
        hit = find(p) if (i == 0 or re.match(BR, p)) else None
        if not hit and i:
            pw = prev.split()
            cands = []
            if re.fullmatch(r'(4G|5G|LTE|NFC|NE|5G NE)', p, re.I): cands.append(re.sub(r'\s*(4G|5G|LTE)$', '', prev) + ' ' + p)
            for n in range(len(pw) - 1, 0, -1): cands.append(' '.join(pw[:n]) + ' ' + p)
            for n in range(len(first) - 1, 0, -1): cands.append(' '.join(first[:n]) + ' ' + p)
            for c in cands:
                hit = find(c)
                if hit: p = c; break
        if hit: out.append(hit); prev = p if len(p.split()) > 1 else prev
        else: miss.append(p)
    return brand, (list(dict.fromkeys(out)), miss)
P = json.load(open(sys.argv[1], encoding='utf-8'))
agg = collections.defaultdict(lambda: {'brands': set(), 'urls': [], 'titles': []})
unm = collections.Counter()
for url, (title, cat) in P.items():
    if not re.search(r'/|&', title): continue
    if re.search(r'hydrogel|film|foil|skin|paper|papyrus|papirus|ARC\+|silky|ultraskin|hydroflex|matte secret|privacy|case', title, re.I): continue
    if not re.search(r'glass|szk', title, re.I): continue
    brand, r = models_of(title)
    if not r or r == 'SIZE': continue
    ms, miss = r
    if miss: unm.update(miss)
    if len(ms) < 2: continue
    key = tuple(sorted(ms))
    b = re.sub(r'^(Tempered glass|Szkło hartowane|Protective film|Hydrogel film for)\s+', '', brand, flags=re.I).split()[0].upper()
    a = agg[key]; a['brands'].add(b); a['urls'].append(url); a['titles'].append(title)
rows = []
for key, a in agg.items():
    gs = collections.OrderedDict()
    for m in key: gs.setdefault(idx[m]['id'], idx[m])
    checks = {g['check'] for g in gs.values()}
    if len(gs) > 1: kind = 'MERGE'
    elif checks != {'Confirmed'}: kind = 'CONF'
    else: continue
    # skip if a strong finding already covers exactly this set
    rows.append((kind, key, sorted(a['brands']), [(g['id'], g['check'], g['models']) for g in gs.values()], a['urls'][:3], a['titles'][:2]))
rows.sort(key=lambda r: (r[0], -len(r[2])))
json.dump(rows, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
per = {}
for g in d['groups']:
    for i, m in enumerate(g['models']):
        per[m] = (g.get('screens', [''] * 99)[i] if i < len(g.get('screens', [])) else '', (g.get('dims') or [''] * 99)[i] if isinstance(g.get('dims'), list) and i < len(g['dims']) else '')
for i, r in enumerate(rows): print(i, r[0], len(r[2]), r[2], '|', [(m, per.get(m)) for m in r[1]], '|', [(x[0], x[1], len(x[2])) for x in r[3]], '||', r[5][0][:90])
print('unmatched top:', unm.most_common(40), file=sys.stderr)
