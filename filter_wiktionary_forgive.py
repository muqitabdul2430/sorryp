import sys,json,re
rx=re.compile(rb"forgiv|to pardon|to apologi|apology")
g=re.compile(r"^(\([^)]*\) ?)?(to )?(forgive|pardon|apologi[sz]e|ask (for )?forgiveness|beg (for )?(pardon|forgiveness)|forgiveness|apology|an apology)\b",re.I)
out=open("forgive.jsonl","w")
for line in sys.stdin.buffer:
    if not rx.search(line): continue
    try:d=json.loads(line)
    except ValueError: continue
    if d.get("lang_code")=="en": continue
    ss=[x for s in d.get("senses",[]) if not s.get("form_of") for x in s.get("glosses",[])[-1:] if g.search(x)]
    if ss: out.write(json.dumps({"w":d.get("word"),"l":d.get("lang"),"c":d.get("lang_code"),"p":d.get("pos"),"g":ss[0],"rom":next((f["form"] for f in d.get("forms",[]) if "romanization" in f.get("tags",[])),None)},ensure_ascii=False)+"\n")
out.close(); open("kf2.done","w").write("ok")
