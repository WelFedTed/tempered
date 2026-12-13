"""Compare an old data.json (arg) with the repo's: merged, split and re-checked groups."""
import json,sys,os
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
a=json.load(open(sys.argv[1],encoding='utf-8'));b=json.load(open(os.path.join(REPO,'data.json'),encoding='utf-8'))
A=[g for g in a['groups'] if g['brands']!=['UNI']];Bg=[g for g in b['groups'] if g['brands']!=['UNI']]
ga={m:g for g in A for m in g['models']};gb={m:g for g in Bg for m in g['models']}
for g in Bg:
    if not any(m in ga for m in g['models']): continue
    old={ga[m]['id'] for m in g['models'] if m in ga}
    if len(old)>1: print('MERGED',g['id'],g['check'],g['models'])
    elif g['models'][0] not in ga: continue
    elif len(ga[g['models'][0]]['models'])>len(g['models']): print('SPLIT',g['id'],g['check'],g['models'],'from',ga[g['models'][0]]['models'])
    elif g['check']!=ga[g['models'][0]]['check']: print(ga[g['models'][0]]['check'],'->',g['check'],g['id'],g['models'])
