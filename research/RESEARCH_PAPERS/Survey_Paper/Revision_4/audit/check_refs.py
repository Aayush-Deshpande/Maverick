"""Checks: name in the text against the first author of the cited entry, links in the PDF, and whether every DOI leads to the publisher."""
import re, json, unicodedata, urllib.request as R, contextlib, io
from concurrent.futures import ThreadPoolExecutor
with contextlib.redirect_stdout(io.StringIO()): import build as B
import pymupdf
f = lambda s: "".join(c for c in unicodedata.normalize("NFKD", s.replace("ø", "o").replace("Æ", "AE")) if not unicodedata.combining(c)).lower(); n = bad = 0
for m in re.finditer(r"([A-ZÖ][\w\-]+(?: [A-Z][\w\-]+)?)(?: et al\.| and ([A-Z][\w\-]+))? " + B.CITE, B.body):
    s = f(B.short(m[3])); name = f(m[1]).split()[-1]
    if m[1].split()[-1] in ("UAV", "ALFA", "SHAP", "LSTM", "RAG", "RUL", "MAPSS", "CMAPSS", "C-MAPSS", "N-CMAPSS", "For", "LLM"): continue
    n += 1
    if name not in s or (m[2] and f(m[2]) not in s): bad += 1; print("CHECK", m[0], "->", s)
print(n, "names compared,", bad, "to look at")
d = pymupdf.open("../Survey_Paper_v4.pdf"); L = [l for p in d for l in p.get_links()]; ext = {l["uri"] for l in L if l.get("uri")}; print("links inside the paper", sum(1 for l in L if not l.get("uri")), "| official pages", len(ext))
def ok(u):
    if "doi.org" not in u: return u, "no DOI"
    x = u.split("doi.org/")[1]
    for _ in range(3):
        try: j = json.load(R.urlopen("https://doi.org/api/handles/" + x, timeout=20)); return u, next(v["data"]["value"] for v in j["values"] if v["type"] == "URL") if j["responseCode"] == 1 else "NOT FOUND"
        except Exception as e: r = "error " + str(e)
    return u, r
with ThreadPoolExecutor(8) as ex: K = list(ex.map(ok, sorted({re.search(r"https?://\S+$", B.ref(k))[0] for k in B.order})))
print(len(K), "sources;", sum(v.startswith("http") for _, v in K), "DOIs lead to a publisher page;", [k for k in K if not k[1].startswith("http")])
