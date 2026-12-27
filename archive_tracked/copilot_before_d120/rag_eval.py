"""AI-04: retrieval quality of the manual index (backend/knowledge/manual_index.py) on configs/knowledge/retrieval_eval.json.

recall@k: share of questions with at least one ground-truth page in the top k hits. MRR: mean of 1/rank of the first
ground-truth page (0 when none in the top k). Ground truth = pages of the expected document whose text matches the
item's evidence phrase. Baseline (D17 null control): the same metrics for a ranker that returns pages in random order
from all documents, averaged over 200 shuffles.

Usage: python scripts/verify/rag_eval.py [k]
"""
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from backend.knowledge.manual_index import manual_index  # noqa: E402

K = int(sys.argv[1]) if len(sys.argv) > 1 else 5
items = json.loads((ROOT / "configs" / "knowledge" / "retrieval_eval.json").read_text(encoding="utf-8"))["items"]
idx = manual_index()
titles = {d["id"]: d["title"] for d in idx.docs}
pages = sorted({(c["doc"], c["page"]) for c in idx.chunks})


def truth(item):
    rx = re.compile(item["evidence"], re.I)
    return {(c["doc"], c["page"]) for c in idx.chunks if c["doc"] == item["doc"] and rx.search(c["text"])}


def score(ranked, gold):
    for r, key in enumerate(ranked[:K], start=1):
        if key in gold:
            return 1.0, 1.0 / r
    return 0.0, 0.0


hits, rr, rows = [], [], []
by_title = {v: k for k, v in titles.items()}
for it in items:
    gold = truth(it)
    ranked = [(by_title[h["document"]], h["page"]) for h in idx.search(it["question"], top_k=K)]
    h, r = score(ranked, gold)
    hits.append(h)
    rr.append(r)
    rows.append((it["question"], len(gold), h, r))

rnd = random.Random(1000)                                # null control (test offset >= 1000, D17)
base_h, base_r = [], []
for _ in range(200):
    for it in items:
        gold = truth(it)
        order = pages[:]
        rnd.shuffle(order)
        h, r = score(order, gold)
        base_h.append(h)
        base_r.append(r)

print(f"{len(items)} questions, {len(pages)} pages in {len(idx.docs)} documents, k={K}")
print(f"recall@{K} {sum(hits) / len(hits):.2f}  MRR {sum(rr) / len(rr):.2f}   "
      f"(random-order baseline: recall@{K} {sum(base_h) / len(base_h):.3f}, MRR {sum(base_r) / len(base_r):.3f})")
for q, n, h, r in rows:
    print(f"  {'HIT ' if h else 'miss'} rr={r:.2f} gold_pages={n:2d}  {q}")
