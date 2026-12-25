"""Offline example: decide which instruments can corroborate a reading.

All timestamps are integer milliseconds on one clock. A verified packet binds
the instrument, acquisition time and value. Use the newest verified event per
instrument. Equal-time conflicts invalidate that instrument for this check.
"""
from dataclasses import dataclass
from decimal import Decimal
from walkthrough import inspect


@dataclass(frozen=True)
class Event:
    device: str
    taken: int
    value: str
    verified: bool | None


def corroborate(events, *, now, limit, low, high, needed):
    """Return all qualifying device IDs and whether there are enough."""
    if any(type(k) is not int for k in (now, limit, needed)) or limit < 0 or needed < 1:
        raise ValueError("invalid time window or device count")
    lo, hi = Decimal(str(low)), Decimal(str(high))
    if not lo.is_finite() or not hi.is_finite() or lo > hi:
        raise ValueError("invalid calibration bounds")
    latest = {}
    for e in events:
        if e.verified is not True:
            continue
        if not isinstance(e.device, str) or not e.device.strip() or type(e.taken) is not int:
            raise ValueError("invalid device or time")
        reading = Decimal(e.value)
        if not reading.is_finite():
            raise ValueError("non-finite sample")
        previous = latest.get(e.device)
        if previous is None or e.taken > previous[0]:
            latest[e.device] = (e.taken, {reading})
        elif e.taken == previous[0]:
            previous[1].add(reading)

    votes = []
    for device, (time, values) in latest.items():
        if len(values) != 1:
            continue
        verdict = inspect(age_ms=now-time, max_age_ms=limit,
                          value=next(iter(values)), uncertainty=0,
                          low=lo, high=hi, verified=True)
        if verdict["use"]:
            votes.append(device)
    return sorted(votes), len(votes) >= needed


if __name__ == "__main__":
    policy = dict(now=8000, limit=250, low=-4, high=4, needed=2)
    a = Event("left", 7810, "-2", True)
    b = Event("right", 7750, "1", True)
    for label, events in [
        ("repeat", [a, a]),
        ("independent", [a, a, b]),
        ("conflict", [a, b, Event("right", 7750, "2", True)]),
    ]:
        print(label, corroborate(events, **policy))
