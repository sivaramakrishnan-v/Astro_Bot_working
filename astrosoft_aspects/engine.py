from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from astrosoft.consts import Planet


@dataclass(frozen=True)
class Aspect:
    name: str
    angle: float  # degrees (e.g., 0, 60, 90, 120, 180)
    orb: float    # default orb in degrees


MAJOR_ASPECTS: Tuple[Aspect, ...] = (
    Aspect("Conjunction", 0.0, 8.0),
    Aspect("Sextile", 60.0, 4.0),
    Aspect("Square", 90.0, 6.0),
    Aspect("Trine", 120.0, 6.0),
    Aspect("Opposition", 180.0, 8.0),
)


@dataclass
class AspectHit:
    body_a: Planet | str  # Planet or "House n"
    body_b: Planet | str
    aspect: Aspect
    exact_angle: float  # normalized separation 0..180
    delta: float        # absolute deviation from aspect angle (<= orb)


def _norm360(x: float) -> float:
    return x % 360.0


def _sep_deg(a: float, b: float) -> float:
    """Return absolute angular separation in [0, 180]."""
    d = abs((_norm360(a) - _norm360(b)) % 360.0)
    return 360.0 - d if d > 180.0 else d


def _closest_hit(sep: float, aspects: Sequence[Aspect]) -> Optional[Tuple[Aspect, float]]:
    best: Optional[Tuple[Aspect, float]] = None
    for asp in aspects:
        delta = abs(sep - asp.angle)
        # handle 0/180 wrap symmetry
        if asp.angle in (0.0, 180.0):
            delta = min(delta, abs(180.0 - sep) if asp.angle == 0.0 else abs(180.0 - abs(180.0 - sep)))
        if delta <= asp.orb:
            if best is None or delta < best[1]:
                best = (asp, delta)
    return best


def compute_planetary_aspects(
    longitudes: Dict[Planet, float] | None = None,
    *,
    horoscope=None,
    aspects: Sequence[Aspect] = MAJOR_ASPECTS,
    exclude: Iterable[Planet] = (),
) -> List[AspectHit]:
    """Compute aspects between planets.

    Provide either `longitudes` mapping or a `horoscope` (from which we read
    sidereal longitudes).
    """
    if longitudes is None:
        if horoscope is None:
            raise ValueError("Provide longitudes or horoscope")
        pi = horoscope.get_planetary_info()
        longitudes = {p: pi.get_planet_position(p) for p in Planet.all_planets()}

    excluded = set(exclude)
    hits: List[AspectHit] = []
    planets = [p for p in Planet.all_planets() if p not in excluded]

    for i, a in enumerate(planets):
        for b in planets[i + 1 :]:
            sa = _norm360(longitudes[a])
            sb = _norm360(longitudes[b])
            sep = _sep_deg(sa, sb)
            matched = _closest_hit(sep, aspects)
            if matched:
                asp, delta = matched
                hits.append(AspectHit(a, b, asp, sep, delta))
    return hits


def compute_house_aspects(
    *,
    horoscope,
    aspects: Sequence[Aspect] = MAJOR_ASPECTS,
    houses: Optional[Sequence[int]] = None,
    exclude: Iterable[Planet] = (),
) -> List[AspectHit]:
    """Compute aspects between planets and house cusps.

    Uses the house cusps from Horoscope.house_position (sidereal Asc already set
    in our SwissHelper). Each cusp is treated as a point-like body with the
    label "House n".
    """
    pi = horoscope.get_planetary_info()
    longitudes = {p: pi.get_planet_position(p) for p in Planet.all_planets()}
    hp = horoscope.get_house_position()
    cusps = list(hp.cusps) if hasattr(hp, "cusps") else []
    # cusps may be 1..12; ensure length 12
    if len(cusps) >= 12:
        cusp_lons = [float(cusps[i]) % 360.0 for i in range(12)]
    else:
        cusp_lons = []

    if not cusp_lons:
        return []
    hset = list(range(1, 13)) if houses is None else [h for h in houses if 1 <= h <= 12]

    excluded = set(exclude)
    planets = [p for p in Planet.all_planets() if p not in excluded]
    hits: List[AspectHit] = []

    for p in planets:
        lp = _norm360(longitudes[p])
        for h in hset:
            lh = _norm360(cusp_lons[h - 1])
            sep = _sep_deg(lp, lh)
            matched = _closest_hit(sep, aspects)
            if matched:
                asp, delta = matched
                hits.append(AspectHit(p, f"House {h}", asp, sep, delta))
    return hits

