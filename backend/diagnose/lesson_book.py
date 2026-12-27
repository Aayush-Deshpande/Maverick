"""What the fault memory (D92) learned from signed-off repairs, kept on disk so a restart does not forget it (D118).

One small JSON file per engine under var/learned: the newest KEEP lessons, each with the names of its channels. Only an
installation that belongs to its operators keeps a book (shared mode, backend/runtime/singleton.py). On a public server
every visitor can sign off a repair, so there nothing is kept: strangers must not teach the memory."""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Sequence

logger = logging.getLogger("anumaan.lessons")
KEEP = 500                                        # about 0.2 MB per engine at most


class LessonBook:
    def __init__(self, file: Path) -> None:
        self.file = file
        self.lessons: List[Dict[str, Any]] = []
        if file.exists():
            try:
                kept = json.loads(file.read_text(encoding="utf-8"))["lessons"]
                self.lessons = [{"key": list(x["key"]), "channels": list(x["channels"]), "z": [None if v is None else float(v) for v in x["z"]]} for x in kept][-KEEP:]
            except (ValueError, KeyError, TypeError, OSError) as exc:
                aside = file.with_suffix(".unreadable.json")      # never overwritten: a person may still rescue it
                logger.error("%s cannot be read (%s): kept as %s, starting an empty book", file, exc, aside.name)
                os.replace(file, aside)

    def teach(self, memory: Any, channels: Sequence[str]) -> int:
        """Repeat the lessons to a new memory. One recorded with other channels than this engine has now is left out."""
        n = 0
        for x in self.lessons:
            if x["channels"] == list(channels):
                memory.learn(tuple(x["key"]), [float("nan") if v is None else v for v in x["z"]])
                n += 1
        return n

    def add(self, key: Sequence[Any], z: Sequence[float], channels: Sequence[str]) -> None:
        self.lessons.append({"key": list(key), "channels": list(channels), "z": [None if v != v else round(float(v), 4) for v in z]})
        del self.lessons[:-KEEP]
        tmp = self.file.with_suffix(".tmp")
        tmp.write_text(json.dumps({"lessons": self.lessons}), encoding="utf-8")
        os.replace(tmp, self.file)
