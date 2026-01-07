from __future__ import annotations

from typing import Dict, List

from .consts import Planet, Rasi
import math


ARCSEC_PER_DEG = 3600
ARCSEC_PER_SIGN = int(30 * ARCSEC_PER_DEG)  # 108000
ARCSEC_PER_PADA = ARCSEC_PER_SIGN // 9      # 12000


def _arcsec(degrees: float) -> int:
    """Return normalized absolute longitude in integer arcseconds [0, 360*3600).

    Uses a tiny epsilon to avoid floating boundary drift (e.g., 6.4° -> 23040
    arcsec may show up as 23039.999999). We want deterministic floor.
    """
    x = (degrees % 360.0) * ARCSEC_PER_DEG
    return int(math.floor(x + 1e-6))


def navamsa_sign_index(degrees: float) -> int:
    """Return Navamsa sign index (1..12) for an absolute longitude.

    Explicit classical mapping by sign type (equivalent to Java case 9):
      - Movable signs (1,4,7,10): start from same sign
      - Fixed signs   (2,5,8,11): start from 9th (offset +8)
      - Dual signs    (3,6,9,12): start from 5th (offset +4)
      - Pada index = floor((deg%30)/(30/9)) in [0..8]
      - Navamsa sign = (start + pada_index) wrapped to 1..12
    """
    total = _arcsec(degrees)
    # Base sign (1..12)
    sign = (total // ARCSEC_PER_SIGN) + 1
    within = total % ARCSEC_PER_SIGN
    pada_index = within // ARCSEC_PER_PADA  # 0..8

    if sign in (1, 4, 7, 10):  # movable
        start = sign
    elif sign in (2, 5, 8, 11):  # fixed
        start = ((sign + 8 - 1) % 12) + 1
    else:  # dual (3,6,9,12)
        start = ((sign + 4 - 1) % 12) + 1

    nav = ((start - 1 + pada_index) % 12) + 1
    return nav


def navamsa_sign_index_via_pada(degrees: float) -> int:
    """Return Navamsa sign index (1..12) using continuous pada count.

    Method:
    - k = floor(degrees / (360/108)) gives the absolute pada index (0..107)
    - D9 sign = (k mod 12) + 1
    This is equivalent to the classical movable/fixed/dual rule but simpler
    and aligns with a nakshatra/pada-based derivation.
    """
    k = _arcsec(degrees) // ARCSEC_PER_PADA
    return (k % 12) + 1


def navamsa_occupants_by_sign(horoscope) -> Dict[int, List[str]]:
    """Compute occupants (planet symbols) per sign for Navamsa (D9).

    Returns mapping sign_number(1..12) -> list of labels (e.g., 'Su','Mo',... and 'Asc').
    """
    pi = horoscope.get_planetary_info()
    occ: Dict[int, List[str]] = {i: [] for i in range(1, 13)}

    # Planets
    order = [
        Planet.SUN,
        Planet.MOON,
        Planet.MARS,
        Planet.MERCURY,
        Planet.JUPITER,
        Planet.VENUS,
        Planet.SATURN,
        Planet.RAHU,
        Planet.KETU,
    ]
    for p in order:
        lon = pi.get_planet_position(p)
        # All planets including Rahu/Ketu follow Navamsa mapping
        s = navamsa_sign_index(lon)
        occ[s].append(getattr(p, 'symbol', p.name[:2]))

    # Ascendant
    asc_lon = pi.house_position.ascendant_position
    s_asc = navamsa_sign_index(asc_lon)
    occ[s_asc].insert(0, 'Asc')

    return occ


def navamsa_occupants_by_sign_via_pada(horoscope) -> Dict[int, List[str]]:
    """Compute occupants per sign for Navamsa (D9) using continuous pada count."""
    pi = horoscope.get_planetary_info()
    occ: Dict[int, List[str]] = {i: [] for i in range(1, 13)}

    order = [
        Planet.SUN,
        Planet.MOON,
        Planet.MARS,
        Planet.MERCURY,
        Planet.JUPITER,
        Planet.VENUS,
        Planet.SATURN,
        Planet.RAHU,
        Planet.KETU,
    ]
    for p in order:
        lon = pi.get_planet_position(p)
        # All planets including Rahu/Ketu follow continuous pada-based Navamsa mapping
        s = navamsa_sign_index_via_pada(lon)
        occ[s].append(getattr(p, 'symbol', p.name[:2]))

    asc_lon = pi.house_position.ascendant_position
    s_asc = navamsa_sign_index_via_pada(asc_lon)
    occ[s_asc].insert(0, 'Asc')

    return occ
