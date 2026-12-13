"""Shop glass titles naming several phones -> mapper input. Args: titles.json out_p.json
Glass brand = a known brand found in the title, else SHOP (unbranded)."""
import json, re, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(sys.argv[1], encoding='utf-8'))
BR = r'(Xiaomi|Redmi|POCO|Poco|Samsung|Galaxy|Huawei|Honor|HONOR|Oppo|OPPO|Realme|realme|Vivo|vivo|Motorola|Moto|moto|OnePlus|Nokia|Google|Pixel|Tecno|TECNO|Infinix|ZTE|Nubia|nubia|Alcatel|Asus|ASUS|Sony|Xperia|LG|HTC|Doogee|DOOGEE|Blackview|Ulefone|Oukitel|OUKITEL|Cubot|Umidigi|UMIDIGI|BQ|Wiko|WIKO|Meizu|Lenovo|BlackBerry|Fairphone|CAT|Crosscall|Gigaset|Emporia|Doro|TCL|Sharp|Kyocera|Lumia|Microsoft|Nothing|HMD|AGM|Hammer|myPhone|Energizer|Archos|Elephone|Leagoo|Coolpad|Hisense|iQOO|Black Shark)\b'
GB = ['Dux Ducis', 'Tech-Protect', 'Nillkin', 'NILLKIN', 'Imak', 'IMAK', 'SAFE by PanzerGlass', 'PanzerGlass', 'Mofi', 'MOFI', 'Hat Prince', 'Hat-Prince', 'Enkay', 'ENKAY', '3mk', '3MK', 'Wozinsky', 'Spigen', 'Mocolo', 'Baseus', 'Benks', 'Amorus', 'Gelius', 'Ksix', 'BlueDefend', 'Saii', 'Lito', 'Rurihai', 'Bizon', 'Hofi', 'HOFI', 'Forcell', 'Ringke', 'Whitestone', 'ESR', 'Zagg', 'ZAGG', 'Belkin', 'Otterbox', 'OtterBox', 'Cellularline', 'Vivanco', 'Hama', 'Nevox', 'Displex', 'Mobilis', 'Force Glass', 'Bigben', 'Muvit', 'Puro', 'SBS', 'Just in Case', 'SAFE by PanzerGlass', 'Wave', 'Insmat', 'FoneKit', 'eSTUFF', 'Gear', 'Deltaco', 'Champion', 'Cadorabo', 'Swissten', 'imoshion', 'iMoshion', 'Accezz', 'Selencia', 'Screenor', 'SCREENOR', 'Dacota', 'Copter', 'Celly', 'Holdit', 'Gecko', 'Rosso', 'UAG', 'Buddi', 'Mobilize', 'Blue Star', 'Sturdo', 'OBAL:ME', 'Forever', 'Veason', 'Mobilnet', 'Mocco', 'FIXED', 'Caliber', 'Wency', 'Techsuit', 'Tel Protect', 'JP', 'BlueStar', 'Bestsuit', 'MyScreen', 'Crong', 'BIZON', 'Inos', 'INOS', 'Qoltec', 'Setty', 'Blue Star', 'X-One', 'Bingo']
STOP = re.compile(r'\s+(?:-\s|–|\||\(|schutzglas|displayschutz|schutzfolie|panzer|glas\b|gehärtet|gehaertet|en verre|verre|protection|protecteur|tempered|glass|screen|protector|full|case|ultra-wide|9h|3d|2\.5d|hd\b|transparent|juodas|skaidrus|kokyb|zwart|transparant|met\b|incl\b|-?näytön|-?puhelimelle|läpinäkyvä|tiger\b|safe\b|ultra wide|naytonsuoja|suojalasi|celotv\w*|s instala|tvrzen|průhledn|pruhledn|\d+ kus|matn|extra odoln|sklo|s kovov|černé|edge-to-edge|mobilonline|sklenen|ochrann|tvrdos|0[,.]\d+\s*mm|q sklo|bla$|panssarilasi|musta|kirkas|d-pack|black|clear|white|svart|schwarz|noir|anti|explosions|amazing|x\d+\b|\d+\s*(?:pcs|pièces|stück|st\.)|- \d).*$', re.I)
out = {}; skip = collections.Counter()
for u, (t, desc) in d.items():
    t = re.sub(r'\s*\|\s*Mobile Universe.*$', '', t.replace('\n', ' ')).strip()
    if not t: skip['notitle'] += 1; continue
    if re.search(r'kamera|linse|objektiv|caméra|objectif|lentille|camera|lens|privacy|anti-?spy|confidentialit|sichtschutz|hydrogel|watch|montre|tablet|\bpad\b|\btab\b|iphone|ipad|macbook|fold|flip|hülle|huelle|coque|(?<!friendly )case\b(?![\s-]*friendly)|hoesje|flexible|hybri|tactical|d3o|(?<!full )(?<!full-)cover', t, re.I): skip['excl'] += 1; continue
    if re.search(r'\bfolie\b|film\b|hybride|hybrid|flexible|tpu|nano', t, re.I) and not re.search(r'glas|verre|glass', t, re.I): skip['film'] += 1; continue
    gb = next((b for b in GB if re.search(r'(?<![A-Za-z])' + re.escape(b) + r'(?![A-Za-z])', t)), None)
    m = re.search(BR, t)
    if not m: skip['nophone'] += 1; continue
    s = STOP.sub('', t[m.start():])
    if gb: s = s.replace(gb, '')
    s = re.sub(r'\s*/\s*', ' / ', s); s = re.sub(r'\s*,\s*', ' / ', s); s = re.sub(r'\s+', ' ', s).strip(' /,.-')
    s = re.sub(r'^(Samsung)\s+(?!Galaxy)', r'\1 Galaxy ', s); s = re.sub(r'^Galaxy', 'Samsung Galaxy', s)
    if '/' not in s: skip['single'] += 1; continue
    key = re.sub(r'[^A-Z0-9]', '', gb.upper()) if gb else 'SHOP'
    out[u] = [key + ' tempered glass for ' + s, gb or '']
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(d), len(out), skip.most_common())
for v in sorted(x[0] for x in out.values()): print(v)
