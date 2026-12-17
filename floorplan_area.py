"""Floor-plan arithmetic that takes wall thickness into account.

Plans are often sketched as single lines down the middle of each wall.
Two numbers people then get wrong:

* a room's usable size, which runs between the finished wall faces, and
* the conditioned floor area, which runs to the outside face of the
  exterior walls.

All lengths are in inches; areas are returned in square feet.
Standard library only.
"""
from __future__ import annotations

import re

DEFAULT_WALL_IN = 6.0  # the wall thickness used when none is given


def parse_length(text: str) -> float:
    """Read 12'-6", 12' 6 1/2", 150", 12.5' or a bare number of inches."""
    s = text.strip().replace("\u2032", "'").replace("\u2033", '"')
    match = re.fullmatch(
        r"""(?:(?P<ft>\d+(?:\.\d+)?)\s*')?\s*-?\s*
            (?:(?P<inch>\d+(?:\.\d+)?)?\s*(?:(?P<num>\d+)\s*/\s*(?P<den>\d+))?\s*"?)?""",
        s,
        re.VERBOSE,
    )
    if not s or not match or not any(match.group(g) for g in ("ft", "inch", "num")):
        raise ValueError(f"not a length: {text!r}")
    inches = float(match.group("ft") or 0) * 12 + float(match.group("inch") or 0)
    if match.group("num"):
        inches += int(match.group("num")) / int(match.group("den"))
    return inches


def format_length(inches: float) -> str:
    """Inches as feet-inches to the nearest 1/16 inch."""
    sixteenths = round(inches * 16)
    feet, rest = divmod(sixteenths, 12 * 16)
    whole, frac = divmod(rest, 16)
    text = f"{feet}'-{whole}"
    if frac:
        from math import gcd

        g = gcd(frac, 16)
        text += f" {frac // g}/{16 // g}"
    return text + '"'


def finished_span(centerline: float, wall_a: float = DEFAULT_WALL_IN, wall_b: float = DEFAULT_WALL_IN) -> float:
    """Clear distance between two finished wall faces.

    centerline is measured wall-middle to wall-middle; half of each wall
    comes off.
    """
    span = centerline - wall_a / 2 - wall_b / 2
    if span <= 0:
        raise ValueError("walls are thicker than the span between them")
    return span


def polygon_area_sqft(points: list[tuple[float, float]]) -> float:
    """Area of a simple polygon given in inches (shoelace formula)."""
    twice = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]))
    return abs(twice) / 2 / 144


def offset_polygon(points: list[tuple[float, float]], distance: float) -> list[tuple[float, float]]:
    """Move every edge of a simple polygon outward by distance (inward if negative).

    Corners stay sharp (mitred), which is what wall faces do.
    """
    n = len(points)
    if n < 3:
        raise ValueError("a polygon needs at least 3 points")
    signed = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]))
    if signed == 0:
        raise ValueError("polygon has no area")
    side = 1.0 if signed > 0 else -1.0  # outward normal direction depends on winding

    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = points[i], points[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        length = (dx * dx + dy * dy) ** 0.5
        if length == 0:
            raise ValueError("two consecutive points are the same")
        nx, ny = side * dy / length, -side * dx / length
        lines.append((x1 + nx * distance, y1 + ny * distance, dx, dy))

    result = []
    for i in range(n):
        px, py, pdx, pdy = lines[i - 1]
        qx, qy, qdx, qdy = lines[i]
        cross = pdx * qdy - pdy * qdx
        if abs(cross) < 1e-12:  # straight run: no corner to move
            result.append((qx, qy))
            continue
        t = ((qx - px) * qdy - (qy - py) * qdx) / cross
        result.append((px + t * pdx, py + t * pdy))
    return result


def conditioned_area_sqft(centerline_outline: list[tuple[float, float]], exterior_wall: float = DEFAULT_WALL_IN) -> float:
    """Floor area to the outside face of the exterior walls.

    centerline_outline is the building outline drawn down the middle of
    the exterior walls.
    """
    return polygon_area_sqft(offset_polygon(centerline_outline, exterior_wall / 2))


def room_report(name: str, width_cl: float, depth_cl: float, wall: float = DEFAULT_WALL_IN) -> dict:
    width, depth = finished_span(width_cl, wall, wall), finished_span(depth_cl, wall, wall)
    return {
        "room": name,
        "finished_width": format_length(width),
        "finished_depth": format_length(depth),
        "finished_area_sqft": round(width * depth / 144, 2),
        "centerline_area_sqft": round(width_cl * depth_cl / 144, 2),
    }


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Room size between finished wall faces.")
    parser.add_argument("name")
    parser.add_argument("width", help="centerline width, e.g. 14'-0\"")
    parser.add_argument("depth", help="centerline depth, e.g. 12'-6\"")
    parser.add_argument("--wall", default='6"', help='wall thickness (default 6")')
    args = parser.parse_args()
    print(json.dumps(room_report(args.name, parse_length(args.width), parse_length(args.depth), parse_length(args.wall)), indent=2))
