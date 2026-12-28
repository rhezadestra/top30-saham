import io, json, re, urllib.request, os
from pypdf import PdfReader
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
B = "https://api-djppr.kemenkeu.go.id/web/api/v1/"
j = json.loads(get(B + "repeater/62"))
c = j["Data"]["Content"]
o = ["KONTEN " + c[:200]]
teks = re.sub(r"<[^>]+>", " ", c)
ids = []
for m in re.finditer(r"media/([0-9A-F-]{36})", c):
    if m[1] not in ids:
        ids.append(m[1])
        o.append(m[1] + " :: " + re.sub(r"\s+", " ", re.sub(r"<[^>]+>|\\+[ntr\"]", " ", c[max(0, m.start() - 900):m.start()]))[-420:])
o = o[:14]
for i in ids[:3]:
    try:
        b = get(B + "media/" + i)
        o.append(f"\n=== {i} {len(b)} {b[:4]}")
        if b[:4] == b"%PDF":
            r = PdfReader(io.BytesIO(b))
            for p in r.pages[:3]:
                o.append(f"--- hal dari {len(r.pages)}")
                o.append(p.extract_text()[:9000])
    except Exception as e:
        o.append(f"{i} {e}")
os.makedirs("data/fng", exist_ok=True)
open("data/fng/_uji.txt", "w").write("\n".join(o))
