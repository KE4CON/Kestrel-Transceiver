#!/usr/bin/env bash
# stage-a-monitor.sh — log temperature and throttling during the 24-hour gate run.
#
# The CM5 bundle shipped with a PASSIVE cooler. Twenty-four hours of sustained
# floating-point load is exactly the condition that makes a passive cooler
# throttle, and a throttled processor produces jitter numbers that describe
# the cooler, not the architecture. This log is how you tell the difference.
#
# Run it in a second terminal, at the same time as the gate:
#   ./stage-a-monitor.sh thermal-24h.csv
#
# Stop it with Ctrl+C when the gate finishes.

set -u
OUT="${1:-thermal.csv}"
INTERVAL="${2:-30}"

if ! command -v vcgencmd >/dev/null 2>&1; then
    echo "vcgencmd not found. Install it with:"
    echo "  sudo apt install -y libraspberrypi-bin"
    exit 1
fi

echo "timestamp,uptime_s,temp_c,throttled_hex,arm_hz" > "$OUT"
echo "logging every ${INTERVAL}s to ${OUT} — press Ctrl+C to stop"

while true; do
    ts=$(date -Is)
    up=$(cut -d' ' -f1 /proc/uptime)
    temp=$(vcgencmd measure_temp | sed "s/temp=//; s/'C//")
    thr=$(vcgencmd get_throttled | sed 's/throttled=//')
    hz=$(vcgencmd measure_clock arm | cut -d'=' -f2)
    echo "${ts},${up},${temp},${thr},${hz}" >> "$OUT"

    # Shout immediately if throttling ever engages — do not wait 24 hours
    # to discover the result is worthless.
    if [ "$thr" != "0x0" ]; then
        echo "!! THROTTLING DETECTED at ${ts}: ${thr} (temp ${temp} C)"
        echo "!! The gate result will describe the cooler, not the architecture."
        echo "!! See 'If it throttles' in the Stage A instructions."
    fi
    sleep "$INTERVAL"
done
