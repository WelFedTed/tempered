"""Print the strong-'same' components of the groups holding the given models (args)."""
import json, sys, collections, os
sys.stdout.reconfigure(encoding='utf-8')
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
d = json.load(open(R + 'data.json', encoding='utf-8'))
V = [f for f in json.load(open(R + 'build/verified.json', encoding='utf-8')) if f['fit'] == 'same' and not f.get('weak')]
par = {}
def find(x):
    while par.get(x, x) != x: x = par[x]
    return x
for f in V:
    for m in f['models'][1:]: par[find(m)] = find(f['models'][0])
seen = set()
for q in sys.argv[1:]:
    for g in d['groups']:
        if g['id'] in seen or not any(q.lower() in m.lower() for m in g['models']): continue
        seen.add(g['id'])
        comp = collections.defaultdict(list)
        for m in g['models']: comp[find(m)].append(m)
        print(g['id'], g['check'], '|', ' || '.join(', '.join(v) for v in comp.values()))
