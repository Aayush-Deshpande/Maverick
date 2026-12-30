"""Title rules for survey version 4. A record passes with an engine or aircraft object AND a monitoring task in the title."""
import csv, re, html
from pathlib import Path
H = Path(__file__).resolve().parent
OBJ = r"\b(uavs?|unmanned|drones?|aircraft|aero-?|aeros?|aviation|aerospace|airliner|turbofans?|turbojets?|gas turbines?|piston|internal combustion|diesel|rotax|flight data|engines?|quadrotors?|quadcopters?|multirotors?|c-?mapss)"
TASK = r"(fault|anomal|diagnos|prognos|remaining useful|health|misfire|knock detect|condition monitor|predictive maintenance|digital twin|degradation|sensor valid|novelty)"
EX = r"(helicopter gearbox|electric vehicle|battery|pump|automobile sales|patient|clinical|covid|crop|wind turbine|railway|landing gear|structural health|composite)"
rows = list(csv.DictReader(open(H / "records.csv", encoding="utf-8"))); n = [len(rows)]
t = lambda r: html.unescape(re.sub(r"<[^>]+>", "", r["title"])).lower()
rows = [r for r in rows if r["doi"] and r["retracted"] != "True" and r["title"] and not re.search(r"^(retract|erratum|correction|editorial|call for)", t(r))]; n.append(len(rows))
rows = [r for r in rows if re.search(OBJ, t(r)) and re.search(TASK, t(r)) and not re.search(EX, t(r))]; n.append(len(rows))
eng = [r for r in rows if re.search(r"(engine|turbofan|turbojet|gas turbine|piston|diesel|rotax|propulsion|c-?mapss|misfire|(uav|unmanned|drone|flight data|aircraft|aviation).*(anomal|digital twin|health|telemetry|prognos))", t(r))]; n.append(len(eng))
with open(H / "title_pass.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, rows[0].keys()); w.writeheader(); w.writerows(eng)
if __name__ == "__main__":
    print("unique, usable record, object and task, engine or aircraft health:", n)
    import collections; print(sorted(collections.Counter((int(r["year"] or 0)//5)*5 for r in eng).items()))
    grp = {"piston/IC": r"piston|internal combustion|diesel|misfire|rotax|spark", "UAV": r"uav|unmanned|drone|quadrotor|multirotor", "twin": r"digital twin", "review": r"review|survey|overview|state of the art"}
    done=set()
    for g, p in grp.items():
        s = sorted([r for r in eng if re.search(p, t(r)) and r["doi"] not in done], key=lambda r: -int(r["cited"] or 0)); done |= {r["doi"] for r in s}
        print("\n##", g, len(s)); [print(r["cited"], r["year"], r["doi"], "|", t(r)[:115], "|", r["venue"][:32], "| A" if r["abstract"] else "") for r in s[:48]]
    s = sorted([r for r in eng if r["doi"] not in done], key=lambda r: -int(r["cited"] or 0)); print("\n## rest", len(s)); [print(r["cited"], r["year"], r["doi"], "|", t(r)[:115], "|", r["venue"][:32], "| A" if r["abstract"] else "") for r in s[:75]]
