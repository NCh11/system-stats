# AGENTS.md

## System diagnostics

Machine state (CPU, memory, disk, uptime, processes, ports, benchmark) is
collected only via the `system-stats` skill. Never gather these metrics
with ad-hoc shell commands; read-only: never kill processes or change
system settings.

## Weather

Weather and forecasts are collected only via the `weather` skill. The
location comes solely from the city named in the chat; there is no
IP-based lookup. Never fetch weather with ad-hoc network commands.
