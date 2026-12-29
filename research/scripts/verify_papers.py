"""Checks 1 and 2 of the playbook for every paper in research/papers/_doi_map.txt ("<pdf path> | <doi>").

1. The PDF is the paper: Crossref title words and first-author surname appear on the PDF's first two pages.
2. The DOI is real: Crossref returns it, and it carries no retraction or removal notice.
Writes research/papers/_verification.json (bibliographic fields from Crossref) and prints any failures.
"""
import json
import os
import re
import sys
import time
import unicodedata
import urllib.request

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
PAPERS = os.path.join(HERE, "..", "papers")
MAILTO = os.environ.get("CROSSREF_MAILTO", "")  # contact address for the polite pool, set it locally


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s)


def crossref(doi):
    for _ in range(4):
        try:
            url = f"https://api.crossref.org/works/{doi}?mailto={MAILTO}"
            return json.load(urllib.request.urlopen(url, timeout=60))["message"]
        except Exception:
            time.sleep(5)
    raise RuntimeError(f"Crossref unreachable for {doi}")


def check(path, doi):
    m = crossref(doi)
    title = re.sub(r"<[^>]+>", "", m["title"][0])
    first = m["author"][0].get("family", "")
    doc = pymupdf.open(os.path.join(PAPERS, path))
    text = norm(" ".join(doc[i].get_text() for i in range(min(2, len(doc)))))
    words = [w for w in norm(title).split() if len(w) > 3]
    hit = sum(w in text for w in words) / max(1, len(words))
    return dict(
        file=path, doi=doi, title=title,
        authors=[(a.get("given", ""), a.get("family", "")) for a in m["author"]],
        journal=(m.get("container-title") or [""])[0].replace("&amp;", "&"),
        year=m["issued"]["date-parts"][0][0], vol=m.get("volume", ""), issue=m.get("issue", ""),
        art=m.get("article-number") or m.get("page", ""), publisher=m.get("publisher"), issn=m.get("ISSN", []),
        title_match=round(hit, 2), author_match=norm(first).strip() in text,
        retracted=any(u.get("type") in ("retraction", "removal") for u in m.get("update-to", [])),
        pages=len(doc),
    )


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    rows = []
    for line in open(os.path.join(PAPERS, "_doi_map.txt"), encoding="utf-8"):
        if line.strip():
            path, doi = [x.strip() for x in line.split("|")]
            rows.append(check(path, doi))
            time.sleep(0.4)
    json.dump(rows, open(os.path.join(PAPERS, "_verification.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    bad = [r["file"] for r in rows if r["title_match"] < 0.9 or not r["author_match"] or r["retracted"]]
    print(len(rows), "papers checked; failures:", bad or "none")


if __name__ == "__main__":
    main()
