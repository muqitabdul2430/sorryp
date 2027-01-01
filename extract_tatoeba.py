import tarfile,re,json,collections
def lines(f):
    t=tarfile.open(f,"r|bz2")
    for m in t:
        if m.isfile():
            for l in t.extractfile(m): yield l.decode("utf8","replace").rstrip("\n").split("\t")
T={"i'm sorry":1,"i am sorry":1,"i'm so sorry":2,"i'm very sorry":2,"i'm really sorry":2,"i'm truly sorry":2,"i am very sorry":2,"i am so sorry":2,"sorry":2,"i apologize":3,"i apologise":3,"forgive me":3,"please forgive me":3,"my apologies":3,"i do apologize":3,"i beg your pardon":4}
S={};E={}
for r in lines("sentences.tar.bz2"):
    if len(r)<3: continue
    if r[1]=="eng":
        k=r[2].replace("’","'").strip(" .!?").lower()
        if k in T: E[r[0]]=(T[k],r[2])
    elif len(r[2])<60: S[r[0]]=(r[1],r[2])
res=collections.defaultdict(list)
ids=set()
for r in lines("links.tar.bz2"):
    if r[0] in E and r[1] in S:
        l,t=S[r[1]]; res[l].append([E[r[0]][0],t,E[r[0]][1],r[1]]); ids.add(r[1])
tr={}
for r in lines("transcriptions.tar.bz2"):
    if r[0] in ids and r[2] in("Hrkt","Latn"): tr[r[0]]=r[-1]
for l in res:
    for x in res[l]: x.append(tr.get(x[3]))
json.dump(res,open("tatoeba.json","w"),ensure_ascii=False)
print(len(res)); 
for l in sorted(res): print(l,len(res[l]),sorted(res[l],key=lambda x:x[0])[0][1:3],end=" | ")
