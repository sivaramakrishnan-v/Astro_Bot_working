import argparse
from datetime import datetime

from . import Horoscope, BirthData, Place, Ayanamsa


def parse_args(argv=None):
    p = argparse.ArgumentParser(
        prog="astrosoft",
        description="Compute basic Vedic horoscope info using Astrosoft core",
    )
    p.add_argument("--name", required=True, help="Person's name")
    p.add_argument("--date", required=True, help="Date YYYY-MM-DD")
    p.add_argument("--time", required=True, help="Time HH:MM (24h)")
    p.add_argument("--lat", type=float, required=True, help="Latitude degrees")
    p.add_argument("--lon", type=float, required=True, help="Longitude degrees")
    p.add_argument("--tz", type=float, required=True, help="Timezone offset hours (e.g., 5.5)")
    p.add_argument("--place", default="", help="Place name (optional)")
    p.add_argument(
        "--ayanamsa",
        choices=["LAHARI", "RAMAN", "KRISHNAMOORTHY"],
        default="LAHARI",
        help="Ayanamsa to use",
    )
    p.add_argument("--planets", action="store_true", help="Print planetary positions")
    p.add_argument("--chart", action="store_true", help="Print South Indian chart")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    # Parse date/time
    try:
        dt = datetime.strptime(args.date + " " + args.time, "%Y-%m-%d %H:%M")
    except ValueError as e:
        raise SystemExit(f"Invalid date/time: {e}")

    place = Place(args.place or "", latitude=args.lat, longitude=args.lon, timezone=args.tz)
    bd = BirthData(args.name, dt.day, dt.month, dt.year, dt.hour, dt.minute, 0, place)

    h = Horoscope(bd)
    h.set_ayanamsa(Ayanamsa[args.ayanamsa])

    print(f"Name:       {bd.name}")
    print(f"DOB:        {bd.birth_day_string()} {bd.birth_time():.2f}h (TZ {bd.time_zone()})")
    print(f"Place:      {bd.place}")
    print(f"Ascendant:  {h.get_ascendant()}")
    print(f"Moon Rasi:  {h.get_rasi()}")
    print(f"Thithi:     {h.get_thithi()}")
    print(f"Paksha:     {h.get_paksha()}")
    print(f"Yoga:       {h.get_yoga()}")
    print(f"Ayanamsa:   {h.get_ayanamsa():.6f}")

    if args.planets:
        from .consts import Planet
        from .utils import format_dms_colon, format_dms_colon_within, within_sign_decimal

        print("\nPlanetary Positions:")
        print("- Name      Abs (DDD : MM : SS)   Within (DD:MM:SS)   Within (deg)")
        for planet in Planet.all_planets():
            pos = h.get_planetary_position(planet)
            print(f"- {planet.name:8s} {format_dms_colon(pos):>18s}   {format_dms_colon_within(pos):>15s}   {within_sign_decimal(pos)}")

    if args.chart:
        from .chart import render_horoscope_south_indian
        print("\nSouth Indian Chart:")
        print(render_horoscope_south_indian(h))


if __name__ == "__main__":
    main()
