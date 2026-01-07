import swisseph as swe
from typing import Dict
from .consts import Planet, Ayanamsa
from .beans import HousePosition


class SwissHelper:
    def __init__(self, birth_jd):
        self.birth_jd = birth_jd
        self.ayanamsa_type = Ayanamsa.LAHARI
        swe.set_ephe_path()  # Use default ephemeris path
        # Set sidereal mode default (Lahiri)
        swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)

    def set_ayanamsa(self, ayanamsa: Ayanamsa):
        self.ayanamsa_type = ayanamsa
        mode = {
            Ayanamsa.LAHARI: swe.SIDM_LAHIRI,
            getattr(Ayanamsa, 'RAMAN', None): getattr(swe, 'SIDM_RAMAN', swe.SIDM_LAHIRI),
            getattr(Ayanamsa, 'KRISHNAMOORTHY', None): getattr(swe, 'SIDM_KRISHNAMURTI', swe.SIDM_LAHIRI),
        }.get(ayanamsa, swe.SIDM_LAHIRI)
        swe.set_sid_mode(mode, 0, 0)

    def get_ayanamsa(self) -> float:
        try:
            return float(swe.get_ayanamsa(self.birth_jd))
        except Exception:
            return 0.0

    def get_planetary_position(self) -> Dict[Planet, float]:
        positions: Dict[Planet, float] = {}

        def lon_from_calc(res) -> float:
            # Normalize result shape to longitude float
            if isinstance(res, (list, tuple)):
                first = res[0]
                if isinstance(first, (list, tuple)):
                    return float(first[0])
                return float(first)
            return float(res)

        flags = getattr(swe, 'FLG_SWIEPH', 2) | getattr(swe, 'FLG_SPEED', 256) | getattr(swe, 'FLG_SIDEREAL', 4096)
        for planet in Planet.all_planets():
            if planet == Planet.KETU:
                rahu_res = swe.calc_ut(self.birth_jd, Planet.RAHU.planet_no, flags)
                rahu_lon = lon_from_calc(rahu_res)
                positions[planet] = (rahu_lon + 180.0) % 360.0
            else:
                res = swe.calc_ut(self.birth_jd, planet.planet_no, flags)
                positions[planet] = lon_from_calc(res)

        return positions

    def get_planet_direction(self) -> Dict[Planet, bool]:
        # Simplified - would need proper retrograde calculation
        directions = {}
        for planet in Planet.all_planets():
            directions[planet] = True  # Assume direct for now
        return directions

    def calc_house_position(self, longitude: float, latitude: float) -> HousePosition:
        # Compute tropical houses, then convert Asc to sidereal by subtracting ayanamsa.
        cusps, ascmc = swe.houses(self.birth_jd, latitude, longitude, b'P')
        asc = ascmc[0] if isinstance(ascmc, (list, tuple)) else float(ascmc)
        try:
            aya = float(swe.get_ayanamsa(self.birth_jd))
        except Exception:
            aya = 0.0
        asc_sidereal = (asc - aya) % 360.0
        return HousePosition(asc_sidereal, cusps[1:])  # cusps[0] is ascendant
