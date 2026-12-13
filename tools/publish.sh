#!/bin/sh
# Usage: publish.sh "Changelog title" "Changelog summary" "Commit subject" "Commit body"
# Rebuilds the catalogue, updates the README counts, adds a Changes entry, commits, pushes and waits for Pages.
set -e
cd "$(dirname "$0")/.."
python build/build.py > /dev/null
python build2/export.py > /dev/null
python - <<'EOF'
import json, re
d = json.load(open('data.json', encoding='utf-8'))
g = len(d['groups']); m = sum(len(x['models']) for x in d['groups']); c = sum(x['check'] == 'Confirmed' for x in d['groups'])
p = 'README.md'; s = open(p, encoding='utf-8').read()
s = re.sub(r'has [\d,]+ fit groups covering [\d,]+ models', f'has {g:,} fit groups covering {m:,} models', s)
s = re.sub(r'\*\*Confirmed\*\* \([\d,]+ groups\)', f'**Confirmed** ({c:,} groups)', s)
v = sum(x['check'] == 'Variant' for x in d['groups'])
s = re.sub(r'\*\*Variant\*\* \([\d,]+ groups\)', f'**Variant** ({v:,} groups)', s)
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print(f'{g} groups, {m} models, {c} confirmed')
EOF
# A title of "-" skips the Changes entry (for note-only follow-up fixes)
if [ "$1" != "-" ]; then python build2/changelog.py "$1" --summary "$2" 2>&1 | tail -1; fi
git add -A
git commit -q -m "$3

$4

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push -q origin main
python build2/check.py | tail -1
head=$(git rev-parse --short=7 HEAD)
n=0
until gh api repos/WelFedTed/tempered/pages/builds/latest --jq '.status + " " + .commit' | grep -q "built $head"; do
  n=$((n+1)); sleep 10
  if [ $n -eq 18 ]; then gh api -X POST repos/WelFedTed/tempered/pages/builds > /dev/null; fi
done
echo "deployed $head"
