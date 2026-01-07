from typing import Optional
from .beans import BirthData, PlanetaryInfo, HousePosition, Place
from .consts import Planet, Rasi, Thithi, Paksha, Yoga, Ayanamsa
from .swiss_helper import SwissHelper

class Horoscope:
    def __init__(self, birth_data: BirthData):
        self.birth_data = birth_data
        self.swiss_helper = SwissHelper(birth_data.birth_sd())

        self.ayanamsa = 0.0
        self.sunrise = 0.0
        self.sunset = 0.0
        self.house_position: Optional[HousePosition] = None
        self.planetary_info: Optional[PlanetaryInfo] = None

        self.thithi: Optional[Thithi] = None
        self.paksha: Optional[Paksha] = None
        self.yoga: Optional[Yoga] = None

        self.calculate()

    @classmethod
    def create(cls, name: str, date: int, month: int, year: int,
               hour: int, minute: int, place: Place) -> 'Horoscope':
        birth_data = BirthData(name, date, month, year, hour, minute, 0, place)
        return cls(birth_data)

    def calculate(self):
        self.calc_planetary_info()
        self.calc_details()

    def calc_planetary_info(self):
        self.house_position = self.swiss_helper.calc_house_position(
            self.birth_data.longitude(), self.birth_data.latitude()
        )
        planetary_positions = self.swiss_helper.get_planetary_position()
        planet_directions = self.swiss_helper.get_planet_direction()

        self.planetary_info = PlanetaryInfo(
            planetary_positions, planet_directions, self.house_position
        )
        self.ayanamsa = self.swiss_helper.get_ayanamsa()

    def calc_details(self):
        sun_pos = self.planetary_info.get_planet_position(Planet.SUN)
        moon_pos = self.planetary_info.get_planet_position(Planet.MOON)

        self.thithi = Thithi.of_deg(sun_pos, moon_pos)
        self.paksha = Paksha.of_deg(sun_pos, moon_pos)
        self.yoga = Yoga.of_deg(sun_pos, moon_pos)

    def set_ayanamsa(self, ayanamsa: Ayanamsa):
        self.swiss_helper.set_ayanamsa(ayanamsa)
        self.calculate()

    def get_ascendant(self) -> Rasi:
        return self.house_position.get_ascendant()

    def get_rasi(self) -> Rasi:
        return self.planetary_info.get_planet_rasi(Planet.MOON)

    def get_planetary_position(self, planet: Planet) -> float:
        return self.planetary_info.get_planet_position(planet)

    def get_house_position(self) -> HousePosition:
        return self.house_position

    def get_planetary_info(self) -> PlanetaryInfo:
        return self.planetary_info

    def get_thithi(self) -> Thithi:
        return self.thithi

    def get_paksha(self) -> Paksha:
        return self.paksha

    def get_yoga(self) -> Yoga:
        return self.yoga

    def get_ayanamsa(self) -> float:
        return self.ayanamsa

    def get_sunrise(self) -> float:
        return self.sunrise

    def get_sunset(self) -> float:
        return self.sunset

    def __str__(self) -> str:
        result = f"Horoscope for {self.birth_data.name}\n"
        result += f"Born: {self.birth_data.birth_day_string()} at {self.birth_data.birth_time():.2f} hours\n"
        result += f"Place: {self.birth_data.place}\n"
        result += f"Ascendant: {self.get_ascendant()}\n"
        result += f"Moon Rasi: {self.get_rasi()}\n"
        result += f"Thithi: {self.thithi}\n"
        result += f"Paksha: {self.paksha}\n"
        result += f"Yoga: {self.yoga}\n"

        result += "\nPlanetary Positions:\n"
        for planet in Planet.all_planets():
            pos = self.get_planetary_position(planet)
            result += f"{planet.name}: {pos:.2f}°\n"

        return result
