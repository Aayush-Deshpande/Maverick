"""How fast the simulation really runs: simulated seconds per wall second over the last few seconds (D80)."""
from __future__ import annotations

from collections import deque
from typing import Deque, Optional, Tuple


class SpeedMeter:
    """Total simulated time divided by total wall time in a moving window. Averaging the speed of single ticks (until
    26 Dec 2026) counts short intervals too strongly: with uneven ticks the mean of 1 / dt is larger than 1 / mean of dt."""

    def __init__(self, window_s: float = 5.0) -> None:
        self.window_s = window_s
        self._points: Deque[Tuple[float, float]] = deque()          # (wall, simulated)

    def update(self, sim_s: float, wall_s: float) -> None:
        if self._points and sim_s < self._points[-1][1]:            # the engine clock was reset
            self._points.clear()
        self._points.append((wall_s, sim_s))
        while len(self._points) > 2 and self._points[1][0] <= wall_s - self.window_s:
            self._points.popleft()

    def _span(self) -> float:
        return self._points[-1][0] - self._points[0][0] if len(self._points) > 1 else 0.0

    @property
    def time_scale(self) -> Optional[float]:
        span = self._span()
        return (self._points[-1][1] - self._points[0][1]) / span if span > 0 else None

    @property
    def rate_hz(self) -> Optional[float]:
        """New states per wall second."""
        span = self._span()
        return (len(self._points) - 1) / span if span > 0 else None
