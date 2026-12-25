#!/usr/bin/env bash
# Bounded, resumable-by-rerun Apple Silicon soak runner.
# It never downloads model weights and never changes persistent power settings.
set -euo pipefail

MAX_HOURS=6
PAUSE_SECONDS=120
MIN_FREE_GB=40
STOP_FILE=".stop-apple-soak"
CONFIGS=(
  "benchmarks/quantisation-apple-completion.yaml"
  "benchmarks/context-length-apple-completion.yaml"
)

usage() {
  cat <<'EOF'
Usage: scripts/run_apple_soak.sh [options] [config.yaml ...]

Options:
  --hours N          Maximum wall-clock duration (default: 6; use 12/24 only
                     after reviewing a successful shorter soak)
  --pause-seconds N  Cooldown between complete cycles (default: 120)
  --min-free-gb N    Stop if free disk falls below this threshold (default: 40)
  --stop-file PATH   Stop cleanly when this file exists (default: .stop-apple-soak)
  -h, --help         Show this help

With no config arguments, runs the existing 30-run Apple quantisation and
context completion configs. Pass benchmarks/apple-capacity-qwen3-32b.yaml
only after its pinned model artefacts have been prepared and a first run
has been reviewed.

Stop with Ctrl-C or: touch .stop-apple-soak

Requirements: macOS, AC power, uv environment installed, MLX available,
and all model artefacts already prepared. No model download is performed.
EOF
}

while (($#)); do
  case "$1" in
    --hours) MAX_HOURS="$2"; shift 2 ;;
    --pause-seconds) PAUSE_SECONDS="$2"; shift 2 ;;
    --min-free-gb) MIN_FREE_GB="$2"; shift 2 ;;
    --stop-file) STOP_FILE="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    --*) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
    *) CONFIGS=("$@"); break ;;
  esac
done

[[ "$MAX_HOURS" =~ ^[1-9][0-9]*$ ]] || { echo "--hours must be a positive integer" >&2; exit 2; }
[[ "$PAUSE_SECONDS" =~ ^[0-9]+$ ]] || { echo "--pause-seconds must be a non-negative integer" >&2; exit 2; }
[[ "$MIN_FREE_GB" =~ ^[1-9][0-9]*$ ]] || { echo "--min-free-gb must be a positive integer" >&2; exit 2; }
((${#CONFIGS[@]} > 0)) || { echo "At least one config is required" >&2; exit 2; }

if [[ "$(uname -s)" != "Darwin" || "$(uname -m)" != "arm64" ]]; then
  echo "This soak runner requires macOS on Apple Silicon (arm64)." >&2
  exit 2
fi
command -v uv >/dev/null 2>&1 || { echo "uv is required." >&2; exit 2; }
for config in "${CONFIGS[@]}"; do
  [[ -f "$config" ]] || { echo "Config not found: $config" >&2; exit 2; }
done

power_state="$(pmset -g batt 2>/dev/null || true)"
grep -q "AC Power" <<<"$power_state" || {
  echo "Connect the Mac to AC power before starting:" >&2
  echo "$power_state" >&2
  exit 2
}

free_kb="$(df -Pk . | awk 'NR==2 {print $4}')"
free_gb=$((free_kb / 1024 / 1024))
((free_gb >= MIN_FREE_GB)) || {
  echo "Only ${free_gb} GB free; minimum is ${MIN_FREE_GB} GB." >&2
  exit 2
}

stamp="$(date -u +%Y%m%dT%H%M%SZ)"
log_dir="logs/apple-soak"
mkdir -p "$log_dir"
log_file="$log_dir/$stamp.log"
start_epoch="$(date +%s)"
deadline=$((start_epoch + MAX_HOURS * 3600))
cycle=0
caffeinate_pid=""

cleanup() {
  if [[ -n "$caffeinate_pid" ]]; then kill "$caffeinate_pid" 2>/dev/null || true; fi
}
trap cleanup EXIT INT TERM

if command -v caffeinate >/dev/null 2>&1; then
  caffeinate -dims &
  caffeinate_pid=$!
fi

log() {
  printf '[%s] %s\n' "$(date -u +%FT%TZ)" "$*" | tee -a "$log_file"
}

check_stop_conditions() {
  [[ -e "$STOP_FILE" ]] && { log "Stop file detected: $STOP_FILE"; return 1; }

  local current_power free_now_kb free_now_gb
  current_power="$(pmset -g batt 2>/dev/null || true)"
  if ! grep -q "AC Power" <<<"$current_power"; then
    log "AC power lost; stopping."
    return 1
  fi

  free_now_kb="$(df -Pk . | awk 'NR==2 {print $4}')"
  free_now_gb=$((free_now_kb / 1024 / 1024))
  if ((free_now_gb < MIN_FREE_GB)); then
    log "Free disk is ${free_now_gb} GB, below ${MIN_FREE_GB} GB; stopping."
    return 1
  fi

  if command -v memory_pressure >/dev/null 2>&1; then
    local pressure_report free_pct
    pressure_report="$(memory_pressure -Q 2>&1 || true)"
    printf '%s\n' "$pressure_report" | tee -a "$log_file"
    free_pct="$(awk -F': ' '/System-wide memory free percentage:/ {gsub(/%/, "", $2); print $2; exit}' <<<"$pressure_report")"
    if [[ "$free_pct" =~ ^[0-9]+$ ]] && ((free_pct < 12)); then
      log "System-wide free-memory indicator is ${free_pct}%; below the 12% safety threshold. Stopping."
      return 1
    fi
  fi
  if command -v pmset >/dev/null 2>&1; then
    pmset -g therm 2>&1 | tee -a "$log_file" || true
  fi
  return 0
}

log "Starting bounded Apple Silicon soak: max_hours=$MAX_HOURS pause_seconds=$PAUSE_SECONDS min_free_gb=$MIN_FREE_GB"
log "Host: $(uname -a)"
log "Configs: ${CONFIGS[*]}"
log "Results are append-only; this script does not download weights."

uv run inference-bench doctor --backend mlx 2>&1 | tee -a "$log_file"

while (( $(date +%s) < deadline )); do
  check_stop_conditions || break
  cycle=$((cycle + 1))
  log "Starting cycle $cycle"

  for config in "${CONFIGS[@]}"; do
    check_stop_conditions || break 2
    log "Running $config"
    uv run inference-bench run --config "$config" 2>&1 | tee -a "$log_file"
    log "Completed $config"
  done

  log "Generating report after cycle $cycle"
  uv run inference-bench report 2>&1 | tee -a "$log_file"

  remaining=$((deadline - $(date +%s)))
  ((remaining > 0)) || break
  sleep_for=$PAUSE_SECONDS
  ((sleep_for <= remaining)) || sleep_for=$remaining
  log "Cycle $cycle complete; cooldown ${sleep_for}s"
  sleep "$sleep_for"
done

log "Soak stopped after $cycle completed cycles."
uv run inference-bench report 2>&1 | tee -a "$log_file"
log "Final report generated. Review $log_file and reports/benchmark_report.md."
