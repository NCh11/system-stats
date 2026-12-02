# weather reference

Run from the project root; args go as JSON in `TOOL_ARGS`, result prints
to stdout as JSON. The location comes only from the `city` argument
(Open-Meteo Geocoding API); there is no IP-based lookup.

macOS / Linux (bash/zsh):

```bash
TOOL_ARGS='{"city":"Москва","section":"current"}' python3 tools/weather/weather.py
```

Windows (PowerShell):

```powershell
$env:TOOL_ARGS='{"city":"Москва","section":"current"}'; python tools\weather\weather.py
```

Windows (cmd):

```bat
set "TOOL_ARGS={"city":"Москва","section":"current"}" && python tools\weather\weather.py
```

## Arguments

- `city` — city name for geocoding; required, non-empty string.
- `section` — `current`, `daily`, `all`, or a comma-separated list;
  default `current`.
- `days` — forecast days in `daily`/`all`, 1..16, default 3.

## Sections

- `current` — temperature, apparent temperature, relative humidity, wind
  speed and `weather_code` for the current time. Includes `location`
  (resolved city name and coordinates) and `units`.
- `daily` — per-day `temp_max`, `temp_min`,
  `precipitation_probability_max` and `weather_code` for `days` days.
  Includes `location` and `units`.
- `all` — both `current` and `daily`; explicit only, cannot be combined
  with other sections.

## Output and error format

- One requested section — its result prints unwrapped; several — an
  object keyed by section name.
- Invalid arguments (missing/empty `city`, bad `section`, bad `days`) —
  `{"error": "invalid arguments: ..."}`, exit 1.
- A failed lookup or request (city not found, network/API error) —
  `"error"` inside its section's result, exit 0. Report the error text;
  do not invent a forecast.

## WMO weather_code

- `0` — clear sky (ясно).
- `1`, `2`, `3` — mainly clear, partly cloudy, overcast.
- `45`, `48` — fog and depositing rime fog.
- `51`, `53`, `55` — drizzle (light, moderate, dense).
- `56`, `57` — freezing drizzle.
- `61`, `63`, `65` — rain (slight, moderate, heavy).
- `66`, `67` — freezing rain.
- `71`, `73`, `75` — snowfall (slight, moderate, heavy).
- `77` — snow grains.
- `80`, `81`, `82` — rain showers (slight, moderate, violent).
- `85`, `86` — snow showers.
- `95` — thunderstorm.
- `96`, `99` — thunderstorm with slight/heavy hail.

## Interpretation

- State `current` as "temperature, feels like, humidity, wind, sky" in one
  line, translating `weather_code` into words.
- For `daily`, name the warmest and coldest days and the day with the
  highest precipitation probability; flag rain when that probability is
  above ~50%.
- Always mention the resolved city name from `location`.