"""Run once on the first Markdown file of version 4, which still held the full links. Official Crossref record of every reference of version 4, saved in refs.json."""
import json, re, time, urllib.request as R, urllib.parse as U
from concurrent.futures import ThreadPoolExecutor
md = open("../Survey_Paper_v4.md", encoding="utf-8").read(); L = re.findall(r"^\[(\d+)\] (.+?) (https?://\S+)$", md, re.M)
def one(x):
    n, t, u = x
    if "doi.org" not in u: return n, dict(text=t, url=u)
    d = u.split("doi.org/")[1]
    for k in range(4):
        try:
            m = json.load(R.urlopen(R.Request("https://api.crossref.org/works/" + U.quote(d), headers={"User-Agent": "reference-check/1.0"}), timeout=30))["message"]
            dt = lambda f: ((m.get(f) or {}).get("date-parts") or [[None]])[0]
            return n, dict(text=t, doi=d, title=m["title"][0], authors=[(a.get("given", ""), a.get("family", a.get("name", ""))) for a in m.get("author", [])], venue=(m.get("container-title") or [""])[0], short=(m.get("short-container-title") or [""])[0], volume=m.get("volume"), issue=m.get("issue"), page=m.get("page"), article=m.get("article-number"), print=dt("published-print"), online=dt("published-online"), issued=dt("issued"), type=m["type"], event=(m.get("event") or {}).get("location"))
        except Exception as e: err = e; time.sleep(1 + 2 * k)
    return n, dict(text=t, doi=d, error=str(err))
with ThreadPoolExecutor(6) as ex: D = dict(ex.map(one, L))
json.dump(D, open("refs.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(L), len(D), [n for n, v in D.items() if "error" in v], [(n, v["url"]) for n, v in D.items() if "url" in v])
print("\n".join(sorted({(v["venue"] + " ## " + v["short"] + " ## " + v["type"]) for v in D.values() if "venue" in v})))
norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"<[^>]+>|&amp;", "", s).lower())
for n, v in D.items():
    if "title" not in v: continue
    t = v["text"]; bad = []
    if norm(v["title"])[:45] not in norm(t): bad.append("title: " + v["title"][:90])
    if v["volume"] and "vol. " + v["volume"] not in t: bad.append("vol " + v["volume"])
    pg = v["page"] or v["article"]
    if pg and pg.split("-")[0] not in t: bad.append("page " + pg)
    y = str(v["issued"][0])
    if y not in t: bad.append("year %s/%s" % (v["print"], v["online"]))
    if v["authors"] and norm(v["authors"][0][1]) not in norm(t): bad.append("author " + v["authors"][0][1])
    if bad: print(n, bad, "|", t[:110])
