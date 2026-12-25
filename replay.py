"""Small, synthetic as-of replay. No submitted row is embedded here."""
from dataclasses import dataclass
from itertools import groupby
from operator import attrgetter


@dataclass(frozen=True)
class Delivery:
    sensor: str
    metric: str
    observation: str
    revision: int
    taken: int
    arrived: int
    reading: int
    verified: bool = True


def state_at(log, sensor, metric, cutoff, ttl, lower, upper):
    """One time domain, integer ticks and fixed-point readings.

    For this demonstration there is one event per device/metric/timestamp.
    A higher authenticated revision may replace a value, never the event time.
    """
    if any(type(v) is not int for v in (cutoff, ttl, lower, upper)) or ttl < 0 or lower > upper:
        raise ValueError("bad query")
    seen = []
    for e in log:
        if e.sensor != sensor or e.metric != metric or e.verified is not True:
            continue
        if type(e.arrived) is not int:
            raise ValueError("bad delivery timestamp")
        if e.arrived > cutoff:
            continue
        if any(type(v) is not int for v in (e.taken, e.reading, e.revision)) or e.revision < 0:
            raise ValueError("bad authenticated payload")
        if not e.observation or e.taken > e.arrived:
            raise ValueError("bad observation ID or inconsistent clock")
        seen.append(e)
    if not seen:
        return ("no evidence", None)

    latest = max(r.taken for r in seen)
    current = [r for r in seen if r.taken == latest]
    if len({r.observation for r in current}) != 1:
        return ("ambiguous event", None)
    event = current[0].observation
    if any(r.taken != latest and r.observation == event for r in seen):
        return ("time conflict", None)
    rev = max(r.revision for r in current)
    readings = {r.reading for r in current if r.revision == rev}
    if len(readings) != 1:
        return ("value conflict", None)
    value = readings.pop()
    if cutoff - latest > ttl:
        return ("stale", value)
    if not lower <= value <= upper:
        return ("out of band", value)
    return ("usable", value)


def audit(log):
    for tick, _ in groupby(sorted(log, key=attrgetter("arrived")), key=attrgetter("arrived")):
        yield tick, state_at(log, "fixture", "position", tick, 4, -8, 8)


if __name__ == "__main__":
    example = [
        Delivery("fixture", "position", "s", 0, 11, 14, 2),
        Delivery("fixture", "position", "t", 0, 13, 13, 9),
        Delivery("fixture", "position", "t", 0, 13, 15, 9),
        Delivery("fixture", "position", "t", 1, 13, 16, 7),
        Delivery("fixture", "position", "t", 1, 13, 18, 7),
    ]
    for tick, (reason, value) in audit(example):
        print(f"t={tick}, position={value}, decision={reason}")
