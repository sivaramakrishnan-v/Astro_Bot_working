"""
Astrosoft Python Package (core)

Exports the core classes using package-relative imports. This makes the
package installable and usable via `import astrosoft` or the `astrosoft` CLI.
"""

from .horoscope import Horoscope
from .beans import BirthData, Place
from .consts import Planet, Rasi, Ayanamsa

__version__ = "0.1.0"
__all__ = ["Horoscope", "BirthData", "Place", "Planet", "Rasi", "Ayanamsa"]
