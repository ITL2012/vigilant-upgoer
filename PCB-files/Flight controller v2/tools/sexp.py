
def tokenize(s):
    toks,i,n=[],0,len(s)
    while i<n:
        ch=s[i]
        if ch in '()': toks.append(ch); i+=1
        elif ch=='"':
            j=i+1;buf=[]
            while j<n:
                if s[j]=='\\': buf.append(s[j:j+2]); j+=2; continue
                if s[j]=='"': break
                buf.append(s[j]); j+=1
            toks.append(('str',''.join(buf))); i=j+1
        elif ch.isspace(): i+=1
        else:
            j=i
            while j<n and not s[j].isspace() and s[j] not in '()': j+=1
            toks.append(('sym',s[i:j])); i=j
    return toks
def parse(toks):
    it=iter(toks)
    def rd(tok):
        if tok=='(':
            lst=[]
            for t in it:
                if t==')': return lst
                lst.append(rd(t))
            return lst
        return tok
    r=[]
    for t in it: r.append(rd(t))
    return r[0]
def name(n): return n[0][1] if isinstance(n,list) and n and isinstance(n[0],tuple) else None
def val(x): return x[1] if isinstance(x,tuple) else x
def load_nets(path):
    tree=parse(tokenize(open(path,encoding="utf-8").read()))
    ns=[n for n in tree if name(n)=="nets"][0]
    out={}
    for net in ns[1:]:
        if name(net)!="net": continue
        nm=None; nodes=set()
        for ch in net[1:]:
            if name(ch)=="name": nm=val(ch[1])
            if name(ch)=="node":
                r=p=None
                for c in ch[1:]:
                    if name(c)=="ref": r=val(c[1])
                    if name(c)=="pin": p=val(c[1])
                nodes.add(f"{r}.{p}")
        out[nm]=nodes
    return out
def core(d): return {k:v for k,v in d.items() if not k.startswith("unconnected-")}
