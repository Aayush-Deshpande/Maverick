"""Search for survey version 4: 16 queries, OpenAlex and Crossref, no year limit, up to 200 records each. No contact address is sent."""
import csv, json, re, time, urllib.parse as U, urllib.request as R
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent
Q = ["UAV piston engine fault diagnosis", "aircraft piston engine health monitoring", "general aviation engine anomaly detection", "aero engine digital twin", "digital twin aircraft health management", "UAV telemetry anomaly detection deep learning",
     "gas turbine engine model-based fault detection Kalman filter", "aircraft engine sensor fault detection", "aircraft engine fault diagnosis deep learning", "internal combustion engine misfire detection neural network", "transfer learning engine fault diagnosis simulation to real",
     "aero engine remaining useful life prediction", "remaining useful life uncertainty prediction interval turbofan", "predictive maintenance aircraft engine decision", "UAV propulsion system prognostics health management", "large language model maintenance fault diagnosis"]
def get(u):
    for k in range(4):
        try: return json.load(R.urlopen(R.Request(u, headers={"User-Agent": "literature-search/1.0"}), timeout=50))
        except Exception as e: err = e; time.sleep(2 + 3 * k)
    print("FAILED", u[:110], err); return None
def oa(q):
    d = get("https://api.openalex.org/works?per-page=200&filter=type:article|review&search=" + U.quote(q)); out = []
    for w in (d or {}).get("results", []):
        inv = w.get("abstract_inverted_index") or {}; ab = " ".join(x for _, x in sorted((p, t) for t, ps in inv.items() for p in ps))
        loc = (w.get("primary_location") or {}).get("source") or {}
        out.append((q, "OpenAlex", (w.get("doi") or "").replace("https://doi.org/", "").lower(), w.get("title") or "", w.get("publication_year"), loc.get("display_name") or "", loc.get("host_organization_name") or "", w.get("cited_by_count"), w.get("is_retracted"), ab))
    return out, (d or {}).get("meta", {}).get("count")
def cr(q):
    d = get("https://api.crossref.org/works?rows=200&filter=type:journal-article,type:proceedings-article&select=DOI,title,issued,container-title,publisher,is-referenced-by-count,abstract&query.bibliographic=" + U.quote(q)); out = []
    for w in ((d or {}).get("message") or {}).get("items", []):
        out.append((q, "Crossref", w["DOI"].lower(), (w.get("title") or [""])[0], ((w.get("issued") or {}).get("date-parts") or [[None]])[0][0], (w.get("container-title") or [""])[0], w.get("publisher") or "", w.get("is-referenced-by-count"), "", re.sub(r"<[^>]+>", " ", w.get("abstract") or "")))
    return out, ((d or {}).get("message") or {}).get("total-results")
if __name__ == "__main__":
    jobs = [(f, q) for q in Q for f in (oa, cr)]
    with ThreadPoolExecutor(4) as ex: res = list(ex.map(lambda j: j[0](j[1]), jobs))
    with open(H / "query_log.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["date", "source", "query", "records_taken", "total_hits"]); [w.writerow(["2026-12-30", "OpenAlex" if f is oa else "Crossref", q, len(r), n]) for (f, q), (r, n) in zip(jobs, res)]
    rows = [x for r, _ in res for x in r]; seen = {}
    for x in rows:
        k = x[2] or re.sub(r"\W", "", x[3].lower())
        if k not in seen: seen[k] = list(x) + [1]
        else:
            seen[k][-1] += 1
            if len(x[9]) > len(seen[k][9]): seen[k][9] = x[9]
            seen[k][7] = max(seen[k][7] or 0, x[7] or 0)
    with open(H / "records.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow("query source doi title year venue publisher cited retracted abstract hits".split()); w.writerows(seen.values())
    print(len(rows), "records,", len(seen), "unique")
