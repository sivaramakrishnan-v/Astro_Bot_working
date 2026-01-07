from datetime import datetime, timedelta
from typing import Tuple

def decimal_year_to_date(decimal_year: float) -> datetime:
    """Convert decimal year to datetime"""
    year = int(decimal_year)
    fractional_year = decimal_year - year

    # Approximate days in year
    days_in_year = 365.25

    # Calculate days from start of year
    days = fractional_year * days_in_year

    # Create date
    date = datetime(year, 1, 1) + timedelta(days=days)
    return date

def date_to_decimal_year(date: datetime) -> float:
    """Convert datetime to decimal year"""
    year = date.year
    start_of_year = datetime(year, 1, 1)
    end_of_year = datetime(year + 1, 1, 1)

    # Days since start of year
    days_since_start = (date - start_of_year).days

    # Total days in year (approximate)
    total_days = (end_of_year - start_of_year).days

    fractional_year = days_since_start / total_days
    return year + fractional_year

def dms(degrees: float) -> str:
    """Convert degrees to degrees-minutes-seconds format"""
    deg = int(degrees)
    minutes_part = (degrees - deg) * 60
    minutes = int(minutes_part)
    seconds = int((minutes_part - minutes) * 60)
    return f"{deg}°{minutes}'{seconds}\""

def time_format(hours: float, show_seconds: bool = False) -> str:
    """Format hours as time string"""
    h = int(hours)
    m = int((hours - h) * 60)
    if show_seconds:
        s = int(((hours - h) * 60 - m) * 60)
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{h:02d}:{m:02d}"

class Mod:
    def __init__(self, modulus: int):
        self.modulus = modulus

    def sub(self, a: int, b: int) -> int:
        result = a - b
        while result < 0:
            result += self.modulus
        return result % self.modulus

def format_dms_colon(degrees: float) -> str:
    """Format absolute degrees as DDD : MM : SS.

    - Normalizes to [0, 360)
    - Rounds to nearest arcsecond with carry
    """
    deg_norm = degrees % 360.0
    total_arcsec = int(round(deg_norm * 3600.0))
    d = (total_arcsec // 3600) % 360
    m = (total_arcsec % 3600) // 60
    s = total_arcsec % 60
    return f"{d:03d} : {m:02d} : {s:02d}"

def format_dms_colon_within(degrees: float) -> str:
    """Format degrees within current sign (0–29) as DD : MM : SS."""
    within = degrees % 30.0
    total_arcsec = int(round(within * 3600.0))
    d = (total_arcsec // 3600) % 30
    m = (total_arcsec % 3600) // 60
    s = total_arcsec % 60
    return f"{d:02d} : {m:02d} : {s:02d}"

def within_sign_decimal(degrees: float, precision: int = 14) -> str:
    """Return degrees within sign as decimal string with precision (like Java)."""
    val = degrees % 30.0
    return f"{val:.{precision}f}"

def format_dms_colon(degrees: float) -> str:
    """Format degrees as Java-style D : M : S with zero padding.

    - Normalizes degrees to [0, 360)
    - Rounds to the nearest arcsecond with carry to minutes/degrees
    - Returns like: "157 : 05 : 29"
    """
    deg_norm = degrees % 360.0
    total_arcsec = int(round(deg_norm * 3600.0))
    d = (total_arcsec // 3600) % 360
    m = (total_arcsec % 3600) // 60
    s = total_arcsec % 60
    return f"{d:03d} : {m:02d} : {s:02d}"
