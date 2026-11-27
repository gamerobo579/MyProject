"""Plain geographic maths — every distance shown in the UI comes from here."""
from __future__ import annotations

import math

R = 6371008.8  # mean Earth radius, m


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def _xy(lat0: float, lat: float, lon: float, lon0: float) -> tuple[float, float]:
    k = math.cos(math.radians(lat0))
    return math.radians(lon - lon0) * R * k, math.radians(lat - lat0) * R


def dist_to_polyline(lat: float, lon: float, pts: list[list[float]]) -> float:
    """Metres from a point to the nearest segment of a polyline [[lat, lon], ...] (local planar projection)."""
    if not pts:
        return math.inf
    if len(pts) == 1:
        return haversine(lat, lon, pts[0][0], pts[0][1])
    best = math.inf
    ax, ay = _xy(lat, pts[0][0], pts[0][1], lon)
    for p in pts[1:]:
        bx, by = _xy(lat, p[0], p[1], lon)
        dx, dy = bx - ax, by - ay
        t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, -(ax * dx + ay * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(ax + t * dx, ay + t * dy))
        ax, ay = bx, by
    return best


def inside(lat: float, lon: float, ring: list[list[float]]) -> bool:
    """Ray casting; ring is a closed polygon [[lat, lon], ...]."""
    if len(ring) < 4 or ring[0] != ring[-1]:
        return False
    hit = False
    for (y1, x1), (y2, x2) in zip(ring, ring[1:]):
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def dist_to_area(lat: float, lon: float, ring: list[list[float]]) -> float:
    return 0.0 if inside(lat, lon, ring) else dist_to_polyline(lat, lon, ring)


def decimate(pts: list[list[float]], limit: int = 60) -> list[list[float]]:
    if len(pts) <= limit:
        return pts
    step = len(pts) / limit
    out = [pts[int(i * step)] for i in range(limit)]
    return out if out[-1] == pts[-1] else out + [pts[-1]]


def cell(lat: float, lon: float, size: float) -> tuple[int, int]:
    return math.floor(lat / size), math.floor(lon / size)


def cell_center(ix: int, iy: int, size: float) -> tuple[float, float]:
    return (ix + 0.5) * size, (iy + 0.5) * size
