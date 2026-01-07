#!/usr/bin/env python3
"""Quick-start example using the astrosoft package from this repo.

Run from repo root after installing deps:
    pip install -r python/requirements.txt

Then:
    python python/examples/quick_start.py
"""
import os
import sys

# Ensure we import the local package when running from repo root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from astrosoft import Horoscope, BirthData, Place, Ayanamsa
from astrosoft.consts import Planet, Rasi
from astrosoft.utils import format_dms_colon, format_dms_colon_within, within_sign_decimal
from astrosoft.chart import render_horoscope_south_indian, render_navamsa_south_indian
from astrosoft_dasha import Vimshottari


def main():
    place = Place("Aruppukottai", 9.510524, 78.095795, 5.5)
    bd = BirthData("Test Person", 25, 3, 2019, 21, 14, 0, place)

    h = Horoscope(bd)
    h.set_ayanamsa(Ayanamsa.LAHARI)

    print("=== Astrosoft Quick Start ===")
    print(f"Ascendant: {h.get_ascendant()}")
    print(f"Moon Rasi: {h.get_rasi()}")
    print(f"Thithi:    {h.get_thithi()}")
    print(f"Paksha:    {h.get_paksha()}")
    print(f"Yoga:      {h.get_yoga()}")

    print("\nPlanets (sidereal longitudes)")
    print("Name\t\tAbs (DDD : MM : SS)\tWithin (DD:MM:SS)\tWithin (deg)")
    ordered = [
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
    for p in ordered:
        pos = h.get_planetary_position(p)
        print(f"{p.name:7s}\t{format_dms_colon(pos)}\t{format_dms_colon_within(pos)}\t{within_sign_decimal(pos)}")

    print("\nSouth Indian Chart (Pisces anchored):")
    # Defaults now Pisces-anchored; print chart only
    print(render_horoscope_south_indian(h))

    print("\nNavamsa (D9) South Indian Chart [pada, Pisces anchored]:")
    # Use pada-based mapping explicitly; print chart only
    print(render_navamsa_south_indian(h, method="pada"))

    # Dasha details
    '''print("\nDasha Details:")
    v = Vimshottari.from_horoscope(h)
    print(f"Start Lord: {v.start_lord.name}")
    print(f"Balance:    {v.balance_years:.6f} years")
    cur = v.current()
    if cur:
        print(f"Current:    {cur.label()} ({cur.start_date():%d-%b-%Y} to {cur.end_date():%d-%b-%Y})")

    print("\nMahadashas (with Antardashas):")
    for maha in v.dasas():
        print(f"- {maha.lord.symbol}: {maha.start_date():%d-%b-%Y} to {maha.end_date():%d-%b-%Y}")
        for antara in maha.iter_sub_dasas():
            print(f"    - {maha.lord.symbol}/{antara.lord.symbol}: {antara.start_date():%d-%b-%Y} to {antara.end_date():%d-%b-%Y}")'''


if __name__ == "__main__":
    main()
