import numpy as np,json
M='/home/claude/makehumancommunity/makehuman/makehuman/data/'
def load():
    V=[];VT=[];F=[];G=[];g=''
    for l in open(M+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': VT.append([float(x) for x in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f': F.append([tuple(int(i or 0)-1 for i in (q.split('/')+['0'])[:2]) for q in p[1:]]);G.append(g)
    return np.array(V),np.array(VT),F,G
def tgt(V,n,w):
    for l in open(M+'targets/macrodetails/'+n+'.target'):
        if l[0]=='#': continue
        p=l.split()
        if len(p)==4: V[int(p[0])]+=w*np.array([float(x) for x in p[1:]])
def baby():
    V,VT,F,G=load()
    tgt(V,'asian-female-baby',.55);tgt(V,'caucasian-female-baby',.45)
    tgt(V,'universal-female-baby-averagemuscle-averageweight',.55);tgt(V,'universal-female-baby-averagemuscle-maxweight',.45)
    return V,VT,F,G
