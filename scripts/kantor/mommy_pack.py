import inspect,pack
s=inspect.getsource(pack.tex);i=s.index("    for n,h,l,q in(('oak'");j=s.index("    D=json.load");k=s.index("    for a in 'nds'")
exec(s[:i]+s[j:k].replace("for k,c in D['ch'].items():","for k,c in [('mom',D['ch']['mom'])]:"),pack.__dict__);pack.people();pack.tex()
