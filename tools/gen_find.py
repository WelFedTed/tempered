"""Mapper rows -> findings. Args: c.json p.json titles.json "Shop name" out.findings.json [bad models comma-sep ...]
Named brand: strong if spread <= 0.6 (CONF) / 0.2 (MERGE). Unbranded (one shop): weak.
Skips rows already one strong component and rows containing a 'bad' model set."""
import json, re, sys, os
sys.stdout.reconfigure(encoding='utf-8')
C, Pf, Tf, SHOP, OUT = sys.argv[1:6]
BAD = [set(b.split(',')) for b in sys.argv[6:]]
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
d = json.load(open(R + 'data.json', encoding='utf-8'))
P = json.load(open(Pf, encoding='utf-8')); T = json.load(open(Tf, encoding='utf-8'))
dims, gid = {}, {}
for g in d['groups']:
    for m, x in zip(g['models'], g.get('dims') or []):
        v = re.findall(r'[\d.]+', x or ''); dims[m] = tuple(map(float, v[:2])) if len(v) >= 2 else None
    for m in g['models']: gid[m] = g['id']
V = [f for f in json.load(open(R + 'build/verified.json', encoding='utf-8')) if f['fit'] == 'same' and not f.get('weak')]
SEP = [f['models'] for f in json.load(open(R + 'build/verified.json', encoding='utf-8')) if f['fit'] != 'same']
par = {}
def find(x):
    while par.get(x, x) != x: x = par[x]
    return x
for f in V:
    for m in f['models'][1:]: par[find(m)] = find(f['models'][0])
def spread(ms):
    ds = [dims.get(m) for m in ms]
    return 99 if None in ds else max(max(x[i] for x in ds) - min(x[i] for x in ds) for i in (0, 1))
def lst(ms): return ms[0] if len(ms) == 1 else ', '.join(ms[:-1]) + ' and ' + ms[-1]
out, seen = [], set()
for kind, ms, keys, groups, urls, titles in json.load(open(C, encoding='utf-8')):
    ms = sorted(set(ms))
    if any(b <= set(ms) for b in BAD): print('BAD   ', ms); continue
    if len({find(m) for m in ms}) == 1 or tuple(ms) in seen: continue
    seen.add(tuple(ms))
    if any(len(set(s) & set(ms)) >= 2 for s in SEP): print('SEPAR ', ms)
    names = sorted({P[u][1] for u in urls if P[u][1]})
    named_urls = [u for u in urls if P[u][1]] or urls
    sp = spread(ms); lim = 0.6 if kind == 'CONF' else 0.2
    if names:
        note = ' and '.join(names) + (' sells' if len(names) == 1 else ' each sell') + ' one tempered glass for the ' + lst(ms) + ' (' + SHOP + ').'
        weak = sp > lim + 1e-9 or any(len(set(s) & set(ms)) >= 2 for s in SEP)
    else:
        note = 'An unbranded tempered glass is sold for the ' + lst(ms) + ' (' + SHOP + ').'
        weak = True
    srcs = [{'name': SHOP + ': ' + T[u][0].split('\n')[0].strip(), 'url': u} for u in sorted(set(named_urls))[:3]]
    f = {'models': ms, 'fit': 'same', 'sources': srcs, 'note': note}
    if weak: f['weak'] = True
    print('weak  ' if weak else 'STRONG', kind, round(sp, 2), names, ms, sorted({gid[m] for m in ms}))
    out.append(f)
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(sum(not f.get('weak') for f in out), 'strong of', len(out))
