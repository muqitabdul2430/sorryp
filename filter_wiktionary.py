import sys,json,re
# English source entries w/ translations, plus foreign entries whose gloss is an apology
EN={"sorry","I'm sorry","I am sorry","forgive me","I apologize","I apologise","excuse me","pardon me","my apologies","apologies","apologize","forgive","pardon","please forgive me","sorry about that","no offense"}
rx=re.compile(rb"\b(sorry|forgive me|apologi|excuse me|pardon me)",re.I)
g=re.compile(r"\b(sorry|forgive me|i apologi[sz]e|my apologies|excuse me|pardon me)\b",re.I)
out=open("kaikki.jsonl","w");n=0
for line in sys.stdin.buffer:
    n+=1
    if n%500000==0: print(n,file=sys.stderr,flush=True)
    if not rx.search(line) : continue
    try:d=json.loads(line)
    except: continue
    if d.get("lang_code")=="en":
        if d.get("word") in EN: out.write(json.dumps({"k":"en","d":d},ensure_ascii=False)+"\n")
        continue
    ss=[s for s in d.get("senses",[]) if any(g.search(x) for x in s.get("glosses",[]))]
    if ss:
        out.write(json.dumps({"k":"f","w":d.get("word"),"l":d.get("lang"),"c":d.get("lang_code"),"p":d.get("pos"),"f":d.get("forms",[])[:4],"s":[{"g":s.get("glosses"),"t":s.get("tags"),"fo":s.get("form_of")} for s in ss],"r":[x for x in d.get("sounds",[]) if x.get("roman")][:1]},ensure_ascii=False)+"\n")
out.close();print("DONE",n,file=sys.stderr)
