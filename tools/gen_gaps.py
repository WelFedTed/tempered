"""Write per-brand lists of recent models (for new-device research). Arg: output folder."""
import json,collections,sys,random,os
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d=json.load(open(os.path.join(REPO,'data.json'),encoding='utf-8')); out=sys.argv[1]
names={b[0]:b[1] for b in d['brands']}
rows=collections.defaultdict(list); allm=collections.defaultdict(list)
for g in d['groups']:
    for m,r in zip(g['models'],g['released']):
        code=g['id'].split('-')[-2]; allm[code].append(m)
        if r>='2026-01': rows[(code,g['device'])].append((r,m,g['id']))
def write(fn,devs,since):
    with open(fn,'w',encoding='utf-8') as f:
        f.write('# Catalogue models released %s or later, by brand code and device type: release month | exact name | group\n# Name style examples for each brand follow its list. New names must follow the same style.\n'%since)
        for (c,dv),L in sorted(rows.items()):
            if dv not in devs: continue
            L=[x for x in L if x[0]>=since]
            if not L: continue
            f.write('\n## %s (%s) %s\n'%(c,names.get(c,c),dv))
            for r,m,i in sorted(L): f.write('%s | %s | %s\n'%(r,m,i))
            random.seed(c); f.write('style examples: '+'; '.join(sorted(random.sample(allm[c],min(8,len(allm[c])))))+'\n')
        f.write('\n## Brand codes\n'+'\n'.join('%s %s'%(b[0],b[1]) for b in d['brands'])+'\n')
write(out+'/phones-tablets.txt',{'Phone','Tablet'},'2026-05')
write(out+'/wear-ereader-handheld.txt',{'Wearable','Handheld','Tablet','Misc'},'2026-01')
