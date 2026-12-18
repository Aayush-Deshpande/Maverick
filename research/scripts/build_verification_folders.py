"""Mirror research/papers/<Member>/NN_<Title>.pdf in research/verification:
Journal_Scopus_ISSN/<Member>/NN_<Title>.png   Scopus Sources searched by the journal ISSN
Journal_Scopus_Title/<Member>/NN_<Title>.png  Scopus Sources searched by the journal title (our row highlighted)
Paper_Scopus/<Member>/NN_<Title>.png    the paper on an author's Scopus profile (only papers found without login)
Source screenshots: scripts/_sources/ (see its README.md).
"""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_member_lists import SCREENSHOT  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
VER = os.path.join(ROOT, "verification")
RAW_T = os.path.join(HERE, "_sources", "journal_title")
RAW_V, RAW_A = os.path.join(HERE, "_sources", "journal_issn"), os.path.join(HERE, "_sources", "paper_profile")


def main():
    rows = json.load(open(os.path.join(ROOT, "papers", "_verification.json"), encoding="utf-8"))
    n_j = n_p = 0
    for r in rows:
        member, pdf = r["file"].split("/")
        base = os.path.splitext(pdf)[0]
        code = member[:3] + pdf[:2]
        for sub, raw in (("Journal_Scopus_ISSN", RAW_V), ("Journal_Scopus_Title", RAW_T)):
            dst = os.path.join(VER, sub, member)
            os.makedirs(dst, exist_ok=True)
            shutil.copy2(os.path.join(raw, SCREENSHOT[r["journal"]] + ".png"), os.path.join(dst, base + ".png"))
        n_j += 1
        art = os.path.join(RAW_A, code + ".png")
        if os.path.exists(art):
            dst = os.path.join(VER, "Paper_Scopus", member)
            os.makedirs(dst, exist_ok=True)
            shutil.copy2(art, os.path.join(dst, base + ".png"))
            n_p += 1
    print(n_j, "papers x 2 journal screenshots (ISSN, title);", n_p, "paper screenshots")


if __name__ == "__main__":
    main()
