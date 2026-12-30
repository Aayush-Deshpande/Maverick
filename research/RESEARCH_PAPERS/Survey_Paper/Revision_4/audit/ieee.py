# -*- coding: utf-8 -*-
"""IEEE reference text from the official Crossref records (refs.json). ref(doi) returns [(text, italic)]."""
import json, re, html
from pathlib import Path
D = {v["doi"].lower(): v for v in json.load(open(Path(__file__).with_name("refs.json"), encoding="utf-8")).values() if "doi" in v}
J = {"Applied Energy": "Appl. Energy", "Applied Sciences": "Appl. Sci.", "AIAA Journal": "AIAA J.", "CAAI Transactions on Intelligence Technology": "CAAI Trans. Intell. Technol.", "Chinese Journal of Aeronautics": "Chin. J. Aeronaut.", "Complex & Intelligent Systems": "Complex Intell. Syst.", "Computers, Materials & Continua": "Comput., Mater. Continua", "Connection Science": "Connect. Sci.", "Digital Twins and Applications": "Digit. Twins Appl.",
     "Eksploatacja i Niezawodność – Maintenance and Reliability": "Eksploat. Niezawodn.", "Engineering Applications of Artificial Intelligence": "Eng. Appl. Artif. Intell.", "IEEE Sensors Journal": "IEEE Sensors J.", "IEEE Transactions on Control Systems Technology": "IEEE Trans. Control Syst. Technol.", "IEEE Transactions on Cybernetics": "IEEE Trans. Cybern.", "IEEE Transactions on Industrial Electronics": "IEEE Trans. Ind. Electron.", "IEEE Transactions on Industrial Informatics": "IEEE Trans. Ind. Informat.", "IEEE Transactions on Instrumentation and Measurement": "IEEE Trans. Instrum. Meas.", "IEEE Transactions on Reliability": "IEEE Trans. Rel.", "IEEE Transactions on Vehicular Technology": "IEEE Trans. Veh. Technol.",
     "International Journal of Aerospace Engineering": "Int. J. Aerosp. Eng.", "Journal of Aircraft": "J. Aircr.", "Journal of Engineering for Gas Turbines and Power": "J. Eng. Gas Turbines Power", "Journal of Guidance, Control, and Dynamics": "J. Guid., Control, Dyn.", "Journal of Process Control": "J. Process Control", "Journal of Vibroengineering": "J. Vibroeng.", "Mechanical Systems and Signal Processing": "Mech. Syst. Signal Process.", "Nature Computational Science": "Nat. Comput. Sci.", "Nature Machine Intelligence": "Nat. Mach. Intell.", "Neural Computation": "Neural Comput.", "Ocean Engineering": "Ocean Eng.", "PLOS One": "PLoS One",
     "Proceedings of the National Academy of Sciences": "Proc. Nat. Acad. Sci. USA", "Reliability Engineering & System Safety": "Rel. Eng. Syst. Saf.", "Scientific Reports": "Sci. Rep.", "The Aeronautical Journal": "Aeronaut. J.", "The Annals of Statistics": "Ann. Statist.", "The International Journal of Robotics Research": "Int. J. Robot. Res.", "Transactions on Aerospace Research": "Trans. Aerosp. Res.", "npj Materials Degradation": "npj Mater. Degrad."}
C = {"10.1109/phm.2008.4711414": "Proc. Int. Conf. Prognostics Health Manage. (PHM)", "10.1109/icemi.2009.5274711": "Proc. 9th Int. Conf. Electron. Meas. Instrum. (ICEMI)", "10.1109/aus.2016.7748035": "Proc. IEEE Int. Conf. Aircraft Utility Syst. (AUS)", "10.1109/phm.2017.8079278": "Proc. Prognostics Syst. Health Manage. Conf. (PHM-Harbin)", "10.2514/6.1999-2528": "Proc. 35th Joint Propulsion Conf. Exhibit", "10.1145/3219819.3219845": "Proc. 24th ACM SIGKDD Int. Conf. Knowl. Discovery Data Mining", "10.1609/aaai.v36i7.20680": "Proc. AAAI Conf. Artif. Intell.", "10.1115/gt2003-38550": "Proc. ASME Turbo Expo", "10.1115/gt2018-76414": "Proc. ASME Turbo Expo", "10.1115/gt2014-27172": "Proc. ASME Turbo Expo"}
PAPER = {"10.1115/gt2003-38550": "Paper GT2003-38550", "10.1115/gt2018-76414": "Paper GT2018-76414", "10.1115/gt2014-27172": "Paper GT2014-27172", "10.2514/6.1999-2528": "Paper AIAA-99-2528"}
AU = {"10.1016/j.ress.2025.110919": [("", "Faizanbasha A."), ("U.", "Rizwan")], "10.1016/j.ymssp.2015.02.027": [("Jian", "Chen"), ("Robert Bond", "Randall")], "10.1109/icemi.2009.5274711": [("Baoan", "Li"), ("Zhihua", "Liu"), ("Xinjun", "Li")]}
PROPER = {w.lower(): w for w in "Kalman Bayesian Boeing Tennessee Eastman Unity Shapley Gaussian Mamba ReAct SHAP".split()}
def sentence(t):
    t = re.sub(r"\s+", " ", re.sub(r"[‐‑]", "-", html.unescape(re.sub(r"<[^>]+>", "", t)))).strip().rstrip(".").replace("Airworthiness—A Review", "Airworthiness: A Review").replace("Uncertainty- ", "Uncertainty-"); out = []; start = True
    for w in t.split(" "):
        parts = []
        for i, p in enumerate(w.split("-")):
            core = re.sub(r"[^A-Za-z]", "", p)
            if core.lower() in PROPER: q = re.sub(core, PROPER[core.lower()], p)
            elif sum(c.isupper() for c in core) > 1 or any(c.isdigit() for c in p) or (len(core) == 1 and i == 0 and core not in "Aa"): q = p
            else: q = p.lower(); q = re.sub(r"[a-zà-ÿ]", lambda m: m[0].upper(), q, count=1) if start and i == 0 else q
            parts.append(q)
        out.append("-".join(parts)); start = w.endswith((":", "?", "–"))
    return " ".join(out).replace("model context protocol", "Model Context Protocol")
def initials(g): return " ".join("-".join((x[0] if x[0].islower() and len(x.strip(".")) <= 3 else x[0].upper()) + "." for x in w.split("-") if x) for w in re.sub(r"\.", ". ", g).split() if w[0].isalpha())
def names(d, a):
    a = [((initials(g) + " " if g else "") + (f.title() if f.isupper() and len(f) > 1 else f)).strip() for g, f in AU.get(d, a)]
    return a[0] + " et al." if len(a) > 6 else a[0] if len(a) == 1 else " and ".join(a) if len(a) == 2 else ", ".join(a[:-1]) + ", and " + a[-1]
OTHER = {"NIPS2017": ("S. M. Lundberg and S.-I. Lee", "A unified approach to interpreting model predictions", "Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)", ", vol. 30, 2017, pp. 4765–4774."), "NIPS2020": ("P. Lewis et al.", "Retrieval-augmented generation for knowledge-intensive NLP tasks", "Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)", ", vol. 33, 2020, pp. 9459–9474."), "ICLR2023": ("S. Yao et al.", "ReAct: Synergizing reasoning and acting in language models", "Proc. Int. Conf. Learn. Represent. (ICLR)", ", 2023, arXiv:2210.03629.")}
def ref(url):
    if "doi.org/" not in url:
        a, t, v, e = OTHER["NIPS2017" if "/2017/" in url else "NIPS2020" if "/2020/" in url else "ICLR2023"]; return [(a + ", “" + t + ",” in ", False), (v, True), (e, False)]
    d = url.split("doi.org/")[1].lower(); m = D[d]; ven = html.unescape(m["venue"]); conf = d in C; pre = names(d, m["authors"]) + ", “" + sentence(m["title"]) + ",” " + ("in " if conf else ""); y = (m["print"][0] or m["issued"][0]); b = []
    pg = m["page"]; art = m["article"] or (pg if pg and "-" not in pg and not conf else None); pp = None
    if d == "10.1109/icemi.2009.5274711": pp = "pp. 4-813–4-817"
    elif pg and "-" in pg: pp = ("pp. " if len(set(pg.split("-"))) > 1 else "p. ") + pg.replace("-", "–")
    if d == "10.4271/950003": return [(pre, False), ("SAE Tech. Paper 950003", True), (", 1995, doi: " + m["doi"] + ".", False)]
    if d == "10.17531/ein/203458": art = "203458"
    if m["volume"] and d not in PAPER: b.append("vol. " + m["volume"].replace("-", "–"))
    if m["issue"]: b.append("no. " + m["issue"].replace("-", "–"))
    if conf: b += [str(y)] + ([PAPER[d]] if d in PAPER else []) + ([pp] if pp else [])
    else: b += ([pp] if pp else ["Art. no. " + art] if art else []) + [str(y)]
    return [(pre, False), (C.get(d) or J.get(ven, ven), True), (", " + ", ".join(b) + ", doi: " + m["doi"] + ".", False)]
if __name__ == "__main__":
    for l in re.findall(r"^\[(\d+)\] .+? (https?://\S+)$", open("../Survey_Paper_v4.md", encoding="utf-8").read(), re.M): print("[%s]" % l[0], "".join(t if not i else "_" + t + "_" for t, i in ref(l[1])))
