from __future__ import annotations

import os
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional


def _normalize_key(s: str) -> str:
    return " ".join(s.strip().lower().split())


def lookup_place(db: List[Dict[str, Any]], text: str) -> Optional[Dict[str, Any]]:
    """Return dict with keys: name, lat, lon, tz if found; else None."""
    key_full = _normalize_key(text)
    parts = [p.strip() for p in text.split(",") if p.strip()]
    key_city = _normalize_key(parts[0]) if parts else None

    for rec in db:
        keys = rec.get("_keys", [])
        if key_full in keys:
            return rec

    if key_city:
        for rec in db:
            if key_city in rec.get("_keys", []):
                return rec
    return None


def suggest_places(db: List[Dict[str, Any]], prefix: str, limit: int = 10) -> List[str]:
    """Return list of display names whose keys start with prefix."""
    pfx = _normalize_key(prefix)
    seen = set()
    out: List[str] = []
    for rec in db:
        keys = rec.get("_keys", [])
        if any(k.startswith(pfx) for k in keys):
            name = rec.get("name") or rec.get("city")
            if not name or name in seen:
                continue
            seen.add(name)
            out.append(name)
            if len(out) >= limit:
                break
    return out


def load_places_xml(path: str) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    if not os.path.exists(path):
        return records
    try:
        tree = ET.parse(path)
        root = tree.getroot()
    except Exception:
        return records

    def degmin_to_decimal(val_text: str, direction: str) -> Optional[float]:
        try:
            f = float(val_text)
        except Exception:
            return None
        deg = int(abs(f))
        minutes = round((abs(f) - deg) * 100.0, 6)
        dec = deg + (minutes / 60.0)
        if direction.upper() in ("S", "W"):
            dec = -dec
        return round(dec, 6)

    TZ_MAP = {
        "IST": 5.5,
        "Asia/Kolkata": 5.5,
        "America/New_York": -5.0,
        "UTC": 0.0,
        "GMT": 0.0,
    }

    for country in root.findall("country"):
        country_name_el = country.find("name")
        tzid_el = country.find("timezoneid")
        country_name = (country_name_el.text or "").strip() if country_name_el is not None else ""
        tzid = (tzid_el.text or "").strip() if tzid_el is not None else ""
        tz_offset = TZ_MAP.get(tzid, None)

        for state in country.findall("state"):
            state_name_el = state.find("name")
            state_name = (state_name_el.text or "").strip() if state_name_el is not None else ""

            for city in state.findall("city"):
                name_el = city.find("name")
                lat_el = city.find("latitude")
                lon_el = city.find("longitude")
                if name_el is None or lat_el is None or lon_el is None:
                    continue
                city_name = (name_el.text or "").strip()
                lat = degmin_to_decimal(lat_el.text or "", lat_el.get("dir", ""))
                lon = degmin_to_decimal(lon_el.text or "", lon_el.get("dir", ""))
                if lat is None or lon is None:
                    continue

                disp_name = city_name
                parts = [city_name]
                if state_name:
                    parts.append(state_name)
                if country_name:
                    parts.append(country_name)
                full_name = ", ".join(parts)

                keys = {
                    _normalize_key(city_name),
                    _normalize_key(full_name),
                }
                rec: Dict[str, Any] = {
                    "name": full_name,
                    "city": city_name,
                    "lat": lat,
                    "lon": lon,
                    "tz": tz_offset,
                    "_keys": sorted(keys),
                }
                records.append(rec)

    return records

