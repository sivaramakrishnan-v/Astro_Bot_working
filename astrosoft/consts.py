from enum import Enum
from typing import List, Set

class Planet(Enum):
    SUN = ("Su", 0, 6.0, 0)
    MOON = ("Mo", 1, 10.0, 1)
    MARS = ("Ma", 4, 7.0, 2)
    MERCURY = ("Me", 2, 17.0, 6)
    JUPITER = ("Ju", 5, 16.0, 4)
    VENUS = ("Ve", 3, 20.0, 8)
    SATURN = ("Sa", 6, 19.0, 5)
    # Use MEAN node (10) per requested expectations
    RAHU = ("Ra", 10, 18.0, 3)
    KETU = ("Ke", -1, 7.0, 7)
    ASCENDANT = ("Asc", -1)
    RA_KE = ("Ra/Ke", -1)

    def __init__(self, sym: str, swiss_no: int, dasa_period: float = -1, dasa_no: int = -1):
        self.sym = sym
        self.swiss_planet_no = swiss_no
        self.dasa_period = dasa_period
        self.dasa_no = dasa_no

    @property
    def symbol(self) -> str:
        return self.sym

    @property
    def planet_no(self) -> int:
        return self.swiss_planet_no

    @classmethod
    def of_index(cls, index: int) -> 'Planet':
        planets = [cls.SUN, cls.MOON, cls.MARS, cls.MERCURY, cls.JUPITER, cls.VENUS, cls.SATURN, cls.RAHU, cls.KETU]
        return planets[index % 9]

    @classmethod
    def all_planets(cls) -> Set['Planet']:
        return {cls.SUN, cls.MOON, cls.MARS, cls.MERCURY, cls.JUPITER, cls.VENUS, cls.SATURN, cls.RAHU, cls.KETU}

    @classmethod
    def major_planets(cls) -> Set['Planet']:
        return {cls.SUN, cls.MOON, cls.MARS, cls.MERCURY, cls.JUPITER, cls.VENUS, cls.SATURN}

    @classmethod
    def planets_asc(cls) -> Set['Planet']:
        return cls.all_planets() | {cls.ASCENDANT}

    @classmethod
    def papa_planets(cls) -> Set['Planet']:
        return {cls.SUN, cls.MARS, cls.SATURN, cls.RAHU, cls.KETU}

    @classmethod
    def suba_planets(cls) -> Set['Planet']:
        return {cls.JUPITER, cls.VENUS, cls.MERCURY}

    def is_node(self) -> bool:
        return self in {self.RAHU, self.KETU}

    def is_asc(self) -> bool:
        return self == self.ASCENDANT

    def is_benefic(self) -> bool:
        return self in self.suba_planets()

    def is_malefic(self) -> bool:
        return self in self.papa_planets()

    def exalted_rasi(self) -> 'Rasi':
        exalted_map = {
            self.SUN: Rasi.MESHA,
            self.MOON: Rasi.VRISHABHA,
            self.MARS: Rasi.MAKARA,
            self.MERCURY: Rasi.KANYA,
            self.JUPITER: Rasi.KATAKA,
            self.VENUS: Rasi.MEENA,
            self.SATURN: Rasi.THULA
        }
        return exalted_map.get(self)

    def debilitated_rasi(self) -> 'Rasi':
        debilitated_map = {
            self.SUN: Rasi.THULA,
            self.MOON: Rasi.VRICHHIKA,
            self.MARS: Rasi.KATAKA,
            self.MERCURY: Rasi.MEENA,
            self.JUPITER: Rasi.MAKARA,
            self.VENUS: Rasi.KANYA,
            self.SATURN: Rasi.MESHA
        }
        return debilitated_map.get(self)

class Rasi(Enum):
    MESHA = ("Ari", Planet.MARS)
    VRISHABHA = ("Tau", Planet.VENUS)
    MITHUNA = ("Gem", Planet.MERCURY)
    KATAKA = ("Can", Planet.MOON)
    SIMHA = ("Leo", Planet.SUN)
    KANYA = ("Vir", Planet.MERCURY)
    THULA = ("Lib", Planet.VENUS)
    VRICHHIKA = ("Sco", Planet.MARS)
    DHANUS = ("Sag", Planet.JUPITER)
    MAKARA = ("Cap", Planet.SATURN)
    KUMBHA = ("Aqu", Planet.SATURN)
    MEENA = ("Pis", Planet.JUPITER)

    def __init__(self, sym: str, owner: Planet):
        self.sym = sym
        self.owner = owner

    @classmethod
    def of_index(cls, index: int) -> 'Rasi':
        return list(cls)[index % 12]

    @classmethod
    def of_deg(cls, deg: float) -> 'Rasi':
        return cls.of_index(int(deg / 30))

    @property
    def symbol(self) -> str:
        return self.sym

    @property
    def idx(self) -> int:
        """Zero-based index of the sign (MESHA=0 .. MEENA=11)."""
        return list(Rasi).index(self)

    def absolute(self, pos: int) -> 'Rasi':
        return self.of_index(self.idx + pos)

    def next(self) -> 'Rasi':
        return self.absolute(1)

    def previous(self) -> 'Rasi':
        return self.absolute(-1)

    def trines(self) -> List['Rasi']:
        return [self, self.absolute(4), self.absolute(8)]

    def bhava(self, ascendant: 'Rasi') -> int:
        return ((self.idx - ascendant.idx) % 12) + 1

    def is_odd_sign(self) -> bool:
        # Odd signs are 1,3,5,7,9,11 -> indices 0,2,4,6,8,10
        return self.idx % 2 == 0

    def is_even_sign(self) -> bool:
        return not self.is_odd_sign()

    def is_movable_sign(self) -> bool:
        movable = {self.MESHA, self.KATAKA, self.THULA, self.MAKARA}
        return self in movable

    def is_fixed_sign(self) -> bool:
        fixed = {self.VRISHABHA, self.SIMHA, self.VRICHHIKA, self.KUMBHA}
        return self in fixed

# Note: Do not mutate Enum internals. Use Rasi.idx for numeric index.

class Ayanamsa(Enum):
    LAHARI = "Lahari"
    RAMAN = "Raman"
    KRISHNAMOORTHY = "Krishnamoorthy"

class Varga(Enum):
    RASI = "Rasi"
    BHAVA = "Bhava"
    HORA = "Hora"
    DREKKANA = "Drekkana"
    CHATURTHAMSA = "Chaturthamsa"
    PANCHAMSA = "Panchamsa"
    SHASHTHAMSA = "Shashthamsa"
    SAPTAMSA = "Saptamsa"
    ASHTAMSA = "Ashtamsa"
    NAVAMSA = "Navamsa"
    DASHAMSA = "Dashamsa"
    EKADASHAMSA = "Ekadashamsa"
    DWADASHAMSA = "Dwadashamsa"
    SHODASHAMSA = "Shodashamsa"
    VIMSHAMSA = "Vimshamsa"
    CHATURVIMSHAMSA = "Chaturvimshamsa"
    SAPTAVIMSHAMSA = "Saptavimshamsa"
    TRIMSHAMSA = "Trimshamsa"
    KHAVEDAMSA = "Khavedamsa"

class Thithi(Enum):
    PRATHAMA = 1
    DWITIYA = 2
    TRITIYA = 3
    CHATURTHI = 4
    PANCHAMI = 5
    SHASHTI = 6
    SAPTAMI = 7
    ASHTAMI = 8
    NAVAMI = 9
    DASHAMI = 10
    EKADASHI = 11
    DWADASHI = 12
    TRAYODASHI = 13
    CHATURDASHI = 14
    POORNIMA = 15
    AMAVASYA = 16

    @classmethod
    def of_deg(cls, sun_deg: float, moon_deg: float) -> 'Thithi':
        diff = (moon_deg - sun_deg) % 360
        thithi_index = int(diff / 12)
        return list(cls)[thithi_index % 16]

class Paksha(Enum):
    SHUKLA = "Shukla"
    KRISHNA = "Krishna"

    @classmethod
    def of_deg(cls, sun_deg: float, moon_deg: float) -> 'Paksha':
        diff = (moon_deg - sun_deg) % 360
        return cls.SHUKLA if diff < 180 else cls.KRISHNA

class Yoga(Enum):
    VISHKUMBHA = 1
    PRITI = 2
    AYUSHMAN = 3
    SAUBHAGYA = 4
    SHOBHANA = 5
    ATIGANDA = 6
    SUKARMAN = 7
    DHRTI = 8
    SHULA = 9
    GANDA = 10
    VRIDDHI = 11
    DHRUVA = 12
    VYAGHATA = 13
    HARSHANA = 14
    VAJRA = 15
    SIDDHI = 16
    VYATIPATA = 17
    VARIYAN = 18
    PARIGHA = 19
    SHIVA = 20
    SIDDHA = 21
    SADHYA = 22
    SHUBHA = 23
    SHUKLA = 24
    BRAHMA = 25
    INDRA = 26
    VAIDHRITI = 27

    @classmethod
    def of_deg(cls, sun_deg: float, moon_deg: float) -> 'Yoga':
        total = (sun_deg + moon_deg) % 360
        yoga_index = int(total / (360/27))
        return list(cls)[yoga_index % 27]

class Nakshathra(Enum):
    ASHWINI = 1
    BHARANI = 2
    KRITTIKA = 3
    ROHINI = 4
    MRIGASHIRA = 5
    ARDRA = 6
    PUNARVASU = 7
    PUSHYA = 8
    ASHLESHA = 9
    MAGHA = 10
    PURVA_PHALGUNI = 11
    UTTARA_PHALGUNI = 12
    HASTA = 13
    CHITRA = 14
    SWATI = 15
    VISHAKHA = 16
    ANURADHA = 17
    JYESHTHA = 18
    MULA = 19
    PURVA_ASHADHA = 20
    UTTARA_ASHADHA = 21
    SHRAVANA = 22
    DHANISHTA = 23
    SHATABHISHA = 24
    PURVA_BHADRAPADA = 25
    UTTARA_BHADRAPADA = 26
    REVATI = 27

    @classmethod
    def of_deg(cls, deg: float) -> 'Nakshathra':
        nakshathra_index = int((deg % 360) / (360/27))
        return list(cls)[nakshathra_index % 27]

class Karaka(Enum):
    ATMAKARAKA = 0
    AMATYAKARAKA = 1
    BHATYAKARAKA = 2
    MATRIKARAKA = 3
    PITRIKARAKA = 4
    PUTRAKARAKA = 5
    GNATIKA = 6
    DARAKARAKA = 7
    STRIKARAKA = 8
