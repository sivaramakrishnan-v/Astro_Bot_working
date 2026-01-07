from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from enum import Enum
import swisseph as swe

@dataclass
class Place:
    name: str
    latitude: float
    longitude: float
    timezone: float

    def __str__(self) -> str:
        return f"{self.name} ({self.latitude:.4f}, {self.longitude:.4f}, TZ: {self.timezone})"

@dataclass
class BirthData:
    name: str
    date: int
    month: int
    year: int
    hour: int
    minute: int
    second: int = 0
    place: Place = None
    sex: str = "M"  # M or F

    def birth_datetime(self) -> datetime:
        return datetime(self.year, self.month, self.date, self.hour, self.minute, self.second)

    def birth_julian_day(self) -> float:
        dt = self.birth_datetime()
        ut_hours = dt.hour + dt.minute/60.0 + dt.second/3600.0 - self.time_zone()
        jd = swe.julday(dt.year, dt.month, dt.day, ut_hours)
        return jd

    def birth_sd(self):
        """Return julian day for calculations (UT)."""
        return self.birth_julian_day()

    def birth_day_string(self) -> str:
        return f"{self.date:02d}-{self.month:02d}-{self.year}"

    def birth_time(self) -> float:
        return self.hour + self.minute/60.0 + self.second/3600.0

    def longitude(self) -> float:
        return self.place.longitude if self.place else 0.0

    def latitude(self) -> float:
        return self.place.latitude if self.place else 0.0

    def time_zone(self) -> float:
        return self.place.timezone if self.place else 0.0

@dataclass
class Degree:
    degrees: float

    def __str__(self) -> str:
        deg = int(self.degrees)
        min_part = (self.degrees - deg) * 60
        min_int = int(min_part)
        sec = int((min_part - min_int) * 60)
        return f"{deg}°{min_int}'{sec}\""

@dataclass
class NakshathraPada:
    nakshathra: 'Nakshathra'
    pada: int

    def __init__(self, longitude: float):
        from .consts import Nakshathra
        nak_deg = (longitude % 360) / (360/27)
        nak_index = int(nak_deg)
        self.nakshathra = list(Nakshathra)[nak_index % 27]
        self.pada = (int(nak_deg * 4) % 4) + 1

    def __str__(self) -> str:
        return f"{self.nakshathra.name} {self.pada}"

@dataclass
class HousePosition:
    class Bhava(Enum):
        LAGNA = 1
        DHANA = 2
        SAHAJA = 3
        SUKHA = 4
        PUTRA = 5
        ARI = 6
        YUVATI = 7
        RANDHRA = 8
        DHARMA = 9
        KARMA = 10
        LABHA = 11
        VYAYA = 12

    ascendant_position: float
    house_cusps: list[float]

    def get_ascendant(self) -> 'Rasi':
        from .consts import Rasi
        return Rasi.of_deg(self.ascendant_position)

    def get_sidereal_time(self) -> float:
        # Simplified - would need proper calculation
        return 0.0

    def get_bhava(self, house_num: int) -> Bhava:
        return self.Bhava(house_num)

    def locate_house(self, longitude: float) -> int:
        """Find which house a planet is in"""
        asc_deg = self.ascendant_position
        relative_deg = (longitude - asc_deg) % 360
        house = int(relative_deg / 30) + 1
        return house % 12 or 12

@dataclass
class PlanetaryInfo:
    planet_positions: dict['Planet', float]
    planet_directions: dict['Planet', bool]
    house_position: HousePosition

    def __post_init__(self):
        from .consts import Planet, Rasi, Varga, Nakshathra, Karaka
        from collections import defaultdict

        # Calculate derived data
        self.planet_rasi = {}
        self.planet_location = {}
        self.planet_bhava = {}
        self.planet_nakshathra = {}
        self.planet_karaka = {}
        self.div_chart = defaultdict(dict)

        # Set ascendant position
        self.planet_positions[Planet.ASCENDANT] = self.house_position.ascendant_position

        # Calculate for each planet
        rasi_positions = []
        lagna = self.house_position.get_ascendant().idx

        for planet in Planet.planets_asc():
            if planet == Planet.ASCENDANT:
                continue

            pos = self.planet_positions[planet]
            rasi_num = int(pos / 30) + 1
            self.planet_rasi[planet] = Rasi.of_index(rasi_num - 1)
            self.planet_location[planet] = ((rasi_num - lagna) % 12) + 1
            self.planet_bhava[planet] = self.house_position.get_bhava(self.planet_location[planet])
            self.planet_nakshathra[planet] = NakshathraPada(pos)

            if not planet.is_node() and not planet.is_asc():
                rasi_positions.append((planet, pos % 30))

        # Sort for karakas
        rasi_positions.sort(key=lambda x: x[1], reverse=True)
        for i, (planet, _) in enumerate(rasi_positions):
            self.planet_karaka[planet] = Karaka(i)

    def get_planet_position(self, planet: 'Planet') -> float:
        return self.planet_positions[planet]

    def get_planet_rasi(self, planet: 'Planet') -> 'Rasi':
        return self.planet_rasi[planet]

    def get_planet_location(self, planet: 'Planet') -> int:
        return self.planet_location[planet]

    def get_div_chart(self, varga: 'Varga' = None) -> dict:
        if varga:
            return self.div_chart[varga]
        return self.div_chart
