import json,re,urllib.request
TV="https://scanner.tradingview.com/indonesia/"
def req(u,b=None):
    r=urllib.request.Request(u,data=b,headers={"User-Agent":"Mozilla/5.0","Content-Type":"application/json","Origin":"https://www.tradingview.com"})
    return json.load(urllib.request.urlopen(r,timeout=60))
f=sorted(x["n"] for x in req(TV+"metainfo")["fields"] if "|" not in x["n"] and "[" not in x["n"])
fin=[x for x in f if re.search(r"_(fq|fy|ttm|fq_h|fy_h|current|fh)$",x)]
print("SEMUA",len(f),"FIN",len(fin)); 
for i in range(0,len(fin),40): print("F:"," ".join(fin[i:i+40]))
T=["BBCA","BRIS","BBTN","ABDA","PNLF","ADMF","ADRO","WIFI","MAPI","UNVR"]
for i in range(0,len(fin),60):
    c=fin[i:i+60]
    d=req(TV+"scan",json.dumps({"symbols":{"tickers":["IDX:"+t for t in T]},"columns":c}).encode())
    R={x["s"][4:]:x["d"] for x in d["data"]}
    for j,k in enumerate(c):
        n=sum(1 for t in T if t in R and R[t][j] is not None)
        if n: print("V:",k,n,"|".join("" if t not in R or R[t][j] is None else (str(R[t][j])[:22] if not isinstance(R[t][j],list) else "L%d"%len(R[t][j])) for t in T))
