# -*- coding: utf-8 -*-
"""Writes Slide_Guide_<Name>.md for every member: the text on each slide, how to explain it, the terms, likely questions."""
import os
import ancontent as C, anscript as N
from anstory import S, NOTE
from anpapers import P, ALSO
from build_ppt import script, OUT

TITLES = {"title": "Title", "index": "Index", "intro": "Introduction", "problem": "The Problem in One Flight", "idea": "Our Idea: ANUMAAN", "team": "Team and Division of Work", "survey": "Literature Survey",
          "compare": "Comparing the Five Papers", "also": "We Also Used", "statement": "Problem Statement", "objectives": "Objectives and Scope", "method": "How We Built It", "arch": "System Architecture", "part": "My Part",
          "demo1": "One Fault in Our Application", "demo2": "One Fault in Our Application (continued)", "results": "Results", "feas": "Feasibility and Tech Stack", "limits": "Limits and Next Steps", "concl": "Conclusion", "refs": "References"}


def block(n, title, say, terms, qa, extra=""):
    t = "\n---\n\n## Slide %d: %s\n\n" % (n, title)
    if extra: t += extra + "\n"
    t += "**Say it like this**\n\n> " + say.replace("\n\n", "\n>\n> ") + "\n"
    if terms: t += "\n**What the terms on this slide mean**\n\n| On the slide | Meaning |\n|---|---|\n" + "".join("| %s | %s |\n" % (a, b.replace("|", "/")) for a, b in terms)
    if qa: t += "\n**Questions that may come**\n\n" + "".join("- **%s** %s\n" % q for q in qa)
    return t


def paper(n, k, i, notes_file):
    p, q, v = P[k], S[k], N.PAPER[k]
    t = "\n---\n\n## Slide %d: Paper %d, %s\n\n**%s**  \n%s, *%s*, %s\n\n" % (n, i, p["kind"], p["title"], p["cite"], p["journal"], p["doi"])
    t += "### How to explain it, step by step\n\n"
    for j, (h, x) in enumerate(zip(N.PARTS, v), 1): t += "%d. **%s.** %s\n" % (j, h, x[10].upper() + x[11:] if x.startswith("The idea: ") else x)
    t += "\n### What is written on the slide\n\n| Part of the slide | Text |\n|---|---|\n"
    t += "| The problem | %s |\n| Drawing | %s |\n" % (p["problem"], " → ".join("%s (%s)" % (a, b) for _, a, b in q["flow"]))
    if q["bars"]: t += "| Chart: %s | %s. *%s* |\n" % (q["bars"][0], ", ".join("%s: **%s**" % (a, l) for a, _, l in q["bars"][1]), NOTE[k])
    if q["photo"]: t += "| Photo | From the paper |\n"
    for h, f in [("Central idea", "how"), ("What came out", "found"), ("Weak point", "catch"), ("Why it is relevant for us", "why"), ("What we took from it", "took")]: t += "| %s | %s |\n" % (h, q[f])
    return t + "\nTerms, technical details and likely questions: [%s](Paper_Notes/%s)\n" % (notes_file[:-3], notes_file)


def guide(m):
    d = os.path.join(OUT, m["name"].replace(" ", "_")); says = script(m); notes = sorted(os.listdir(os.path.join(d, "Paper_Notes")))
    t = "# Slide guide: %s\n\nHow to explain every slide of [your presentation](Seminar_Presentation_%s.pptx). The same text is in the speaker notes of the PowerPoint file.\n\n" % (m["name"], m["name"].replace(" ", "_"))
    t += "**How to use it.** Do not learn it by heart. Read the part *Say it like this* two or three times and then say it in your own words. For a paper slide, always keep the same order: whose paper it is, the idea, what they did, what came out, the weak point, why it matters for ANUMAAN, what we took.\n\n"
    t += "**Your part:** %s (%s). **Your question:** %s\n\n**Time:** 26 slides are too many for a short talk. Slides 8 to 12 and 19 are yours alone, everything else is the same for all four. If you present together, each shared slide is shown only once.\n" % (m["short"], m["module"], m["ask"])
    n = 0
    for k in N.ORDER[0]:
        n += 1; _, terms, qa = N.COMMON[k]; t += block(n, TITLES[k], says[n - 1], terms, qa)
    for i, k in enumerate(m["papers"], 1):
        n += 1; t += paper(n, k, i, [f for f in notes if f.startswith("%02d_" % i)][0])
    for k in N.ORDER[1]:
        n += 1; _, terms, qa = N.PART[m["key"]] if k == "part" else N.COMMON[k]; say = says[n - 1]; extra = ""
        if k == "also":
            say = N.COMMON[k][0]; extra = "".join("- **%s:** %s *What we took:* %s\n" % (a, w, q) for _, a, w, q in ALSO[m["key"]]) + "\nMore about these three: [06_Further_Papers](Paper_Notes/06_Further_Papers.md)\n"
        if k == "compare":
            extra = "| " + " | ".join(C.COMPARE[m["key"]][0]) + " |\n|" + "---|" * 5 + "\n" + "".join("| " + " | ".join(r) + " |\n" for r in C.COMPARE[m["key"]][1:])
        t += block(n, TITLES[k] + (": " + m["short"] if k == "part" else ""), say, terms, qa, extra)
    assert n == 26 and "\u2014" not in t
    open(os.path.join(d, "Slide_Guide_%s.md" % m["name"].replace(" ", "_")), "w", encoding="utf-8").write(t); print(m["name"], len(t.split()), "words")


if __name__ == "__main__":
    for m in C.MEMBERS: guide(m)
