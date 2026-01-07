from __future__ import annotations

from typing import Iterable, Optional, Sequence

from astrosoft.consts import Planet
from astrosoft_aspects.engine import (
    Aspect,
    AspectHit,
    MAJOR_ASPECTS,
    compute_planetary_aspects,
    compute_house_aspects,
)


def _fmt_deg(x: float) -> str:
    return f"{x:.1f}°"


def _row(a: str, asp: Aspect, b: str, exact: float, delta: float) -> str:
    return (
        "<div class='aspects__row'>"
        f"<div class='aspects__cell aspects__cell--a'>{a}</div>"
        f"<div class='aspects__cell aspects__cell--asp'>{asp.name}</div>"
        f"<div class='aspects__cell aspects__cell--b'>{b}</div>"
        f"<div class='aspects__cell aspects__cell--exact'>{_fmt_deg(exact)}</div>"
        f"<div class='aspects__cell aspects__cell--delta' title='Orb'>{_fmt_deg(delta)}</div>"
        "</div>"
    )


def _render_block(title: str, hits: Sequence[AspectHit]) -> str:
    if not hits:
        return ""
    head = (
        "<div class='aspects__head'>"
        "<div>Body A</div><div>Aspect</div><div>Body B</div><div>Angle</div><div>Delta</div>"
        "</div>"
    )
    rows = []
    for h in hits:
        a = getattr(h.body_a, "symbol", str(h.body_a))
        b = getattr(h.body_b, "symbol", str(h.body_b))
        rows.append(_row(a, h.aspect, b, h.exact_angle, h.delta))
    body = "<div class='aspects__grid'>" + "".join(rows) + "</div>"
    return f"<div class='aspects__block'><div class='section__title'>{title}</div>{head}{body}</div>"


def render_aspects_section(
    horoscope,
    *,
    aspects: Sequence[Aspect] = MAJOR_ASPECTS,
    include_houses: bool = True,
    exclude: Iterable[Planet] = (),
) -> str:
    """Return an HTML section with planetary and (optionally) planet–house aspects.

    This function is additive and does not alter existing output structure. Callers
    can embed its return value where appropriate in a page.
    """
    hits_pp = compute_planetary_aspects(horoscope=horoscope, aspects=aspects, exclude=exclude)
    html = ["<div class='aspects'>"]
    html.append(_render_block("Planetary Aspects", hits_pp))

    if include_houses:
        hits_ph = compute_house_aspects(horoscope=horoscope, aspects=aspects, exclude=exclude)
        html.append(_render_block("Planet–House Aspects", hits_ph))

    html.append("</div>")
    return "".join(html)

