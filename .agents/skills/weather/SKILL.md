---
name: weather
description: Get current weather and a daily forecast for a city via tools/weather/weather.py (Open-Meteo). Use when asked about current weather, temperature or a forecast in a specific city. The city must come from the chat; there is no IP-based lookup.
---

# weather

1. Take the city name from the user's request and pass it as the mandatory
   `city` argument. If no city is named, ask the user which city to use.
2. "What is the weather now" → `section` = `current` (also the tool's default).
   A multi-day request → `section` = `daily` with `days` (1..16, default 3).
   Both at once → `section` = `current,daily`.
3. Read `knowledge/weather/weather.md` for argument/format details and the
   WMO `weather_code` table.
4. Interpret the report and answer with one line per requested area, translating
   `weather_code` into plain words.

Interface (arguments, sections, output and error format) and interpretation
rules: `knowledge/weather/weather.md`.