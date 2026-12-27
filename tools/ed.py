# exact-match multi-edit helper
def ed(p,*rs):
    s=open(p).read()
    for a,b in rs:
        assert a in s,(p,a[:80]); s=s.replace(a,b,1)
    open(p,'w').write(s)
