#!/usr/bin/env bash
# Load test of the Pandore instruments, one at a time, on the box itself.
#
#   run_all.sh [essaim] [phasma] [res]     (default: all three)
#   QUICK=1 run_all.sh                      busy phase only (30 s each)
#   STRESS=1 run_all.sh res                 same, with every core saturated by busy loops
#   MUTE=0 run_all.sh                       don't mute the Pandore output during the run
#
# Runs the newest ~/instruments/builds/<name>-linux-*/ (as pandore-launch does) from a scratch
# copy, so the build's config/ and state/ are never touched. Feeds every instrument the same
# test signal through a virtual source (audit_feed), plays to the real Pandore card (muted by
# default), drives the panel over WebSocket and samples /proc + pw-top. Stops any running
# instrument first (one at a time, as on stage), and puts the audio setup back on exit.
# Results: results/<date>_<time>/ (JSON per instrument, system.json, summary.md).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
INSTR="${PANDORE_INSTRUMENTS:-$HOME/instruments}"
OUT="${OUT:-$HERE/results/$(date +%F_%H%M)}"
mkdir -p "$OUT/run"
[ $# -gt 0 ] && LIST=("$@") || LIST=(essaim phasma res)

declare -A BIN=([essaim]=essaim [phasma]=phasma [res]=res_web)
declare -A PORT=([essaim]=7075 [phasma]=7070 [res]=7777)

python3 -c "import websockets, numpy" 2>/dev/null || { echo "needs python-websockets and python-numpy"; exit 1; }
SINK=$(pactl list short sinks | awk '$2 ~ /^alsa_output\.usb-Hephaestus_Labs_Pandore/ {print $2; exit}')
[ -n "$SINK" ] || { echo "Pandore audio card not found"; exit 1; }

# --- audio setup, undone on exit -------------------------------------------------------------
MUTED_BEFORE=$(pactl get-sink-mute "$SINK" | awk '{print $2}')
MOD=""; FEEDER=""
cleanup() {
    [ -n "$FEEDER" ] && kill -- "-$FEEDER" 2>/dev/null || true
    [ -n "$MOD" ] && pactl unload-module "$MOD" 2>/dev/null || true
    [ "$MUTED_BEFORE" = "no" ] && pactl set-sink-mute "$SINK" 0 || true
}
trap cleanup EXIT INT TERM

python3 -I "$HERE/gen_signal.py" "$OUT/signal.wav"
MOD=$(pactl load-module module-null-sink sink_name=audit_feed rate=48000 channels=2 \
      sink_properties=device.description=audit_feed)
setsid bash -c 'while :; do pw-play --target audit_feed "$1"; done' _ "$OUT/signal.wav" >/dev/null 2>&1 &
FEEDER=$!
[ "${MUTE:-1}" = 1 ] && pactl set-sink-mute "$SINK" 1

# --- system snapshot ---------------------------------------------------------------------------
running=$(pgrep -x 'phasma|essaim|res_web' -l | awk '{print $2}' | tr '\n' ' ' || true)
python3 - "$OUT/system.json" "$running" <<'EOF'
import json, os, platform, subprocess, sys
sh = lambda c: subprocess.run(c, shell=True, capture_output=True, text=True).stdout.strip()
json.dump({
  "cpu": sh("grep -m1 'model name' /proc/cpuinfo | cut -d: -f2").strip(),
  "cores": os.cpu_count(), "kernel": platform.release(),
  "mem_total_MB": int(sh("awk '/MemTotal/{print $2}' /proc/meminfo")) // 1024,
  "mem_available_MB": int(sh("awk '/MemAvailable/{print $2}' /proc/meminfo")) // 1024,
  "governor": sh("cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor"),
  "epp": sh("cat /sys/devices/system/cpu/cpu0/cpufreq/energy_performance_preference"),
  "pipewire": sh("pipewire --version | tail -1"),
  "clock": sh("pw-metadata -n settings 0 clock.quantum | grep -o \"value:'[0-9]*'\""),
  "rtprio_limit": sh("ulimit -r"),
  "instruments_running_before": sys.argv[2].split(),
  "other_audio_clients": sh("pw-top -b -n 2 | awk 'NR>1 && $1==\"R\" {print $NF}' | sort -u | tr '\\n' ' '"),
}, open(sys.argv[1], "w"), indent=1)
EOF
for b in phasma essaim res_web; do pkill -x "$b" 2>/dev/null && sleep 2 || true; done

# --- one instrument at a time --------------------------------------------------------------------
for name in "${LIST[@]}"; do
    src=$(ls -td "$INSTR/builds/$name"-linux-*/ 2>/dev/null | head -n 1)
    [ -n "$src" ] || { echo "no build for $name in $INSTR/builds"; continue; }
    dst="$OUT/run/$(basename "$src")"
    rm -rf "$dst"; cp -a "$src" "$dst"
    PULSE_SINK="$SINK" PULSE_SOURCE=audit_feed.monitor \
        python3 "$HERE/bench.py" "$name" "$dst" "${BIN[$name]}" "${PORT[$name]}" "$OUT/$name.json"
    cp "$dst/$name.bench.log" "$OUT/" 2>/dev/null || true
    sleep 3
done

python3 "$HERE/summarize.py" "$OUT" | tee "$OUT/summary.md"
rm -rf "$OUT/run" "$OUT/signal.wav"
[ -n "$running" ] && echo "Stopped before the run: $running — restart with: pandore-launch <name>"
echo "Results: $OUT"
