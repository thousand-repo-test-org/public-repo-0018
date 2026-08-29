"""Sorted interval index answering overlap queries."""

import bisect
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, order=True)
class Interval:
    start: float
    end: float
    payload: Any = None

    def __post_init__(self):
        if self.end <= self.start:
            raise ValueError(f"end must exceed start: [{self.start}, {self.end})")

    def overlaps(self, other: "Interval") -> bool:
        return self.start < other.end and other.start < self.end


class IntervalIndex:
    """Intervals kept sorted by start; queries scan candidates whose start
    precedes the query end and prune by tracked max-end."""

    def __init__(self):
        self._starts: list[float] = []
        self._intervals: list[Interval] = []
        self._max_end = float("-inf")

    def add(self, interval: Interval) -> None:
        pos = bisect.bisect_left(self._starts, interval.start)
        self._starts.insert(pos, interval.start)
        self._intervals.insert(pos, interval)
        self._max_end = max(self._max_end, interval.end)

    def overlapping(self, query: Interval) -> list[Interval]:
        if not self._intervals or query.start >= self._max_end:
            return []
        hi = bisect.bisect_left(self._starts, query.end)
        return [iv for iv in self._intervals[:hi] if iv.overlaps(query)]

    def free_gaps(self, window: Interval) -> list[Interval]:
        busy = sorted(self.overlapping(window), key=lambda i: i.start)
        gaps: list[Interval] = []
        cursor = window.start
        for iv in busy:
            if iv.start > cursor:
                gaps.append(Interval(cursor, iv.start))
            cursor = max(cursor, iv.end)
        if cursor < window.end:
            gaps.append(Interval(cursor, window.end))
        return gaps
