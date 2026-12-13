"""Mietubl compatibility lists (fkid -> [{brandName, model}]) -> mapper input + titles.
Args: fk.json out_p.json out_titles.json [max_strong] [max_weak]
Lists of <= max_strong models count as Mietubl-branded; up to max_weak as SHOP (weak); larger skipped."""
import json, re, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
fk = json.load(open(sys.argv[1], encoding='utf-8'))
MS = int(sys.argv[4]) if len(sys.argv) > 4 else 6
MW = int(sys.argv[5]) if len(sys.argv) > 5 else 12
PFX = {'iPhone': 'Apple iPhone', 'Huawei': 'Huawei', 'Samsung': 'Samsung Galaxy', 'Xiaomi': 'Xiaomi',
       'OPPO': 'Oppo', 'VIVO': 'vivo', 'Honor': 'Honor', 'OnePlus': 'OnePlus', 'Redmi': 'Xiaomi Redmi',
       'Realme': 'Realme', 'Tecno': 'Tecno', 'Itel': 'itel', 'Infinix': 'Infinix', 'Motorola': 'Motorola'}
def name(it):
    b = it['brandName']; m = str(it['model']).strip()
    p = PFX.get(b, b)
    if b == 'Samsung' and re.match(r'(?i)galaxy\s', m): m = m[7:]
    if b == 'Xiaomi' and re.match(r'(?i)(redmi|poco)\b', m): p = 'Xiaomi'
    if b == 'iPhone' and re.match(r'(?i)iphone\s', m): m = m[7:]
    if b == 'Motorola' and re.match(r'(?i)moto\s', m): m = m[5:]
    if b == 'Motorola' and re.match(r'[EGZ]\d', m): p = 'Motorola Moto'
    return (p + ' ' + m).replace('  ', ' ')
out = {}; titles = {}; sk = collections.Counter()
for f, items in fk.items():
    names = list(dict.fromkeys(name(i) for i in items))
    names = [n for n in names if not re.search(r'(?i)\b(pad|tab|watch|fold|flip)\b', n)]
    if len(names) < 2: sk['single'] += 1; continue
    if len(names) > MW: sk['big'] += 1; continue
    key = 'MIETUBL' if len(names) <= MS else 'SHOP'
    u = 'https://www.mietubl.com/Compatible/#glass-' + f
    t = 'Mietubl screen protector compatible models: ' + ', '.join(names)
    out[u] = [key + ' tempered glass for ' + ' / '.join(names), 'Mietubl' if key == 'MIETUBL' else '']
    titles[u] = [t, '']
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(titles, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(fk), len(out), sk.most_common(), collections.Counter(v[0].split()[0] for v in out.values()))
