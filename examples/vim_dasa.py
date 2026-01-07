#!/usr/bin/env python3
"""Example: Vimshottari Dasha from astrosoft + astrosoft_dasha.

Run from repo root after installing deps:
    pip install -r python/requirements.txt

Then:
    python python/examples/vim_dasa.py
"""
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from astrosoft import Horoscope, BirthData, Place, Ayanamsa
from astrosoft.consts import Planet
from astrosoft_dasha import Vimshottari


def main():
    place = Place("Aruppukottai", 9.510524, 78.095795, 5.5)
    bd = BirthData("Test Person", 23, 9, 1988, 20, 25, 0, place)

    h = Horoscope(bd)
    h.set_ayanamsa(Ayanamsa.LAHARI)

    v = Vimshottari.from_horoscope(h)
    print(f"Start Lord: {v.start_lord.name}")
    print("Balance:", v.balance_years, "years")
    cur = v.current()
    if cur:
        print("Current Period:", cur.label())
    print("\nMahadashas (with Antardashas):")
    for maha in v.dasas():
        print(f"- {maha.lord.symbol}: {maha.start_date():%d-%b-%Y} to {maha.end_date():%d-%b-%Y}")
        for antara in maha.iter_sub_dasas():
            print(f"    - {maha.lord.symbol}/{antara.lord.symbol}: {antara.start_date():%d-%b-%Y} to {antara.end_date():%d-%b-%Y}")


if __name__ == "__main__":
    main()
