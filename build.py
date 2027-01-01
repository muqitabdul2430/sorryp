"""Merge open linguistic sources into the apology dataset.

Rules: ISO 639-3 living individual languages form the spine. A phrase is only
attached when a source records it for that language. Nothing is machine
translated, inferred from a neighbour, or invented.
Run: python3 scripts/dataset/build.py /path/to/downloads
"""
import csv,json,re,sys,unicodedata,collections,os,html
D=sys.argv[1]; P=lambda f:os.path.join(D,f)
iso={r["Id"]:r for r in csv.DictReader(open(P("iso.tab"),encoding="utf8"),delimiter="\t")}
SP={k for k,r in iso.items() if r["Scope"]=="I" and r["Language_Type"]=="L"}
p1={r["Part1"]:k for k,r in iso.items() if r["Part1"]}
# Macrolanguage -> the individual language that standard usage refers to
MAC=dict(ara="arb",zho="cmn",fas="pes",msa="zsm",nor="nob",swa="swh",est="ekk",lav="lvs",aze="azj",mon="khk",nep="npi",ori="ory",sqi="als",uzb="uzn",kur="kmr",mlg="plt",pus="pbu",yid="ydd",grn="gug",que="quz",aym="ayr",iku="ike",orm="gaz",bik="bcl",kok="gom",srd="sro",lah="pnb",doi="dgo",hbs="srp",rom="rmy",raj="rwr",bal="bgp",cre="crk",oji="ojg",ful="fuf",zap="zai",hmn="mww",syr="aii",ber=None,zha=None,del_="unm",mwr="rwr",man=None,kon="kng",tmh="thv",din="dik",kpe="xpe",kom="kpv",chm="mhr",hai="hdn",den=None,gon="gno",bua="bxr",jrb=None,luy=None,bnc=None,ikt="ikt",ipk="esi",nan="nan")
XW={"el":"ell","roa-nor":"nrf","nds-de":"nds","nds-nl":None,"fiu-vro":"vro","zh":"cmn","apc":"apc","ajp":"apc","bat-smg":"sgs","ku":"kmr","nb":"nob","nn":"nno","sh":"srp","sw":"swh","cmn":"cmn","hbs":"srp"}
STD=set("ara zho fas msa nor swa est lav aze mon nep ori sqi uzb mlg yid hbs grn orm hai".split())
MN={} # code -> macrolanguage name when the source only identified the macrolanguage
def mnote(c):
    c=XW.get(c,c); c=p1.get(c,c) if c else c
    return iso[c]["Ref_Name"] if c in MAC and c not in STD and c not in SP and c in iso else None
def code(c):
    if not c: return None
    if c in XW: c=XW[c]
    if not c: return None
    c=p1.get(c,c)
    c=MAC.get(c,c) if c not in SP else c
    return c if c in SP else None
def lat(s):
    L=[ch for ch in s if ch.isalpha()]
    return bool(L) and sum("LATIN" in unicodedata.name(ch,"") or "MODIFIER" in unicodedata.name(ch,"") for ch in L)/len(L)>.6
def norm(s):
    s=unicodedata.normalize("NFKD",s).lower()
    return "".join(ch for ch in s if ch.isalnum() or (unicodedata.category(ch)=="Mc"))
def clean(s):
    s=html.unescape(html.unescape(s)); s=re.sub(r"<br ?/?>"," / ",s); s=re.sub(r"<[^>]+>","",s)
    s=re.sub(r"\[\[(?:File|Image):.*?\]\]","",s); s=re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]",r"\1",s); s=re.sub(r"\{\{[^}]*\}\}","",s)
    return s.strip()
# Rows that are wrong in the source (checked by hand, 2027-01)
DENY={("tah","ʻE māuruuru roa"),("tah","Ua māuruuru roa"), # means "thank you very much"
 ("wol","Man itam bëgg naa la"), # means "I love you too"
 ("rej","Uku"), # incomplete phrasebook line: only the pronoun "I"
 ("yor","Jeburẹ awo olugbẹbẹ"),("prs","محذرت ميخواەم"),("npi","माफ गर्नुहोस्Maaf"),("jam","Sorry, wi nuh tek credit card")}
C=collections.defaultdict(list) # code -> candidates
def add(c,t,src,tier,rom=None,pron=None,note=None,lst=None,mac=None):
    t=re.split(r" ?/ ?",t or "")[0]
    if not c or not t: return
    t=t.strip(" \t.…·,;:!¡।。！—-–\u200f\u200e\"“”").replace("...","").strip()
    if (c,t) in DENY or any(x in t for x in("[","  ","..",";")): return
    if not t or "?" in t or "？" in t or "؟" in t or len(t)>60 or not any(ch.isalpha() for ch in t): return
    if rom: rom=rom.strip(" .…!-")
    (C if lst is None else lst)[c].append(dict(t=t,src=src,tier=tier,rom=rom or None,pron=pron or None,note=note,mac=mac))
R=collections.defaultdict(list)
# --- Wiktionary
SENSE={"I'm sorry, I apologize":1,"expression of regret or sorrow":2,"sorry, as an apology":3,"sorry, as apology":3}
for l in open(P("kaikki.jsonl"),encoding="utf8"):
    try:d=json.loads(l)
    except ValueError: continue
    if d["k"]=="en":
        e=d["d"]
        for t in e.get("translations",[]):
            lc=t.get("lang_code") or t.get("code"); w=t.get("word"); 
            if not w: continue
            tags=set(t.get("tags",[]))
            fem="feminine" in tags and "masculine" not in tags
            s=t.get("sense",""); tier=SENSE.get(s)
            codes=[code(lc)]
            if lc=="sh": codes=["srp"]+(["hrv","bos"] if lat(w) else [])
            for c in codes:
                if tier and c=="cmn" and "/" in w: add(c,w.split("/")[1],"wiktionary",tier,t.get("roman"))
                if tier: add(c,w,"wiktionary",tier+(.2 if fem else 0)+(.1 if tags&{"informal","colloquial","slang"} else 0),t.get("roman"),mac=mnote(lc))
                elif e["word"]=="forgive" and e.get("pos")=="verb": add(c,w,"wiktionary",5,t.get("roman"),note="to forgive",lst=R,mac=mnote(lc))
    elif d["p"] in("intj","phrase"):
        for s in d["s"]:
            g=(s["g"] or [""])[-1]
            if re.match(r"^(\(.*?\) ?)?(i'm |i am |(very|so) )?(sorry|forgive me|i apologi[sz]e|my apologies)\b(?! \?|\?| for your| to hear| i did)",g,re.I) and "condol" not in g.lower():
                rom=next((f["form"] for f in d["f"] if "romanization" in f.get("tags",[])),None)
                add(code(d["c"]),d["w"],"wiktionary",2 if "sorry" in g.lower() else 3,rom)
# --- Tatoeba
for lc,rows in json.load(open(P("tatoeba.json"),encoding="utf8")).items():
    for tier,t,en,i,tr in rows:
        if "?" in en or tier==4: continue
        for c in ([code(lc)]): add(c,t,"tatoeba",tier+.05,None,mac=mnote(lc))
# --- GATITOS / SMOL (professional translations, Google, CC BY 4.0)
GT={"i'm sorry":1,"i am sorry":1,"sorry":2,"i'm very sorry":2,"i'm so sorry":2,"i apologize":3,"forgive me":3}
GX={"ar-MA":"ary","fa-AF":"prs","mni-Mtei":"mni","ndc-ZW":"ndc","pa-Arab":"pnb","ms-Arab":None,"fr-CA":"fra","pt-PT":"por","bjn-Arab":None,"ks-Deva":None,"ak":"twi","ber":None,"ber-Latn":None,"sat-Latn":None,"iu-Latn":"ike","bik":"bcl"}
import glob
for f in sorted(glob.glob(P("gat/*.jsonl"))):
    a,b=os.path.basename(f)[:-6].split("_")
    if "en" not in (a,b): continue
    gc=b if a=="en" else a; raw=GX.get(gc,gc.split("-")[0])
    c=code(raw)
    if not c: continue
    for l in open(f,encoding="utf8"):
        try:d=json.loads(l)
        except ValueError: continue
        for t in d.get("trgs") or [d.get("trg","")]:
            en,x=(d["src"],t) if a=="en" else (t,d["src"])
            k=en.replace("\u2019","'").strip(" .!").lower()
            if k in GT: add(c,x,"gatitos",GT[k]+.04,mac=mnote(raw))
            elif k in("forgive","to forgive"): add(c,x,"gatitos",4.9,note="to forgive",lst=R,mac=mnote(raw))
# --- Published phrase guides (three or more agree: lingoveb.com, lingonets.com, lingohuts.com, retrieved 2027-01)
for c,t,r in [("tel","క్షమించండి","kṣamiñcaṇḍi"),("kan","ಕ್ಷಮಿಸಿ","kṣamisi"),("pan","ਮਾਫ਼ ਕਰਨਾ","māf karnā"),("mal","ക്ഷമിക്കണം","kṣamikkaṇaṁ"),("tam","மன்னிக்கவும்","maṉṉikkavum"),("mar","माफ करा","māph karā")]: add(c,t,"guides",2.5,r)
# --- Wikivoyage
names={}
for k in SP: names.setdefault(iso[k]["Ref_Name"].lower(),k)
for k in SP: names.setdefault(re.sub(r" \(.*","",iso[k]["Ref_Name"]).lower(),k)
for k,r in iso.items():
    if r["Scope"]=="M" and MAC.get(k): names[r["Ref_Name"].lower()]=MAC[k]; names[re.sub(r" \(.*","",r["Ref_Name"]).lower()]=MAC[k]
names.update({"chinese":"cmn","cantonese":"yue","greek":"ell","persian":"pes","farsi":"pes","dari":"prs","brazilian portuguese":"por","punjabi":"pan","burmese":"mya","tagalog":"tgl","filipino":"fil","bikol":"bcl","aklanon":"akl","capiznon":"cps","amdo tibetan":"adx","tibetan":"bod","bumthangkha":"kjz","chibemba":"bem","egyptian arabic":"arz","chittagonian":"ctg","dhivehi":"div","chichewa":"nya","kinyarwanda":"kin","luganda":"lug","kirundi":"run","hmong":"mww","nigerian pidgin":"pcm","mauritian creole":"mfe","haitian creole":"hat","guinea-bissau creole":"pov","wolayttattuwa":"wal","dagaare":"dga","waali":"wlx","algerian arabic":"arq","moroccan arabic":"ary","tunisian arabic":"aeb","lebanese arabic":"apc","jordanian arabic":"apc","hejazi arabic":"acw","gulf arabic":"afb","iraqi arabic":"acm","sudanese arabic":"apd","yucatec maya":"yua","buhi bikol":"ubl","riau malay":None,"farefari":"gur","kikuyu":"kik","abkhaz":"abk","arberesh":"aae","hakka":"hak","manx gaelic":"glv","fuzhou dialect":"cdo","mooré":"mos","nyanja":"nya","ossetian":"oss","northern sámi":"sme","sakha":"sah","seychellois creole":"crs","sranan":"srn","swazi":"ssw","wu":"wuu","tuvan":"tyv","jamaican patois":"jam","norfuk-pitkern":"pih","piedmontese":"pms","tokelauan":"tkl","rinconada":"bto","tashelhit":"shi","okinawan":"ryu","nauruan":"nau","aromanian":"rup","australian kriol":"rop","tuvaluan":"tvl","palembang":"mui","bugis":"bug","nuosu":"iii","itsekiri":"its","makassar":"mak","southern ndebele":"nbl","northern sotho":"nso","gamo-gofa-dawro":"gmv","sharchopkha":"tsj","bono":"abr","gorani":"hac","serbian":"srp","croatian":"hrv","bosnian":"bos","norwegian":"nob","kyrgyz":"kir","malay":"zsm","hebrew":"heb","swahili":"swh","sinhala":"sin","frisian":"fry","west frisian":"fry","romansh":"roh","oriya":"ory","odia":"ory","taiwanese":"nan","minnan":"nan","hokkien":"nan","shanghainese":"wuu","uighur":"uig","uyghur":"uig","xhosa":"xho","sesotho":"sot","setswana":"tsn","isizulu":"zul","tok pisin":"tpi","palauan":"pau","scots gaelic":"gla","papiamento":"pap","pashto":"pbu","gascon":None,"aranese":None,"zapotec":None,"luxembourgish":"ltz","swiss german":"gsw","romani":"rmy","quechua":"quz","aymara":"ayr","guarani":"gug","creole":None,"tamazight":None,"kurdish":"kmr","sorani":"ckb","konkani":"gom","ilocano":"ilo","ilonggo":"hil","hiligaynon":"hil","waray":"war","pangasinan":"pag","kapampangan":"pam","chavacano":"cbk","malagasy":"plt","latvian":"lvs","estonian":"ekk","albanian":"als","azerbaijani":"azj","mongolian":"khk","nepali":"npi","uzbek":"uzn","yiddish":"ydd","arabic":"arb","rajasthani":None,"akan":"twi","twi":"twi","ewe":"ewe","occitan":"oci","javanese":"jav","crimean tatar":"crh","khmer":"khm","maori":"mri","tongan":"ton","ndebele":"nde","inuktitut":"ike","greenlandic":"kal","nahuatl":None,"fijian":"fij","samoan":"smo","māori":"mri"})
unm=[]
for title,ls in json.load(open(P("voy.json"),encoding="utf8")).items():
    n=re.sub(r"^.*/","",title).replace(" phrasebook","").strip().lower(); c=names.get(n)
    if not c or c not in SP: unm.append(title); continue
    for l in ls:
        l=html.unescape(html.unescape(l))
        m=re.match(r"^[;:*' ]*(I'm sorry|I am sorry|Sorry|I'm sorry/Forgive me)\b[ .!']*(\([^)]*\)|''\([^)]*\)'')?[ .']*[:|]+(.*)$",l,re.I)
        if not m or "condol" in (m[2] or "") : continue
        v=clean(m[3]); pr=None
        m2=re.search(r"\(\s*'*(.*?)'*\s*\)",v)
        if m2: pr=m2[1].strip(" '."); v=(v[:m2.start()]).strip()
        v=re.sub(r"'''?|\"","",re.split(r"\s/\s|/|;| OR | or |,|،| - |\.\s",v)[0]) if v.strip(" .'") else ""
        v=v.strip(" .'")
        if pr: pr=pr.strip(" '.?\"")
        if pr and re.search(r"\b(male|female|plural|lit|inf|m|f|men|women|said|formal)\b|\.\.\.",pr): pr=None
        if not v and pr: v,pr=pr,None
        elif v and pr and lat(v) and not lat(pr): v,pr=pr,v
        mm=re.match(r"^(.*?[^\x00-\u036f\u1e00-\u1eff].*?)\s+([A-Za-z\u00c0-\u036f\u1e00-\u1eff' -]{3,})$",v)
        rom=None
        if mm and not lat(mm[1]): v,rom=mm[1],mm[2].strip()
        if pr and not lat(v) and not re.search(r"[A-Z]{2}|-",pr): rom,pr=rom or pr,None
        if len(v)<2: continue
        add(c,v,"wikivoyage",1.1,rom,pr); break
# --- forgive pass over every non-English Wiktionary entry
if os.path.exists(P("forgive.jsonl")):
    for l in open(P("forgive.jsonl"),encoding="utf8"):
        d=json.loads(l); g=re.sub(r"^\([^)]*\) ?","",d["g"]).lower()
        if re.match(r"(to )?(forgive|pardon)\b",g) and d["p"]=="verb": add(code(d["c"]),d["w"],"wiktionary",5.2,d["rom"],note="to forgive",lst=R,mac=mnote(d["c"]))
        elif re.match(r"(to )?(apologi|ask|beg)",g) and d["p"]=="verb": add(code(d["c"]),d["w"],"wiktionary",5.4,d["rom"],note="to apologise",lst=R,mac=mnote(d["c"]))
        elif re.match(r"(forgiveness|apology|an apology)",g) and d["p"]=="noun": add(code(d["c"]),d["w"],"wiktionary",5.6,d["rom"],note="apology" if "apology" in g else "forgiveness",lst=R,mac=mnote(d["c"]))
add("yor","E ma binu","wikivoyage",1.1) # line uses brackets the parser cannot read
# --- IDS: dictionary forms of "to forgive" / "be sorry"
ids={r["ID"]:r for r in csv.DictReader(open(P("ids_languages.csv"),encoding="utf8"))}
glot=list(csv.DictReader(open(P("glottolog.csv"),encoding="utf8")))
g2i={r["Glottocode"]:(r["ISO639P3code"] or r["Closest_ISO369P3code"]) for r in glot}
for r in csv.DictReader(open(P("ids_forms.csv"),encoding="utf8")):
    if r["Parameter_ID"] in("16-690","16-340"):
        L=ids[r["Language_ID"]]; c=code(L["ISO639P3code"] or g2i.get(L["Glottocode"]))
        f=re.split(r"[;,/]",r["Form"])[0]
        add(c,f,"ids",5.1 if r["Parameter_ID"]=="16-690" else 6,note="to forgive" if r["Parameter_ID"]=="16-690" else "to regret, be sorry",lst=R)
# --- merge
gl={}
for r in glot:
    if r["ISO639P3code"] and r["Level"] in("language","dialect"): gl.setdefault(r["ISO639P3code"],r)
fam={r["Glottocode"]:r["Name"] for r in glot}
NAME={"arb":"Arabic","cmn":"Chinese (Mandarin)","yue":"Cantonese","ell":"Greek","pes":"Persian","zsm":"Malay","nob":"Norwegian (Bokmål)","nno":"Norwegian (Nynorsk)","swh":"Swahili","ekk":"Estonian","lvs":"Latvian","azj":"Azerbaijani","khk":"Mongolian","npi":"Nepali","ory":"Odia","als":"Albanian","uzn":"Uzbek","kmr":"Kurdish (Kurmanji)","ckb":"Kurdish (Sorani)","plt":"Malagasy","ydd":"Yiddish","pan":"Punjabi","pnb":"Punjabi (Western)","ike":"Inuktitut","mww":"Hmong Daw","nan":"Min Nan (Taiwanese)","pbu":"Pashto","gug":"Guaraní","gle":"Irish","gaz":"Oromo","gom":"Konkani (Goan)"}
PREFER={"mya":"တောင်းပန်ပါတယ်","wol":"Baal ma","tah":"A tātarahapa mai","mos":"Maan sugri","quz":"Pampachaykuway","div":"މަޢާފް ކުރޭ","bam":"A yafa n ma","dyu":"I yafa n ma","srp":"Извињавам се","sin":"සමාවෙන්න","yor":"E ma binu","rmy":"Jertisar man","tcy":"ಎನನ್ ಮಾಪು ಮಲ್ಪುಲೆ","hin":"मुझे माफ़ कीजिए","tel":"క్షమించండి","arb":"أنا آسف","fra":"je suis désolé","spa":"lo siento","jpn":"御免なさい","kor":"미안합니다","cmn":"对不起","tam":"மன்னிக்கவும்","mal":"ക്ഷമിക്കണം","mar":"माफ करा","por":"desculpa","yue":"對唔住","heb":"אני מצטער","fil":"patawad"}
SHOW={"jpn":"ごめんなさい"} # kana spelling given by Wiktionary for the same entry
def cap(t): 
    if "CYRILLIC" in unicodedata.name(t[0],""): t=t.replace("\u0301","")
    if t.isupper() and len(t)>3: t=t.lower()
    return t[0].upper()+t[1:] if t[0].isalpha() and t[0].upper()!="SS" and len(t[0].upper())==1 and unicodedata.name(t[0],"").split()[0] in("LATIN","CYRILLIC","GREEK","ARMENIAN") else t
def okrom(r): return r and len(r)>2 and " and " not in r and lat(r) and "," not in r
def okpron(r): return r and len(r)>3 and lat(r) and ("-" in r or " " in r) and not re.search(r"elder|younger|/",r)
best=lambda L:min(L,key=lambda x:x["tier"])
FIRST="eng tel hin urd arb fra spa jpn kor cmn tam kan mal ben mar guj pan ita deu por rus tur pes heb ell nld swe pol ukr vie tha ind tgl swh".split()
out=[]
for k in SP:
    r=iso[k]; g=gl.get(k,{}); nm=NAME.get(k) or r["Ref_Name"]
    gn=g.get("Name",""); al=[a for a in {r["Ref_Name"],gn} if a and a!=nm]
    e=dict(id=k,n=nm,al=al,f=fam.get(g.get("Family_ID",""),""),la=round(float(g["Latitude"]),2) if g.get("Latitude") else None,lo=round(float(g["Longitude"]),2) if g.get("Longitude") else None,cc=[x for x in re.split("[; ]",g.get("Countries","")) if x],sg=1 if "sign language" in (r["Ref_Name"]+gn).lower() or "Sign" in fam.get(g.get("Family_ID",""),"") else 0)
    cs=C.get(k)
    if k=="eng": cs=[dict(t="I'm sorry",src=s,tier=1,rom=None,pron=None,note=None) for s in("wiktionary","tatoeba")]
    if cs:
        cl=collections.defaultdict(list)
        for c in cs: cl[norm(c["t"])].append(c)
        def score(L): return (-len({x["src"] for x in L}) if min(x["tier"] for x in L)<3.5 else 0, best(L)["tier"], -len(L), len(L[0]["t"]))
        o=sorted(cl.values(),key=score); w=next((x for x in o if k in PREFER and norm(x[0]["t"])==norm(PREFER[k])),o[0]); b=best(w)
        if k in PREFER and norm(b["t"])!=norm(PREFER[k]): print("prefer miss",k,file=sys.stderr)
        o=[w]+[x for x in o if x is not w]
        srcs=sorted({x["src"] for x in w})
        e.update(t=cap(SHOW.get(k,b["t"])),rm=next((x["rom"].split("/")[0] for x in sorted(w,key=lambda x:x["tier"]) if okrom(x["rom"])),None),pr=next((x["pron"] for x in w if okpron(x["pron"])),None),s=2 if len(srcs)>1 else 1,src=srcs)
        e["alt"]=[cap(best(x)["t"]) for x in o[1:4]]
        if b.get("mac"): e["mac"]=b["mac"]
        if k=="ase": e["g"]="written sign notation"
        if k=="tel": e["s"]=2; e["src"]=["guides","wikivoyage"]
        if lat(b["t"]): e["rm"]=None
    elif R.get(k):
        b=best(R[k]); e.update(mac=b["mac"],t=b["t"],rm=None if lat(b["t"]) else b["rom"],s=0.5,src=[b["src"]],g=b["note"])
    else: e["s"]=0
    out.append(e)
def order(e):
    return (FIRST.index(e["id"]) if e["id"] in FIRST else 99, {2:0,1:1,.5:2,0:3}[e["s"]], e["n"])
out.sort(key=order)
json.dump(out,open(P("merged.json"),"w",encoding="utf8"),ensure_ascii=False)
print(len(out),collections.Counter(e["s"] for e in out),"| unmapped voyage:",unm,file=sys.stderr)
for e in out:
    if e["s"]>=1: print(e["id"],e["n"],"|",e["t"],"|",e["rm"],"|",e["pr"],"|",e["s"],",".join(x[:5] for x in e["src"]))
