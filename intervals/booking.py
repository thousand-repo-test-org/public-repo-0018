"""Meeting booking on top of the interval index."""

from .tree import Interval, IntervalIndex


class BookingConflict(Exception):
    def __init__(self, conflicts: list[Interval]):
        super().__init__(f"{len(conflicts)} conflicting booking(s)")
        self.conflicts = conflicts


class Calendar:
    def __init__(self):
        self._index = IntervalIndex()

    def book(self, start: float, end: float, title: str) -> Interval:
        slot = Interval(start, end, title)
        conflicts = self._index.overlapping(slot)
        if conflicts:
            raise BookingConflict(conflicts)
        self._index.add(slot)
        return slot

    def suggest_slots(self, day_start: float, day_end: float, duration: float, limit: int = 3) -> list[Interval]:
        gaps = self._index.free_gaps(Interval(day_start, day_end))
        slots = [
            Interval(gap.start, gap.start + duration)
            for gap in gaps
            if gap.end - gap.start >= duration
        ]
        return slots[:limit]
