"""Fetch the Crossref record and an abstract for each source added in version 4."""
import json, re, time, html, urllib.request as R, urllib.parse as U
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent
D = """10.2514/3.60240 10.2514/3.11413 10.1115/gt2003-38550 10.1115/1.2718572 10.1109/tcst.2011.2177981 10.1109/tcst.2015.2480003 10.1016/j.ins.2013.05.032 10.2514/6.1999-2528 10.1016/j.apenergy.2017.04.048 10.3390/aerospace6070083 10.1016/j.ifacol.2024.07.193 10.1016/j.ymssp.2005.09.012
10.1155/2011/154798 10.2514/1.j055201 10.1007/s00170-021-06976-w 10.1016/j.energy.2023.126894 10.1115/gt2018-76414 10.3390/aerospace10090789 10.1109/jsen.2024.3400249 10.1038/s41598-021-04545-5 10.1109/tr.2026.3686412
10.4271/950003 10.1016/j.ymssp.2015.02.027 10.1016/j.measurement.2014.01.018 10.1016/j.measurement.2018.04.062 10.1049/cit2.12170 10.1109/tvt.2014.2317736 10.1016/j.measurement.2024.114338 10.1109/tie.2012.2193855
10.1016/j.cja.2018.12.011 10.1177/0278364920966642 10.1109/phm.2017.8079278 10.3390/drones9060408 10.3390/aerospace8040103 10.3390/s21155200 10.1109/icemi.2009.5274711 10.20910/jase.2017.11.4.22 10.21595/jve.2022.22479 10.1109/tii.2026.3758264
10.1016/j.ast.2021.107311 10.1016/j.ast.2021.107031 10.3390/machines9120337
10.1109/phm.2008.4711414 10.1109/aus.2016.7748035 10.1016/j.ress.2018.11.027 10.1109/tim.2021.3126006 10.1016/j.eswa.2023.121859 10.1109/tcyb.2021.3124838 10.1016/j.ress.2022.108341 10.1016/j.ress.2022.108908 10.1109/tim.2023.3322481""".split()
def get(u):
    for k in range(3):
        try: return json.load(R.urlopen(R.Request(u, headers={"User-Agent": "literature-search/1.0"}), timeout=30))
        except Exception as e:
            if "404" in str(e): return None
            time.sleep(1.5 + 2 * k)
def one(d):
    m = (get("https://api.crossref.org/works/" + U.quote(d)) or {}).get("message"); a = ""
    if m: a = html.unescape(re.sub(r"<[^>]+>", " ", m.get("abstract") or ""))
    if len(a) < 150:
        w = get("https://api.openalex.org/works/doi:" + d) or {}; inv = w.get("abstract_inverted_index") or {}
        a = " ".join(x for _, x in sorted((p, t) for t, ps in inv.items() for p in ps)) or a
    if len(a) < 150: a = (get("https://api.semanticscholar.org/graph/v1/paper/DOI:" + d + "?fields=abstract") or {}).get("abstract") or a
    return d, m, re.sub(r"\s+", " ", a)
with ThreadPoolExecutor(5) as ex: res = list(ex.map(one, D))
out = {}
for d, m, a in res:
    if not m: print("NO CROSSREF", d); continue
    out[d] = dict(title=m["title"][0], authors=[(x.get("given", ""), x.get("family", x.get("name", ""))) for x in m.get("author", [])], year=m["issued"]["date-parts"][0][0], venue=(m.get("container-title") or [""])[0], volume=m.get("volume"), issue=m.get("issue"), page=m.get("page"), article=m.get("article-number"), type=m["type"], publisher=m["publisher"], update=[u.get("type") for u in m.get("update-to", [])], abstract=a)
json.dump(out, open(H / "picks.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for d, v in out.items(): print("\n#", d, "|", v["authors"][0][1] if v["authors"] else "?", len(v["authors"]), v["year"], "|", v["title"], "|", v["venue"], v["volume"], v["issue"], v["page"] or v["article"], "\n", v["abstract"][:1150] or "NO ABSTRACT")
