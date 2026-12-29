"""Write research/papers/<Member>/PAPERS.md: every paper in that member's folder with full bibliographic data
(Crossref, from _verification.json), the abstract (OpenAlex, cached in _abstracts.json), Scopus details
(CiteScore read on scopus.com/sources, screenshot path) and our relevance notes (build_roster.NOTES).
"""
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_roster import CITESCORE, NOTES  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PAPERS = os.path.join(HERE, "..", "papers")
SHOTS = "../../verification/Journal_Scopus_Title"
VER = "../../verification"
MAILTO = os.environ.get("CROSSREF_MAILTO", "")  # contact address for the polite pool, set it locally
SOURCES = {}  # doi -> {doi_url, landing, pdf}: papers/_sources.json (Unpaywall, MDPI/PMC pages filled in)
SCOPUS_ID = {  # Scopus Source ID per journal, read on scopus.com/sources (verification/Journal_Scopus_Coverage.md)
    "Processes": "21100838131", "Sensors": "130124", "Electronics": "21100829272", "npj Materials Degradation": "21101040668",
    "IEEE Access": "21100374601", "Journal of Intelligent & Robotic Systems": "24360",
    "International Journal of Prognostics and Health Management": "21100283367", "Applied Sciences": "21100829268",
    "Frontiers in Artificial Intelligence": "21101062817", "Aerospace": "21100853739", "Technologies": "21101133613",
    "Scientific Reports": "21100200805", "Connection Science": "24173", "Information": "21100223111",
    "Mathematics": "21100830702", "Transactions on Aerospace Research": "21101374362", "Computers": "21100886391",
    "Computers, Materials & Continua": "24364", "Complex & Intelligent Systems": "21101095931",
    "Eksploatacja i Niezawodność – Maintenance and Reliability": "19700182638", "PLOS One": "10600153309",
    "Heliyon": "21100411756",
}

SCREENSHOT = {
    "Processes": "Processes", "Sensors": "Sensors", "npj Materials Degradation": "npj_Materials_Degradation",
    "Electronics": "Electronics", "IEEE Access": "IEEE_Access", "Applied Sciences": "Applied_Sciences",
    "Frontiers in Artificial Intelligence": "Frontiers_in_AI", "Aerospace": "Aerospace",
    "Journal of Intelligent & Robotic Systems": "J_Intelligent_Robotic_Systems",
    "International Journal of Prognostics and Health Management": "IJPHM", "Scientific Reports": "Scientific_Reports",
    "Connection Science": "Connection_Science", "Information": "Information", "Mathematics": "Mathematics",
    "Technologies": "Technologies", "Transactions on Aerospace Research": "Trans_Aerospace_Research_e",
    "Computers": "Computers", "Complex & Intelligent Systems": "Complex_Intelligent_Systems",
    "Eksploatacja i Niezawodność – Maintenance and Reliability": "Eksploatacja_Niezawodnosc", "PLOS One": "PLOS_One",
    "Computers, Materials & Continua": "Computers_Materials_Continua", "Heliyon": "Heliyon",
}

MEMBERS = {
    "Aayush_Deshpande": ("Aayush Deshpande", "RBT24CB045", "M1: Digital twin platform and real-time data pipeline",
                         "How are AI digital twins for engine monitoring built as software, and how do live sensor data reach the AI and the operator safely and in real time?",
                         "CAN / SAE J1939 data link and CAN intrusion detection; the Frame stream and quality flags; Unscented Kalman Filter and virtual sensors; FastAPI + WebSocket runtime for five engines; React + three.js console and 3D engine twin."),
    "Prasad_Bhalerao": ("Prasad Bhalerao", "RBT24CB026", "M2: AI anomaly detection on engine sensor data",
                        "How can ML spot abnormal engine behaviour earlier than fixed red lines, without false alarms?",
                        "Residuals (measured minus expected), per-engine calibration, Mahalanobis / FlyHash / autoencoder scorers, split-conformal alarm thresholds, 3-of-5 persistence gate, CUSUM slow-drift channel, sensor fault checks."),
    "Krushna_Bade": ("Krushna Bade", "RBT24CB002", "M3: Fault diagnosis, explainable AI and the maintenance copilot",
                     "Once something looks wrong, how does AI name the faulty part, explain why, and tell the technician what to do?",
                     "Bayesian fault isolation on fault signatures measured in the simulator, sensor-vs-engine fault separation, GO/ADVISORY/CAUTION/NO-GO grading, maintenance directives, 3D part highlight, copilot that answers from live state and real manuals (RAG) and never makes the decision."),
    "Suyash_Deshmukh": ("Suyash Deshmukh", "RBT24CB022", "M4: Remaining useful life, maintenance decisions and mission reliability (and evaluation)",
                        "How long can the engine keep running, how sure are we, and can the next mission be flown safely?",
                        "Gradient-boosted RUL with split-conformal 95 % intervals (C-MAPSS), Theil-Sen trends and time-to-limit, Monte Carlo mission reliability, glide reachability, benchmarks (C-MAPSS, NASA ACES, 142-fault injection test)."),
}


def abstracts(rows):
    cache_path = os.path.join(PAPERS, "_abstracts.json")
    cache = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {}
    for r in rows:
        if r["doi"] in cache:
            continue
        text = ""
        try:
            j = json.load(urllib.request.urlopen(f"https://api.openalex.org/works/doi:{r['doi']}?mailto={MAILTO}", timeout=60))
            inv = j.get("abstract_inverted_index") or {}
            text = " ".join(w for _, w in sorted((p, w) for w, ps in inv.items() for p in ps))
        except Exception:
            pass
        cache[r["doi"]] = text
        time.sleep(0.3)
    json.dump(cache, open(cache_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return cache


def ieee(r):
    names = [f"{g[0]}. {f}" if g else f for g, f in r["authors"]]
    who = names[0] if len(names) == 1 else (", ".join(names[:-1]) + ", and " + names[-1] if len(names) <= 6 else names[0] + " et al.")
    where = f"*{r['journal']}*"
    if r["vol"]:
        where += f", vol. {r['vol']}"
    if r["issue"]:
        where += f", no. {r['issue']}"
    if r["art"]:
        where += (f", pp. {r['art']}" if "-" in str(r["art"]) else f", art. no. {r['art']}")
    return f'{who}, "{r["title"]}," {where}, {r["year"]}, doi: {r["doi"]}.'


def main():
    rows = json.load(open(os.path.join(PAPERS, "_verification.json"), encoding="utf-8"))
    abs_ = abstracts(rows)
    global SOURCES
    SOURCES = json.load(open(os.path.join(PAPERS, "_sources.json"), encoding="utf-8"))
    for folder, (name, prn, module, question, owns) in MEMBERS.items():
        mine = sorted((r for r in rows if r["file"].startswith(folder)), key=lambda r: r["file"])
        out = [f"# {name} ({prn}): paper list", "",
               f"**Module:** {module}  ", f"**Research question:** {question}  ",
               f"**What this member explains in ANUMAAN:** {owns}", "",
               "Files 01-05 are the recommended five, in order; 06 onwards are alternatives in order of relevance. "
               "Every paper passed: PDF title and first author match Crossref; DOI real and not retracted; journal found on "
               "https://www.scopus.com/sources (screenshot linked). Numbers from the papers are checked against the PDF when the study notes are written.", "",
               "## Summary", "", "| # | Pick | Title | First author | Journal | Year | CiteScore | Type |", "|---|---|---|---|---|---|---|---|"]
        for r in mine:
            num = os.path.basename(r["file"])[:2]
            pick = "★ recommended" if int(num) <= 5 else "alternative"
            out.append(f'| {num} | {pick} | {r["title"]} | {r["authors"][0][1]} | {r["journal"]} | {r["year"]} | {CITESCORE.get(r["journal"], "?")} | {NOTES[r["doi"]][1]} |')
        out.append("")
        for r in mine:
            num = os.path.basename(r["file"])[:2]
            _, kind, what, part, ps = NOTES[r["doi"]]
            pick = "★ Recommended" if int(num) <= 5 else "Alternative"
            authors = ", ".join(f"{g} {f}".strip() for g, f in r["authors"])
            loc = ", ".join(x for x in [f"vol. {r['vol']}" if r["vol"] else "", f"no. {r['issue']}" if r["issue"] else "",
                                        (f"pp. {r['art']}" if "-" in str(r["art"]) else f"art. {r['art']}") if r["art"] else ""] if x)
            base = os.path.splitext(os.path.basename(r["file"]))[0]
            shot = f"{SHOTS}/{folder}/{base}.png"
            src = SOURCES[r["doi"]]
            proof = f"[by title]({shot}), [by ISSN]({VER}/Journal_Scopus_ISSN/{folder}/{base}.png)"
            if os.path.exists(os.path.join(HERE, "..", "verification", "Paper_Scopus", folder, base + ".png")):
                proof += f", [paper on author profile]({VER}/Paper_Scopus/{folder}/{base}.png)"
            out += [f"## {num}. {r['title']}", "",
                    "| Field | Value |", "|---|---|",
                    f"| Pick | {pick} |",
                    f"| Authors | {authors} |",
                    f"| Journal | {r['journal']}{' (' + loc + ')' if loc else ''} |",
                    f"| Year | {r['year']} |",
                    f"| Publisher | {r['publisher']} |",
                    f"| DOI | [{r['doi']}](https://doi.org/{r['doi']}) |",
                    f"| ISSN | {', '.join(r['issn'])} |",
                    f"| Publisher page | {src['landing']} |",
                    f"| PDF source (where we downloaded it) | {src['pdf'] or 'publisher page above (download from there)'} |",
                    f"| Scopus journal page | https://www.scopus.com/sourceid/{SCOPUS_ID[r['journal']]} |",
                    f"| Scopus proof | indexed; CiteScore 2025 {CITESCORE.get(r['journal'], '?')}; screenshots: {proof} |",
                    f"| Paper type | {kind} |",
                    f"| Length | {r['pages']} pages |",
                    f"| PDF | [{os.path.basename(r['file'])}]({os.path.basename(r['file'])}) |", "",
                    f"**What it does (plain words):** {what}.", "",
                    f"**Why it matters for ANUMAAN:** {part}.", "",
                    f"**SIH-26054 item it supports:** {ps}.", "",
                    f"**Abstract (from the publisher):** {abs_.get(r['doi']) or 'not available from OpenAlex; read the PDF.'}", "",
                    f"**IEEE reference:** {ieee(r)}", ""]
        open(os.path.join(PAPERS, folder, "PAPERS.md"), "w", encoding="utf-8").write("\n".join(out))
        print(folder, len(mine), "papers")


if __name__ == "__main__":
    main()
