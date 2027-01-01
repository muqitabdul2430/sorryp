import bz2,re,json
res={};title=None;buf=[]
pat=re.compile(r"sorry|forgive me|apologi|excuse me|pardon",re.I)
for l in bz2.open("voy.bz2","rt",encoding="utf8",errors="replace"):
    m=re.search(r"<title>(.*?)</title>",l)
    if m: title=m.group(1);continue
    if title and title.endswith("phrasebook") and pat.search(l) and re.match(r"\s*(<text.*>)?\s*[;:*|']",l): res.setdefault(title,[]).append(l.strip()[:300])
    elif title and title in res and res[title] and res[title][-1].startswith(";") and ":" not in res[title][-1][1:] and l.startswith(":"): res[title][-1]+=" "+l.strip()[:200]
json.dump(res,open("voy.json","w"),ensure_ascii=False,indent=0)
print(len(res))
for t in res: print(t,"=>",[x for x in res[t] if re.search("sorry",x,re.I)][:2])
