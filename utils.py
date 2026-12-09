"""Small helper functions."""
from datetime import timedelta


def overlap_area(a, b):
    """Overlapping area of two boxes [x1, y1, x2, y2]."""
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    return max(0, x2 - x1) * max(0, y2 - y1)


def stamp(base, t):
    """Video seconds -> real clock time (if start given) or HH:MM:SS."""
    if base:
        return (base + timedelta(seconds=t)).strftime("%Y-%m-%d %H:%M:%S")
    return str(timedelta(seconds=int(t)))
