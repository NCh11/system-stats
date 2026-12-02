#!/usr/bin/env python3
"""weather tool: weather report for a city via Open-Meteo as JSON.

Arguments arrive as JSON in TOOL_ARGS, stdout is the tool result. Uses only
the Python standard library. The location is resolved from the mandatory
`city` argument via the Open-Meteo Geocoding API; there is no IP lookup.
One requested section prints its result unwrapped; several print an object
keyed by section name. Invalid arguments print {"error": ...} and exit 1;
a failed lookup or request puts "error" inside its section while the tool
still exits 0.
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
DEFAULT_DAYS = 3
MIN_DAYS = 1
MAX_DAYS = 16
HTTP_TIMEOUT = 10

CURRENT_FIELDS = (
    "temperature_2m,relative_humidity_2m,apparent_temperature,"
    "weather_code,wind_speed_10m"
)
DAILY_FIELDS = (
    "weather_code,temperature_2m_max,temperature_2m_min,"
    "precipitation_probability_max"
)


def _get_json(url, params):
    """Fetch and decode JSON; raise a readable error on any failure."""
    query = urllib.parse.urlencode(params)
    req = urllib.request.Request(
        f"{url}?{query}", headers={"User-Agent": "weather-skill/1.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} from {url}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"network error contacting {url}: {e.reason}")


def _section(fn):
    """Run a collector; on failure report the error inside the section."""
    try:
        return fn()
    except Exception as e:
        return {"error": str(e)}


def _geocode(city):
    """Resolve a city name to (name, latitude, longitude)."""
    data = _get_json(
        GEOCODE_URL,
        {"name": city, "count": 1, "language": "ru", "format": "json"},
    )
    results = data.get("results") or []
    if not results:
        raise RuntimeError(f"city not found: {city!r}")
    top = results[0]
    return top.get("name", city), top["latitude"], top["longitude"]


def _forecast(city, days):
    name, lat, lon = _geocode(city)
    data = _get_json(
        FORECAST_URL,
        {
            "latitude": lat,
            "longitude": lon,
            "current": CURRENT_FIELDS,
            "daily": DAILY_FIELDS,
            "timezone": "auto",
            "forecast_days": days,
        },
    )
    return name, {"latitude": lat, "longitude": lon}, data


def collect_current(city, days):
    name, coords, data = _forecast(city, days)
    cur = data.get("current") or {}
    return {
        "location": {"name": name, **coords},
        "time": cur.get("time"),
        "temperature_2m": cur.get("temperature_2m"),
        "apparent_temperature": cur.get("apparent_temperature"),
        "relative_humidity_2m": cur.get("relative_humidity_2m"),
        "wind_speed_10m": cur.get("wind_speed_10m"),
        "weather_code": cur.get("weather_code"),
        "units": {
            "temperature": data.get("current_units", {}).get("temperature_2m"),
            "wind_speed": data.get("current_units", {}).get("wind_speed_10m"),
        },
    }


def collect_daily(city, days):
    name, coords, data = _forecast(city, days)
    d = data.get("daily") or {}
    dates = d.get("time") or []
    out = []
    for i, date in enumerate(dates):
        out.append(
            {
                "date": date,
                "temp_max": _at(d.get("temperature_2m_max"), i),
                "temp_min": _at(d.get("temperature_2m_min"), i),
                "precipitation_probability_max": _at(
                    d.get("precipitation_probability_max"), i
                ),
                "weather_code": _at(d.get("weather_code"), i),
            }
        )
    return {
        "location": {"name": name, **coords},
        "units": {
            "temperature": data.get("daily_units", {}).get("temperature_2m_max"),
            "precipitation_probability": data.get("daily_units", {}).get(
                "precipitation_probability_max"
            ),
        },
        "days": out,
    }


def _at(seq, i):
    if seq is None or i >= len(seq):
        return None
    return seq[i]


def _days_arg(args):
    v = args.get("days", DEFAULT_DAYS)
    if isinstance(v, bool) or not isinstance(v, int):
        raise ValueError(f"days must be an integer, got {v!r}")
    if not MIN_DAYS <= v <= MAX_DAYS:
        raise ValueError(f"days must be {MIN_DAYS}..{MAX_DAYS}, got {v}")
    return v


def main() -> int:
    try:
        args = json.loads(os.environ.get("TOOL_ARGS", "{}"))
        if not isinstance(args, dict):
            raise ValueError("TOOL_ARGS must be a JSON object")
        city = args.get("city")
        if not isinstance(city, str) or not city.strip():
            raise ValueError("city is required and must be a non-empty string")
        city = city.strip()
        section = args.get("section", "current")
        if not isinstance(section, str):
            raise ValueError(f"section must be a string, got {section!r}")
        names = list(dict.fromkeys(s.strip() for s in section.split(",") if s.strip()))
        if not names:
            raise ValueError("section must not be empty")
        if "all" in names:
            if len(names) > 1:
                raise ValueError("'all' cannot be combined with other sections")
            names = ["current", "daily"]
        else:
            bad = sorted(set(names) - set(SECTIONS))
            if bad:
                raise ValueError(
                    f"unknown section(s): {', '.join(bad)} "
                    f"(valid: all, {', '.join(SECTIONS)})"
                )
        days = _days_arg(args)
    except (ValueError, TypeError) as e:
        print(json.dumps({"error": f"invalid arguments: {e}"}))
        return 1

    report = {}
    for name in names:
        fn = SECTIONS[name]
        report[name] = _section(lambda fn=fn: fn(city, days))

    print(json.dumps(report if len(report) > 1 else report[names[0]], indent=2))
    return 0


SECTIONS = {
    "current": collect_current,
    "daily": collect_daily,
}


if __name__ == "__main__":
    sys.exit(main())