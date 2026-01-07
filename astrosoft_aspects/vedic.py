"""Vedic drishti helpers (scaffold).

Classical graha drishti rules (simplified):
- All planets aspect the 7th (180°) from their position.
- Mars: full aspects on 4th and 8th from itself.
- Jupiter: full aspects on 5th and 9th from itself.
- Saturn: full aspects on 3rd and 10th from itself.

This module provides minimal scaffolding to compute these sign/house-based
drishtis using horoscope sidereal longitudes. Exactness/orb is typically not
used for graha drishti (it is sign/house based), but we expose hooks for
degree-based evaluation if needed later.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from astrosoft.consts import Planet


_EXTRA_DRISHTI = {
    Planet.MARS: (4, 8),
    Planet.JUPITER: (5, 9),
    Planet.SATURN: (3, 10),
}


@dataclass
class Drishti:
    planet: Planet
    onto_house_from_self: int  # e.g., 7 means aspect on the 7th from itself


def compute_graha_drishti(horoscope) -> List[Drishti]:
    """Return graha drishti targets per planet as per classical rules.

    This is house/count based (relative to each planet's house), not degree
    exact. The calling code can map these to absolute house numbers by using
    the lagna as house 1.
    """
    drishti: List[Drishti] = []
    planets = Planet.all_planets()
    for p in planets:
        drishti.append(Drishti(p, 7))  # all planets aspect the 7th
        extra = _EXTRA_DRISHTI.get(p, ())
        for h in extra:
            drishti.append(Drishti(p, h))
    return drishti

