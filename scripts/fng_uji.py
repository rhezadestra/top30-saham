import io, json, re, urllib.request, os
from pypdf import PdfReader
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
B = "https://api-djppr.kemenkeu.go.id/web/api/v1/"
j = json.loads(get(B + "repeater/62"))
c = j["Data"]["Content"]
o = ["KONTEN " + c[:200]]
k = [m.start() for m in re.finditer(r"(?i)harian", c)][:3]
o.append(f"panjang {len(c)} harian di {k}")
for x in k: o.append(c[max(0, x - 900):x + 900])
g = re.findall(r"[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}", c)
o.append(str(g[:12]))
for u in ("page?url=kepemilikansbndomestikyangdapatdiperdagangkan",):
    t = get(B + u).decode()
    o.append(u + " " + str(len(t)) + " " + t[:300])
    for m in list(re.finditer(r"(?i)A5B67516", t))[:2]: o.append(t[max(0, m.start() - 1500):m.start() + 600])
b = get(B + "media/A5B67516-DFCE-4359-B29E-5A9E896073F9")
r = PdfReader(io.BytesIO(b))
for p in r.pages[:3]:
    o.append(f"--- hal dari {len(r.pages)}"); o.append(p.extract_text()[:7000])
os.makedirs("data/fng", exist_ok=True)
open("data/fng/_uji.txt", "w").write("\n".join(o))
