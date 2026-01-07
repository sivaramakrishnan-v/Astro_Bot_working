from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Iterable, Iterator, List, Optional

from astrosoft.consts import Planet
from astrosoft.utils import date_to_decimal_year, decimal_year_to_date


NAK_LENGTH_DEG = 360.0 / 27.0  # 13°20' = 13.333... deg


def _order_by_dasa() -> List[Planet]:
    # Sun, Moon, Mars, Rahu, Jupiter, Saturn, Mercury, Ketu, Venus
    return [
        Planet.SUN,
        Planet.MOON,
        Planet.MARS,
        Planet.RAHU,
        Planet.JUPITER,
        Planet.SATURN,
        Planet.MERCURY,
        Planet.KETU,
        Planet.VENUS,
    ]


def _of_dasa_no(n: int) -> Planet:
    order = _order_by_dasa()
    return order[n % 9]


def _dasa_lords(start: Planet) -> Iterable[Planet]:
    order = _order_by_dasa()
    start_idx = order.index(start)
    for i in range(9):
        yield order[(start_idx + i) % 9]


def _now_decimal_year() -> float:
    return date_to_decimal_year(datetime.now())


@dataclass
class DasaNode:
    lord: Planet
    start: float
    end: float
    level: int
    parent: Optional[DasaNode] = None

    def is_running(self, today: Optional[float] = None) -> bool:
        t = _now_decimal_year() if today is None else today
        return (t > self.start) and (t < self.end)

    def period_years(self) -> float:
        if self.parent is None:
            return float(self.lord.dasa_period)
        return (self.parent.period_years() * float(self.lord.dasa_period)) / 120.0


class VimDasa:
    def __init__(self, lord: Planet, parent: Optional[DasaNode], start: float, level: int):
        self.node = DasaNode(lord=lord, start=start, end=start, level=level, parent=parent)
        # compute end immediately from period
        self.node.end = start + self.node.period_years()
        self._sub: Optional[Dict[Planet, VimDasa]] = None

    @property
    def lord(self) -> Planet:
        return self.node.lord

    @property
    def start(self) -> float:
        return self.node.start

    @property
    def end(self) -> float:
        return self.node.end

    @property
    def level(self) -> int:
        return self.node.level

    def period_years(self) -> float:
        return self.node.period_years()

    def is_leaf(self) -> bool:
        # Up to 3 levels: Maha (1), Antara (2), Pratyantara (3). Leaf when next would exceed 3
        return self.level > Vimshottari.MAX_LEVEL - 1

    def sub_dasas(self) -> Dict[Planet, "VimDasa"]:
        if self._sub is None and not self.is_leaf():
            self._sub = VimDasa.generate_sub_dasas(self.lord, self.node, self.start, self.level)
        return self._sub or {}

    @staticmethod
    def generate_sub_dasas(lord: Planet, parent: Optional[DasaNode], start: float, level: int) -> Dict[Planet, "VimDasa"]:
        out: Dict[Planet, VimDasa] = {}
        t = start
        for sub in _dasa_lords(lord):
            d = VimDasa(sub, parent, t, level + 1)
            t = d.end
            out[sub] = d
        return out

    def current(self, today: Optional[float] = None) -> "VimDasa":
        if self.is_leaf() or not self.sub_dasas():
            return self
        for d in self.iter_sub_dasas():
            if (today or _now_decimal_year()) > d.start and (today or _now_decimal_year()) < d.end:
                return d.current(today)
        return self

    def iter_sub_dasas(self) -> Iterator["VimDasa"]:
        for p in _dasa_lords(self.lord):
            sub = self.sub_dasas().get(p)
            if sub is not None:
                yield sub

    def label(self) -> str:
        # e.g., Su/Mo/Ma depending on level chain
        chain: List[str] = [self.lord.symbol]
        par = self.node.parent
        while par is not None and isinstance(par, DasaNode):
            chain.insert(0, par.lord.symbol)
            par = par.parent
        return "/".join(chain)

    def start_date(self) -> datetime:
        return decimal_year_to_date(self.start)

    def end_date(self) -> datetime:
        return decimal_year_to_date(self.end)


class Vimshottari:
    MAX_LEVEL = 3  # Maha, Antara, Pratyantara

    def __init__(self, moon_longitude_deg: float, birth_date: datetime):
        self.start_lord = self._start_lord_from_moon(moon_longitude_deg)
        self.balance_years = self._compute_balance_years(moon_longitude_deg, self.start_lord)

        birth_dec = date_to_decimal_year(datetime(birth_date.year, birth_date.month, birth_date.day))
        start = (birth_dec + self.balance_years) - float(self.start_lord.dasa_period)

        # Generate root level (Maha dasha sequence starting at start_lord)
        self._root: Dict[Planet, VimDasa] = VimDasa.generate_sub_dasas(self.start_lord, None, start, 0)

    @staticmethod
    def _start_lord_from_moon(moon_lon: float) -> Planet:
        # Identify nakshatra index i in [0..26]
        i = int(moon_lon // NAK_LENGTH_DEG)
        # Starting dasa lord is offset +7 in dasa order
        return _of_dasa_no(int(i + 7))

    @staticmethod
    def _compute_balance_years(moon_lon: float, start_lord: Planet) -> float:
        # Remaining arc in the current nakshatra (in arcminutes)
        balance_deg = NAK_LENGTH_DEG - (moon_lon % NAK_LENGTH_DEG)
        balance_arcmin = balance_deg * 60.0
        # 800 arcminutes per nakshatra; scale to lord period
        return (balance_arcmin * float(start_lord.dasa_period)) / 800.0

    def dasas(self) -> Iterable[VimDasa]:
        for p in _dasa_lords(self.start_lord):
            yield self._root[p]

    def current(self) -> Optional[VimDasa]:
        for d in self.dasas():
            t = _now_decimal_year()
            if t > d.start and t < d.end:
                return d.current(t)
        return None

    # Convenience to build from astrosoft.Horoscope
    @classmethod
    def from_horoscope(cls, horoscope) -> "Vimshottari":
        # Moon longitude is sidereal position already computed in Horoscope
        moon = horoscope.get_planetary_position(Planet.MOON)
        bd = horoscope.birth_data
        bdt = datetime(bd.year, bd.month, bd.date)
        return cls(moon, bdt)

