"""How often the search finds the right page (configs/knowledge/retrieval_eval.json).

recall@k: share of questions with a right page among the first k passages. MRR: mean of 1/rank of the first right page.
Chance: the same for passages in random order. The threshold table shows how many real questions and how many questions
without an answer would still get passages.

Usage: python scripts/knowledge/evaluate.py [--held-back]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402

from backend.knowledge.index import knowledge  # noqa: E402

K = knowledge()
SET = json.loads((ROOT / "configs" / "knowledge" / "retrieval_eval.json").read_text(encoding="utf-8"))
held = "--held-back" in sys.argv
items = [q for q in SET["questions"] if q["held_back"] == held]
rng = np.random.default_rng(1000)


def first_right(order, q) -> int:
    """Rank of the first right page, 0 when it is not among the first 10."""
    return next((n for n, p in enumerate(order[:10], start=1) if p["doc"] == q["doc"] and p["page"] in q["pages"]), 0)


ranks, chance, best = [], [], []
for q in items:
    ranked = K.ranked(q["question"], q["engine"])
    ranks.append(first_right([p for _, p in ranked], q))
    best.append(ranked[0][0])
    chance += [first_right([ranked[i][1] for i in rng.permutation(len(ranked))[:10]], q) for _ in range(50)]
ranks, chance = np.array(ranks), np.array(chance)
print(f"{len(items)} questions ({'held back' if held else 'used for choices'}), {len(K.passages)} passages")
for k in (1, 3, 4, 5):
    hit = (ranks > 0) & (ranks <= k)
    boot = [hit[rng.integers(0, len(hit), len(hit))].mean() for _ in range(4000)]
    print(f"recall@{k} {hit.mean():.2f} (95 % range {np.percentile(boot, 2.5):.2f} to {np.percentile(boot, 97.5):.2f}), "
          f"chance {((chance > 0) & (chance <= k)).mean():.2f}")
print(f"MRR {np.mean([1 / r if r else 0 for r in ranks]):.2f}")
print("not found in the first 5:", [q["question"] for q, r in zip(items, ranks) if not 0 < r <= 5])
nowhere = [K.ranked(q)[0][0] for q in SET["nowhere"][held::2]]
for t in (0.2, 0.25, 0.3, 0.35, 0.4):
    print(f"threshold {t}: real questions kept {np.mean(np.array(best) >= t):.2f}, questions without an answer kept {np.mean(np.array(nowhere) >= t):.2f}")
