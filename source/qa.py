import os, re, json, sys
from html.parser import HTMLParser
root = sys.argv[1]
mode = os.path.basename(root)
errs, warns = [], []
class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.h1=0; s.links=[]; s.meta={}; s.ld=[]; s.inld=False; s.title=""; s.intitle=False; s.html={}
        s.canon=None; s.alts={}; s.text=[]
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=="h1": s.h1+=1
        if t=="html": s.html=a
        if t=="a" and a.get("href"): s.links.append(a["href"])
        if t=="meta" and a.get("name"): s.meta[a["name"]]=a.get("content")
        if t=="link" and a.get("rel")=="canonical": s.canon=a["href"]
        if t=="link" and a.get("rel")=="alternate": s.alts[a["hreflang"]]=a["href"]
        if t=="script" and a.get("type")=="application/ld+json": s.inld=True
        if t=="title": s.intitle=True
    def handle_endtag(s,t):
        if t=="script": s.inld=False
        if t=="title": s.intitle=False
    def handle_data(s,d):
        if s.inld: s.ld.append(d)
        elif s.intitle: s.title+=d
        s.text.append(d)
pages=[]
for dp,_,fs in os.walk(root):
    for f in fs:
        if f.endswith(".html"): pages.append(os.path.relpath(os.path.join(dp,f),root))
titles={}
for rel in sorted(pages):
    src=open(os.path.join(root,rel),encoding="utf-8").read()
    if "—" in src or "–" in src: errs.append(f"{rel}: em/en dash")
    if "noindex" in src and rel != "404.html": errs.append(f"{rel}: noindex")
    if rel=="404.html": continue
    p=P(); p.feed(src)
    if p.h1!=1: errs.append(f"{rel}: h1={p.h1}")
    lang=p.html.get("lang"); d=p.html.get("dir")
    if (lang,d) not in (("ar","rtl"),("en","ltr")): errs.append(f"{rel}: lang/dir {lang}/{d}")
    if not (20<=len(p.title)<=70): warns.append(f"{rel}: title len {len(p.title)}: {p.title}")
    desc=p.meta.get("description","")
    if not (50<=len(desc)<=170): warns.append(f"{rel}: desc len {len(desc)}")
    if p.title in titles: errs.append(f"{rel}: dup title with {titles[p.title]}")
    titles[p.title]=rel
    if not p.canon: errs.append(f"{rel}: no canonical")
    if set(p.alts)!={"ar","en","x-default"}: errs.append(f"{rel}: hreflang {p.alts}")
    if p.canon not in (p.alts.get("ar"),p.alts.get("en")): errs.append(f"{rel}: canonical not in alternates")
    for j in p.ld:
        try: json.loads(j)
        except Exception as e: errs.append(f"{rel}: bad jsonld {e}")
    for h in p.links:
        if h.startswith(("http","tel:","mailto:","#")) or h.startswith("/dashboard"): continue
        base=h.split("#")[0]
        if mode=="prod":
            tgt="index.html" if base=="/" else base.lstrip("/")+".html"
        else:
            tgt=os.path.normpath(os.path.join(os.path.dirname(rel),base))
        if not os.path.exists(os.path.join(root,tgt)): errs.append(f"{rel}: broken link {h}")
import statistics
wc={}
for rel in pages:
    if rel=="404.html": continue
    src=open(os.path.join(root,rel),encoding="utf-8").read()
    m=re.search(r'<main id="main">(.*)</main>',src,re.S); txt=re.sub(r"<[^>]+>"," ",m.group(1)); wc[rel]=len(txt.split())
print("words min/median/max", min(wc.values()), statistics.median(wc.values()), max(wc.values()))
print("thinnest:", sorted(wc.items(), key=lambda x:x[1])[:8])
print(f"{len(pages)} pages; {len(errs)} errors; {len(warns)} warnings")
for e in errs[:60]: print("ERR",e)
for w in warns[:60]: print("WARN",w)
