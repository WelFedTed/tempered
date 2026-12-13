"""Fetch page titles for a URL list (polite, resumable). Args: urls.txt out.json"""
import json, re, sys, time, os, html, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
UA = 'Claude-Code-Agent/1.0 (automated client acting for a user)'
L, OUT = sys.argv[1], sys.argv[2]
out = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
todo = [u for u in open(L, encoding='utf-8').read().split() if u not in out]
print(len(todo), 'to fetch', flush=True)
errs = 0
for i, u in enumerate(todo):
    try:
        t = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60).read().decode('utf-8', 'replace')
        m = re.search(r'og:title" content="([^"]*)', t) or re.search(r'<title[^>]*>([^<]*)', t)
        d = re.search(r'(?:og:)?description" content="([^"]{0,300})', t)
        out[u] = [html.unescape(m.group(1)).strip() if m else '', html.unescape(d.group(1)) if d else '']
        errs = 0
    except Exception as e:
        if '404' in str(e): out[u] = ['', '']; print('404', u, flush=True); time.sleep(1.2); continue
        print('ERR', u, e, flush=True); errs += 1
        if errs >= 3 or '429' in str(e) or '403' in str(e): print('stopping: site refused', flush=True); break
    if i % 50 == 0:
        print(i, len(out), flush=True); json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    time.sleep(1.2)
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('done', len(out))
