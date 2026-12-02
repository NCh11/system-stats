# system-stats reference

Run from the project root; args go as JSON in `TOOL_ARGS`, result prints
to stdout as JSON.

macOS / Linux (bash/zsh):

```bash
TOOL_ARGS='{"section":"load,mem,disk"}' python3 tools/system-stats/system-stats.py
```

Windows (PowerShell):

```powershell
$env:TOOL_ARGS='{"section":"load,mem,disk"}'; python tools\system-stats\system-stats.py
```

Windows (cmd):

```bat
set "TOOL_ARGS={"section":"load,mem,disk"}" && python tools\system-stats\system-stats.py
```

## Arguments

- `section` — a name or comma-separated list; default `load,mem,disk`.
- `top_n` — processes in `top`, 1..100, default 5.
- `mb` — megabytes hashed in `bench`, 1..1024, default 64.

## Sections

- `load` — macOS/Linux: load average (1/5/15 min) and CPU core count.
  Windows has no load average: reports current CPU usage (`cpu_usage_pct`)
  sampled over ~1 second plus `cpu_count`.
- `mem` — total / used / available RAM in bytes (macOS, Linux, Windows).
- `disk` — usage of the system root (`/` on macOS/Linux, `C:\` or the
  current drive root on Windows), including `used_pct`.
- `uptime` — system uptime.
- `top` — top processes by CPU (`top_n`); on Windows via PowerShell
  `Get-CimInstance`, elsewhere via `ps`.
- `ports` — listening TCP ports (`lsof` on macOS/Linux, `Get-NetTCPConnection`
  on Windows).
- `bench` — SHA-256 throughput benchmark (`mb`).
- `all` — all sections; explicit only, cannot be combined with others.

## Output and error format

- One requested section — its result prints unwrapped; several — an
  object keyed by section name.
- Invalid arguments — `{"error": "invalid arguments: ..."}`, exit 1.
- A failed collector — `"error"` inside its section's result, exit 0.
  Inspect the error. If the execution sandbox blocks system access,
  request permission through the environment's approval mechanism and
  rerun this same tool outside the sandbox. Never bypass a denied approval
  or collect metrics with alternative commands. If the approved run still
  fails, report the error; do not claim successful diagnostics.

## Interpretation

- Compare `loadavg_5m` with `cpu_count` (macOS/Linux). On Windows compare
  `cpu_usage_pct` with `cpu_count`.
- Flag RAM when available is below ~10% of total; flag disk when
  `used_pct` is above 90%.