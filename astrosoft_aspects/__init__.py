"""Aspect management scaffolding for astrosoft.

This package provides utilities to compute aspects between planets and to house
cusps using precise positions from Swiss Ephemeris via astrosoft.Horoscope.

Notes from research:
- The Python swisseph module (Swiss Ephemeris bindings) exposes precise
  planetary positions (swe.calc_ut) and houses/cusps (swe.houses), but it does
  not provide an "Aspect" class or a high-level aspect API. Aspect evaluation
  is typically implemented in userland by comparing angular separations and
  applying aspect angles and orbs.
- For Vedic usage, special drishti (aspect) rules for Mars/Jupiter/Saturn are
  separate from Western aspect angles. We expose a dedicated module for Vedic
  drishti that can be expanded as needed.

Modules:
- engine: generic Western-style aspects (0/60/90/120/180 by default) between
  planets and to house cusps, with configurable orbs.
- vedic: stubs for classical graha and rasi drishti, to be detailed per spec.
"""

from .engine import (
    Aspect,
    AspectHit,
    compute_planetary_aspects,
    compute_house_aspects,
)

__all__ = [
    "Aspect",
    "AspectHit",
    "compute_planetary_aspects",
    "compute_house_aspects",
]

