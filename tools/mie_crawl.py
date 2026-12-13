"""Crawl Mietubl's compatible-model lists by glass id (polite). Arg: out fk.json"""
import re,json,sys,html,time,urllib.request,urllib.parse
UA='Claude-Code-Agent/1.0 (automated client acting for a user)'
out={}; miss=0; errs=0; f=0
while miss<80 and f<3000:
    f+=1
    data=urllib.parse.urlencode({'seriesid':1,'brandid':8,'model':'','fkid':f}).encode()
    req=urllib.request.Request('https://www.mietubl.com/Compatible/modelsearch/',data=data,headers={'User-Agent':UA})
    try:
        s=urllib.request.urlopen(req,timeout=30).read().decode('utf-8','replace'); errs=0
    except Exception as e:
        print('ERR',f,e,flush=True); errs+=1
        if '403' in str(e) or '429' in str(e) or errs>=3: break
        time.sleep(5); continue
    m=re.search(r"data-model='([^']*)'",s)
    if m:
        out[f]=json.loads(html.unescape(m.group(1))); miss=0; print(f,len(out[f]),flush=True)
    else: miss+=1
    time.sleep(1.2)
json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
print('done',len(out))
