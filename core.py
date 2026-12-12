# Created and owned by Shoukhin.
"""Bounded, reviewed metadata registry."""
import json,re
from pathlib import Path
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
def ident(x):
    if not isinstance(x,str) or not ID.fullmatch(x):raise ValueError("invalid identifier")
    return x
def words(x):
    return set(re.findall(r"[^\W_]+",x.casefold()))
def catalog(d):
    if not isinstance(d,dict) or set(d)!={"tools"}:raise ValueError("invalid catalog")
    raw=d["tools"]
    if not isinstance(raw,list) or len(raw)>10000:raise ValueError("invalid tools")
    out={}
    for x in raw:
        if not isinstance(x,dict) or set(x)!={"id","server","name","description","tags","read_only"}:raise ValueError("invalid entry")
        i=ident(x["id"]);server=ident(x["server"]);name=ident(x["name"]);desc=x["description"];tags=x["tags"]
        if i in out or not isinstance(desc,str) or not desc.strip() or len(desc)>2000 or not isinstance(tags,list) or len(tags)>20 or type(x["read_only"]) is not bool:raise ValueError("invalid catalog entry")
        ts=[ident(t) for t in tags]
        if len(set(ts))!=len(ts):raise ValueError("duplicate tag")
        out[i]={"id":i,"server":server,"name":name,"description":desc,"tags":sorted(ts),"read_only":x["read_only"]}
    return out
def load(path):
    with Path(path).open("rb") as f:raw=f.read(2*1024*1024+1)
    if len(raw)>2*1024*1024:raise ValueError("catalog too large")
    return catalog(json.loads(raw.decode("utf-8")))
def search(table,query,k=10,read_only=True):
    if not isinstance(query,str) or len(query)>1000 or type(k) is not int or not 1<=k<=100 or type(read_only) is not bool:raise ValueError("invalid search")
    terms=words(query)
    if not terms:raise ValueError("query required")
    out=[]
    for i,x in table.items():
        if read_only and not x["read_only"]:continue
        fields=words(" ".join([i,x["server"],x["name"],x["description"],*x["tags"]]))
        score=len(terms&fields)
        if score:out.append((score,i,x))
    out.sort(key=lambda x:(-x[0],x[1]))
    return {"matches":[dict(x,matched_terms=score) for score,i,x in out[:k]],"total_matches":len(out)}
def lookup(table,entry_id):
    i=ident(entry_id)
    return {"found":i in table,"entry":table.get(i)}
