# Astro Birth Chat

A small Flask web app that guides a user through entering birth details and returns Vedic astrology outputs powered by the local `astrosoft` library (pyswisseph). Includes offline city lookup, suggestions, fallback manual coordinates, and renders Rasi/Navamsa/aspects/dasha.

## Features
- Chat-style flow with session-backed stages (DOB, time, place, lat/lon/tz).
- Offline place database from `data/LatitudeLongitudes.xml` with autocomplete suggestions and fallback to manual coordinates.
- Chart rendering: South Indian rasi grid, Navamsa (D9), aspects map, Vimshottari dasha table, and aspect listings.
- API endpoints for chat (`/message`, `/messages`, `/stage`, `/suggest_places`) and reset.

## Project layout
- `app.py`: Flask factory, routes, session flow, loads place DB.
- `static/chat.js`, `static/chat.css`, `templates/chat.html`: chat UI.
- `services/validation.py`, `services/places.py`: input parsing and offline lookup helpers.
- `astrosoft`, `astrosoft_aspects`, `astrosoft_dasha`: core Vedic calculations (pyswisseph).
- `data/LatitudeLongitudes*.xml`: offline place data.

## Getting started
1. Python 3.10+ recommended. `pyswisseph` ships compiled wheels; on platforms without wheels you may need build tools.
2. Create a virtual env:
   - Windows: `python -m venv .venv; .\.venv\Scripts\activate`
   - Unix: `python -m venv .venv && source .venv/bin/activate`
3. Install deps: `pip install -r requirements.txt`.
4. Optional env vars:
   - `FLASK_SECRET_KEY` (defaults to dev value).
   - `PORT` (defaults to `5000`).
5. Run the app: `python app.py` and open http://localhost:5000.
   - Place suggestions use `data/LatitudeLongitudes.xml`; if missing, the app still runs but will ask for manual lat/lon/tz.

## CLI and examples
- CLI: `python -m astrosoft.cli --help` for command-line horoscope output (ascendant, rasi, ayanamsa, optional planets/chart).
- Script: `python examples/quick_start.py` to print chart basics using sample birth data.

## Notes
- Calculations rely on Swiss Ephemeris via `pyswisseph`.
- Static assets are served directly by Flask; no build step required.
