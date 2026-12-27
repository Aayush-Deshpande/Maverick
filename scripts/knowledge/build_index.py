"""Make data/knowledge/ from the documents in configs/knowledge/manuals.json. Run it after changing a document, docs_site/technical
or the way passages are cut, and commit the result; tests/knowledge/test_index.py fails when it is out of date.

Needs pypdfium2 (requirements-dev) and every document, also the ones kept only on the developer's computer
(docs/reference/SOURCES.txt). The server needs neither.

Usage: python scripts/knowledge/build_index.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402

from backend.knowledge.index import CONFIG, DATA, PASSAGES, VECTORS, Encoder  # noqa: E402
from scripts.knowledge.passages import passages  # noqa: E402


def fingerprint(doc: Dict[str, Any]) -> str:
    """Changes when the document changes; line endings do not count for our own text."""
    path, h = ROOT / doc["path"], hashlib.sha256()
    for f in sorted(path.glob("[0-9]*.md")) if path.is_dir() else [path]:
        data = f.read_bytes()
        h.update(data.replace(b"\r\n", b"\n") if f.suffix == ".md" else data)
    return h.hexdigest()


def main() -> None:
    docs = json.loads(CONFIG.read_text(encoding="utf-8"))["documents"]
    missing = [d["path"] for d in docs if not (ROOT / d["path"]).exists()]
    if missing:
        raise SystemExit(f"missing on this computer (see docs/reference/SOURCES.txt): {missing}")
    encode, kept, vectors = Encoder(), [], []
    for d in docs:
        found = passages(d)
        for p in found:
            vectors.append(encode(f"{d['name']} > {p['heading']}\n{p['text']}"))
            kept.append(p if d["text"] else {k: v for k, v in p.items() if k != "text"})
        print(f"{d['id']}: {len(found)} passages")
    lines = ",\n".join(json.dumps(p, ensure_ascii=False) for p in kept)       # one per line: readable changes in git
    sources = json.dumps({d["id"]: fingerprint(d) for d in docs})
    (DATA / PASSAGES).write_text(f'{{"sources": {sources},\n"passages": [\n{lines}\n]}}\n', encoding="utf-8", newline="\n")
    np.save(DATA / VECTORS, np.array(vectors, np.float16))


if __name__ == "__main__":
    main()
