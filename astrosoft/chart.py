from typing import Dict, List

from .consts import Planet, Rasi
from .varga import (
    navamsa_occupants_by_sign,
    navamsa_occupants_by_sign_via_pada,
)


def _south_indian_grid_sign_numbers(layout: str = "meena_top_left") -> List[List[int]]:
    """Return the fixed South Indian chart grid mapping of sign numbers.

    Layout options:
    - "mesha_top_left" (default): Aries starts at top-left.
      Row1: [ 1][ 2][ 3][ 4]
      Row2: [12][  ][  ][ 5]
      Row3: [11][  ][  ][ 6]
      Row4: [10][ 9][ 8][ 7]

    - "meena_top_left": Pisces at top-left (older variant)
      Row1: [12][ 1][ 2][ 3]
      Row2: [11][  ][  ][ 4]
      Row3: [10][  ][  ][ 5]
      Row4: [ 9][ 8][ 7][ 6]
    """
    if layout == "meena_top_left":
        return [
            [12, 1, 2, 3],
            [11, 0, 0, 4],
            [10, 0, 0, 5],
            [9, 8, 7, 6],
        ]
    # Default Aries top-left
    return [
        [1, 2, 3, 4],
        [12, 0, 0, 5],
        [11, 0, 0, 6],
        [10, 9, 8, 7],
    ]


def render_south_indian_chart(
    occupants_by_sign: Dict[int, List[str]],
    *,
    layout: str = "meena_top_left",
    anchor: str = "mesha",  # "mesha" keeps Aries fixed; "lagna" rotates so Asc is 1st
    show_sign_labels: bool = False,
) -> str:
    """Render a South Indian chart as ASCII using prepared occupant labels.

    - occupants_by_sign: mapping from sign number (1..12) to list of labels (strings)
    """
    # Optionally rotate so that Asc sign maps to Sign 1 (first house) cell
    ob = occupants_by_sign
    if anchor == "lagna":
        # Find the sign that contains Asc
        asc_sign = next((s for s, items in ob.items() if any(lbl.startswith("Asc") or lbl == "Asc" for lbl in items)), None)
        if asc_sign:
            rotated: Dict[int, List[str]] = {i: [] for i in range(1, 13)}
            for s in range(1, 13):
                rel = ((s - asc_sign) % 12) + 1
                rotated[rel] = list(ob.get(s, []))
            ob = rotated

    grid = _south_indian_grid_sign_numbers(layout)

    cell_w = 18

    def _cell(sign_num: int) -> str:
        if sign_num == 0:
            return " " * cell_w
        ppl = " ".join(ob.get(sign_num, []))
        line = ppl.strip()
        return (line[:cell_w]).ljust(cell_w)

    lines: List[str] = []
    hline = "+" + "+".join(["-" * cell_w] * 4) + "+"
    for row in grid:
        lines.append(hline)
        cols = [_cell(n) for n in row]
        lines.append("|" + "|".join(cols) + "|")
    lines.append(hline)

    if show_sign_labels:
        # Append a sign label grid for quick verification (does not alter main chart)
        def _label_cell(sign_num: int) -> str:
            if sign_num == 0:
                return " " * cell_w
            sym = Rasi.of_index(sign_num - 1).symbol
            return (sym[:cell_w]).ljust(cell_w)

        lines.append("")
        for row in grid:
            lines.append(hline)
            cols = [_label_cell(n) for n in row]
            lines.append("|" + "|".join(cols) + "|")
        lines.append(hline)

    return "\n".join(lines)


def render_horoscope_south_indian(
    horoscope,
    *,
    layout: str = "meena_top_left",
    anchor: str = "mesha",
    show_sign_labels: bool = False,
) -> str:
    """Render South Indian chart with planet labels as 'Sym DD:MM' (within sign)."""
    try:
        pi = horoscope.get_planetary_info()
        occupants: Dict[int, List[str]] = {i: [] for i in range(1, 13)}

        # Planet order for display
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
            r = pi.get_planet_rasi(p)
            pos = pi.get_planet_position(p)
            within = pos % 30.0
            total_arcmin = int(round(within * 60.0))
            d = (total_arcmin // 60) % 30
            m = total_arcmin % 60
            label = f"{getattr(p, 'symbol', p.name[:2])} {d:02d}:{m:02d}"
            occupants[r.idx + 1].append(label)

        # Add Lagna
        asc = horoscope.get_ascendant()
        # Compute ascendant within sign
        asc_pos = pi.house_position.ascendant_position
        asc_within = asc_pos % 30.0
        asc_total_arcmin = int(round(asc_within * 60.0))
        ad = (asc_total_arcmin // 60) % 30
        am = asc_total_arcmin % 60
        occupants[asc.idx + 1].insert(0, f"Asc {ad:02d}:{am:02d}")

        return render_south_indian_chart(
            occupants, layout=layout, anchor=anchor, show_sign_labels=show_sign_labels
        )
    except Exception as e:
        return f"[Chart render error: {e}]"


def render_navamsa_south_indian(
    horoscope,
    *,
    layout: str = "meena_top_left",
    method: str = "sign_type",  # or "pada"
    anchor: str = "mesha",
    show_sign_labels: bool = False,
) -> str:
    """Render South Indian Navamsa (D9) chart with occupant symbols only.

    method:
      - "sign_type": movable/fixed/dual start rule (default)
      - "pada": continuous pada-based mapping
    """
    try:
        if method == "pada":
            occ = navamsa_occupants_by_sign_via_pada(horoscope)
        else:
            occ = navamsa_occupants_by_sign(horoscope)
        return render_south_indian_chart(
            occ, layout=layout, anchor=anchor, show_sign_labels=show_sign_labels
        )
    except Exception as e:
        return f"[Navamsa render error: {e}]"
