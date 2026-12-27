"""Cut the documents of configs/knowledge/manuals.json into passages that follow their sections.

A passage is part of one section on one page, so a citation is exact, and it is cut between lines, so a table row stays whole.
It knows its heading, for example "4.9) Oil pressure below minimum - during flight".
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Iterator, List, Tuple

ROOT = Path(__file__).resolve().parents[2]
MAX_CHARS = 1200                 # about 300 tokens
MIN_CHARS = 60                   # less than this is a caption or a stray line: it joins the next passage
EVERYWHERE = 0.25                # a line on this share of the pages is a header or footer
HEADINGS = {"numbers": re.compile(r"^(?:\d{1,2}(?:\.\d{1,2}){0,3}\)|\d{1,2}(?:\.\d{1,2}){1,3}\.?|\d{1,2}\.|[IVX]{1,4}\.|Model)\s+[A-Z(][^.;:!]{2,90}$"),
            "capitals": re.compile(r"^(?=(?:.*[A-Z]){6})[A-Z][A-Z0-9 ,/&()\-]{5,80}$")}
CONTENTS = re.compile(r"(?:\. ?){5,}|^(?:page|Seite) ?\d+[-–]\d+$", re.M)


def _pages(path: Path) -> List[List[str]]:
    import pypdfium2
    pdf = pypdfium2.PdfDocument(str(path))
    pages = [pdf[i].get_textpage().get_text_range().replace("￾", "").replace("�", "").splitlines() for i in range(len(pdf))]
    return [[re.sub(r"\s+", " ", line).strip() for line in p] for p in pages]


def _without_headers(pages: List[List[str]]) -> List[List[str]]:
    def shape(line: str) -> str:
        return re.sub(r"\d+", "#", line)
    seen = Counter(s for p in pages for s in {shape(x) for x in p})
    limit = max(3, EVERYWHERE * len(pages))
    return [[x for x in p if x and seen[shape(x)] < limit] for p in pages]


def _is_contents(lines: List[str]) -> bool:
    text = "\n".join(lines)
    return len(CONTENTS.findall(text)) > 4


def _cut(lines: List[str]) -> Iterator[str]:
    part: List[str] = []
    for line in lines:
        if part and sum(map(len, part)) + len(part) + len(line) > MAX_CHARS:
            yield "\n".join(part)
            part = []
        part.append(line)
    if part:
        yield "\n".join(part)


def pdf_passages(path: Path, headings: str) -> Iterator[Tuple[int, str, str]]:
    """(page, heading, text)"""
    heading = ""
    for number, lines in enumerate(_without_headers(_pages(path)), start=1):
        if _is_contents(lines):
            continue
        blocks: List[Tuple[str, List[str]]] = [(heading, [])]
        for line in lines:
            if HEADINGS[headings].match(line):
                heading = line
                if sum(map(len, blocks[-1][1])) < MIN_CHARS:             # a heading right after a heading
                    blocks[-1] = (heading, blocks[-1][1])
                else:
                    blocks.append((heading, []))
            else:
                blocks[-1][1].append(line)
        for title, body in blocks:
            for text in _cut(body):
                if len(text) >= MIN_CHARS:
                    yield number, title, text


def markdown_passages(path: Path) -> Iterator[Tuple[int, str, str]]:
    """Our own documentation: page is the number of the chapter."""
    text = re.sub(r"^---\n.*?\n---\n", "", path.read_text(encoding="utf-8"), flags=re.S)
    text = re.sub(r"```mermaid.*?```", "", text, flags=re.S)
    chapter = int(path.name.split("-")[0])
    top = next((m.group(1) for m in re.finditer(r"^# (.+)$", text, re.M)), path.stem)
    for part in re.split(r"^(?=#{1,3} )", text, flags=re.M):
        title, _, body = part.partition("\n")
        lines = [x.strip() for x in body.splitlines() if x.strip()]
        head = title.lstrip("# ").strip()
        if head.lower() in ("related systems", "where to read next"):       # links only
            continue
        for piece in _cut(lines):
            if len(piece) >= MIN_CHARS:
                yield chapter, top if head == top else f"{top} > {head}", piece


def passages(doc: Dict[str, Any]) -> List[Dict[str, Any]]:
    path = ROOT / doc["path"]
    found = (x for f in sorted(path.glob("[0-9]*.md")) for x in markdown_passages(f)) if path.is_dir() else pdf_passages(path, doc["headings"])
    return [{"doc": doc["id"], "page": page, "heading": title, "text": text} for page, title, text in found]
