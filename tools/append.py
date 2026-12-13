"""Append this round's findings (as/*.findings.json) to build/verified.json, with the same checks as verify/merge.py.

Unlike merge.py this keeps everything already in verified.json (including findings edited by hand), so it only adds.
Usage: python -I tools/append.py [--dry] [findings_dir]   (default: current folder)
"""
import glob, json, os, re, sys, difflib, collections

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dry = '--dry' in sys.argv
FDIR = next((a for a in sys.argv[1:] if not a.startswith('--')), os.getcwd())  # folder of *.findings.json
d = json.load(open(os.path.join(REPO, 'data.json'), encoding='utf-8'))
names = {m for g in d['groups'] if g['brands'] != ['UNI'] for m in g['models']}
lower = {n.lower(): n for n in names}
path = os.path.join(REPO, 'build', 'verified.json')
V = json.load(open(path, encoding='utf-8'))
have = {(f['fit'], tuple(sorted(f['models']))) for f in V}
MARKET = r'amazon\.|ebay\.|flipkart\.|aliexpress\.|temu\.|walmart\.com|newegg\.|desertcart|ubuy|etsy\.|meesho\.'
added, bad, stats = [], [], collections.Counter()
for fp in sorted(glob.glob(os.path.join(FDIR, '*.findings.json'))):
    seg = os.path.basename(fp).split('.')[0]
    try: F = json.load(open(fp, encoding='utf-8'))
    except Exception as e: print('BAD JSON', seg, e); continue
    for f in F:
        if f.get('fit') not in ('same', 'separate', 'own'): bad.append((seg, 'fit', f)); continue
        ms = []
        for n in f.get('models', []):
            if n not in names and n.lower() not in lower: n = re.sub(r'\s*\([^)]*\d\s*(in|mm|inch)[^)]*\)\s*$', '', n).strip()  # a size pasted after the name
            if n in names: ms.append(n)
            elif n.lower() in lower: ms.append(lower[n.lower()])
            else:
                c = difflib.get_close_matches(n, names, 1, 0.92)
                if c: ms.append(c[0]); print(f'  fix name [{seg}] {n!r} -> {c[0]!r}')
                else: bad.append((seg, 'name', n)); ms = None; break
        if not ms: continue
        ms = list(dict.fromkeys(ms))
        src = [s for s in f.get('sources', []) if isinstance(s, dict) and re.match(r'https?://[^\s|]+$', s.get('url', ''))]
        if not src: bad.append((seg, 'nosource', f)); continue
        if f['fit'] in ('same', 'separate') and len(ms) < 2: bad.append((seg, f['fit'] + '<2', f)); continue
        key = (f['fit'], tuple(sorted(ms)))
        rec = dict(models=ms, fit=f['fit'], sources=[dict(name=s['name'].strip(), url=s['url'].strip()) for s in src], note=(f.get('note') or '').strip())
        if f.get('weak'): rec['weak'] = True  # marked weak when drafted
        if re.search(r'test (the )?fit|test first|single (marketplace )?listing|one listing|only one (flipkart |amazon |ebay )?seller|marketplace only|only one brand', rec['note'], re.I) \
                or (len(src) < 2 and all(re.search(MARKET, x['url'], re.I) for x in src)):
            rec['weak'] = True
        old = next((x for x in V if (x['fit'], tuple(sorted(x['models']))) == key), None)
        if old is not None:
            # Already recorded: pool the sources, and let stronger evidence replace a weak finding's note and flag
            old['sources'] += [x for x in rec['sources'] if x['url'] not in {y['url'] for y in old['sources']}]
            if old.get('weak') and not rec.get('weak'): old.pop('weak'); old['note'] = rec['note']; stats['upgraded'] += 1
            else: stats['already'] += 1
            continue
        have.add(key); added.append(rec); stats[(seg, f['fit'], 'weak' if rec.get('weak') else 'strong')] += 1
for k, v in sorted(stats.items(), key=str): print(k, v)
for b in bad: print('  REJECT', b[0], b[1], json.dumps(b[2], ensure_ascii=False)[:180])
# Contradictions with existing findings
sep = collections.defaultdict(set)
for f in V + added:
    if f['fit'] == 'separate' and not f.get('weak'):
        for a in f['models']:
            for b in f['models']:
                if a != b: sep[a].add(b)
for f in added:
    if f['fit'] == 'same' and not f.get('weak'):
        clash = [(a, b) for a in f['models'] for b in f['models'] if b in sep[a]]
        if clash: print('  CONFLICT same vs separate:', f['models'], clash[:2])
print(len(added), 'new findings', '(dry run)' if dry else '')
if not dry:
    json.dump(V + added, open(path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
