from __future__ import annotations

from datetime import datetime

from astrosoft import Horoscope, BirthData, Place, Ayanamsa
from astrosoft.consts import Planet, Rasi
from astrosoft.varga import navamsa_occupants_by_sign_via_pada
from astrosoft_aspects.engine import (
    compute_planetary_aspects,
    compute_house_aspects,
    MAJOR_ASPECTS,
)
from ui.aspects import render_aspects_section
from ui.aspects import render_aspects_section


def render_full_result_html(dob: str, tob: str, place_name: str, lat: float, lon: float, tz: float) -> str:
    d = datetime.strptime(dob, "%Y-%m-%d")
    t = datetime.strptime(tob, "%H:%M")

    try:
        lat_f = float(lat)
    except Exception:
        lat_f = 0.0
    try:
        lon_f = float(lon)
    except Exception:
        lon_f = 0.0
    try:
        tz_f = float(tz)
    except Exception:
        tz_f = 0.0

    place = Place(place_name, lat_f, lon_f, tz_f)
    bd = BirthData("User", d.day, d.month, d.year, t.hour, t.minute, 0, place)
    h = Horoscope(bd)
    h.set_ayanamsa(Ayanamsa.LAHARI)

    # Build Rasi occupants with degrees
    pi = h.get_planetary_info()
    # Track occupants with highlight flag for aspects
    occ_rasi: dict[int, list[tuple[str, bool]]] = {i: [] for i in range(1, 13)}
    order = [
        Planet.SUN, Planet.MOON, Planet.MARS, Planet.MERCURY,
        Planet.JUPITER, Planet.VENUS, Planet.SATURN, Planet.RAHU, Planet.KETU,
    ]
    # Determine which planets participate in major aspects
    aspect_hits = compute_planetary_aspects(horoscope=h, aspects=MAJOR_ASPECTS)
    planets_in_aspect = {hit.body_a for hit in aspect_hits} | {hit.body_b for hit in aspect_hits}

    for p in order:
        r = pi.get_planet_rasi(p)
        pos = pi.get_planet_position(p)
        within = pos % 30.0
        total_arcmin = int(round(within * 60.0))
        ddeg = (total_arcmin // 60) % 30
        dmin = total_arcmin % 60
        label = f"{getattr(p, 'symbol', p.name[:2])} {ddeg:02d}:{dmin:02d}"
        highlight = p in planets_in_aspect
        occ_rasi[r.idx + 1].append((label, highlight))
    asc = h.get_ascendant()
    asc_pos = pi.house_position.ascendant_position
    asc_within = asc_pos % 30.0
    asc_total_arcmin = int(round(asc_within * 60.0))
    ad = (asc_total_arcmin // 60) % 30
    am = asc_total_arcmin % 60
    # Insert Asc label without highlight
    occ_rasi[asc.idx + 1].insert(0, (f"Asc {ad:02d}:{am:02d}", False))

    # Navamsa occupants (via pada)
    occ_nav_raw = navamsa_occupants_by_sign_via_pada(h)
    # Normalize to the same shape as occ_rasi: list of (text, flag=False)
    occ_nav: dict[int, list[tuple[str, bool]]] = {
        k: [(s, False) for s in v] for k, v in occ_nav_raw.items()
    }

    # Dasha
    from astrosoft_dasha import Vimshottari
    v = Vimshottari.from_horoscope(h)

    def fmt(dt):
        return dt.strftime('%d-%b-%Y')

    def chart_grid(occ: dict[int, list[tuple[str, bool]]], title: str, *, large: bool = False) -> str:
        grid = [
            [12, 1, 2, 3],
            [11, 0, 0, 4],
            [10, 0, 0, 5],
            [9, 8, 7, 6],
        ]

        def cell(sign_num: int) -> str:
            if sign_num == 0:
                return "<div class='cell cell--empty'></div>"
            labels = occ.get(sign_num, [])
            sign_sym = Rasi.of_index(sign_num - 1).symbol
            any_aspect = any((isinstance(x, tuple) and len(x) == 2 and bool(x[1])) for x in labels)
            pill_html = []
            for el in labels:
                if isinstance(el, tuple) and len(el) == 2:
                    text, flag = el
                else:
                    text, flag = str(el), False
                pill_html.append(
                    f"<span class='pill{' pill--aspect' if flag else ''}'>{text}</span>"
                )
            pills = ''.join(pill_html)
            cell_cls = "cell cell--hl" if any_aspect else "cell"
            return f"<div class='{cell_cls}'><div class='cell__sign'>{sign_sym}</div><div class='cell__pills'>{pills}</div></div>"

        rows = ''.join("<div class='row'>" + ''.join(cell(n) for n in row) + "</div>" for row in grid)
        cls = "chart chart--large" if large else "chart"
        return f"<div class='{cls}'><div class='chart__title'>{title}</div><div class='chart__grid'>{rows}</div></div>"

    def dasha_table() -> str:
        rows = []
        rows.append("<div class='dasha__head'><div>Level</div><div>Lord(s)</div><div>Years</div><div>Start</div><div>End</div></div>")

        birth_dt = datetime(d.year, d.month, d.day)
        first_added = False
        groups_shown = 0

        for maha in v.dasas():
            m_start = maha.start_date()
            m_end = maha.end_date()
            if m_end <= birth_dt:
                continue
            disp_start = max(m_start, birth_dt)
            years = f"{maha.period_years():.3f}"
            row_cls = "dasha__row dasha__row--start"
            if not first_added:
                rows.append("<div class='dasha__sep'>Birth</div>")
                first_added = True
            elif groups_shown >= 1:
                rows.append("<div class='dasha__gap'></div>")
                row_cls += " dasha__row--groupstart"
            rows.append(
                f"<div class='{row_cls}'><div>Maha</div><div>{maha.lord.symbol}</div><div>{years}</div><div>{fmt(disp_start)}</div><div>{fmt(m_end)}</div></div>"
            )
            groups_shown += 1

            for antara in maha.iter_sub_dasas():
                a_start = antara.start_date()
                a_end = antara.end_date()
                if a_end <= birth_dt:
                    continue
                a_disp_start = max(a_start, birth_dt)
                a_years = f"{antara.period_years():.3f}"
                rows.append(
                    f"<div class='dasha__row dasha__row--sub'><div>Antara</div><div>{maha.lord.symbol}/{antara.lord.symbol}</div><div>{a_years}</div><div>{fmt(a_disp_start)}</div><div>{fmt(a_end)}</div></div>"
                )

        head = "<div class='section__title'>Vimshottari Dasha</div>"
        body = "<div class='dasha__grid'>" + ''.join(rows) + "</div>"
        return f"<div class='dasha'>{head}{body}</div>"

    header = (
        "<div class='summary'>"
        f"<div><strong>DOB:</strong> {dob}</div>"
        f"<div><strong>TOB:</strong> {tob}</div>"
        f"<div><strong>Place:</strong> {place_name}</div>"
        f"<div><strong>Lat/Lon:</strong> {lat_f}, {lon_f} (UTC{tz_f:.2f})</div>"
        f"<div><strong>Asc:</strong> {asc.symbol}</div>"
        "</div>"
    )

    # Build aspects map chart: for each planet, mark theoretical target signs
    # at aspect angles (+/-) regardless of whether another planet is present there.
    occ_aspect: dict[int, list[tuple[str, bool]]] = {i: [] for i in range(1, 13)}
    # planetary longitudes 0..360
    longitudes = {p: (pi.get_planet_position(p) % 360.0) for p in order}
    for p, lp in longitudes.items():
        sym = getattr(p, 'symbol', p.name[:2])
        for asp in MAJOR_ASPECTS:
            ang = asp.angle
            if ang == 0.0:
                # skip conjunction marker in the map
                continue
            targets = []
            if ang == 180.0:
                targets = [lp + 180.0]
            else:
                targets = [lp + ang, lp - ang]
            for tgt in targets:
                t = tgt % 360.0
                sign_idx = int(t // 30)  # 0..11
                sign_num = sign_idx + 1
                label = f"{sym} {int(round(ang))}°"
                occ_aspect[sign_num].append((label, True))

    charts = (
        "<div class='charts'>"
        + chart_grid(occ_rasi, "Rasi (South Indian)", large=False)
        + chart_grid(occ_nav, "Navamsa (D9)", large=False)
        + chart_grid(occ_aspect, "Aspects Map", large=True)
        + "</div>"
    )
    dasha_html = dasha_table()
    aspects_html = render_aspects_section(h, include_houses=True)

    return f"<div class='astro-result'>{header}{charts}{dasha_html}{aspects_html}</div>"
