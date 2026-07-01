#!/usr/bin/env sh
# Launch the pi-garden autonomous exploration agent — non-interactive, cron-ready.
#
# Layout (run.sh lives in harness/, operates on the project root):
#   harness/  — this script + AGENT_PROMPT.md, draw.py, converge.py, deck.md,
#               .constraints.active, .ledger.md   (operator-owned)
#   log/      — run.log (+ rotated .1 .2 ...) and launchd.log
#   garden/   — the agent's creations (see AGENT_PROMPT.md)
#
# What this does, in order:
#   1. converge.py checks for local-optimum collapse; if detected, forces a redraw
#   2. draw.py pulls 3 fresh constraints if none are active
#   3. pi runs in print mode (--mode json streams every tool call to the log)
#   4. `timeout` enforces a hard wall-clock budget the agent cannot extend
#
# Usage:
#   harness/run.sh                          # 1h budget, append to log/run.log
#   PI_GARDEN_BUDGET=1800 harness/run.sh    # 30min
#   harness/run.sh --thinking high          # extra pi flags pass through
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"      # project root, regardless of caller cwd
HARNESS="$ROOT/harness"
LOG="${PI_GARDEN_LOG:-$ROOT/log/run.log}"
prompt="$HARNESS/AGENT_PROMPT.md"
ACTIVE="$HARNESS/.constraints.active"

[ -f "$prompt" ] || { echo "missing $prompt" >&2; exit 1; }
mkdir -p "$(dirname "$LOG")"

BUDGET="${PI_GARDEN_BUDGET:-3600}"          # seconds; OS-enforced via timeout

# Rotate run.log if it has grown past MAX bytes. Keeps KEEP generations as
# run.log.1, run.log.2, ... so monitor.py always tails the live file and no
# history is lost — just shelved. Runs once per invocation, before pi starts.
# Default 100MB: hourly 1h runs produce ~50-100MB of JSON each, so this rotates
# roughly every 1-2 runs and keeps ~a week of history.
MAX_BYTES="${PI_GARDEN_LOG_MAX:-104857600}"   # 100 MiB; override e.g. 52428800 for 50MiB
KEEP="${PI_GARDEN_LOG_KEEP:-5}"
if [ -f "$LOG" ] && [ "$(wc -c < "$LOG" | tr -d ' ')" -gt "$MAX_BYTES" ]; then
  # Shift the chain: .4 -> .5 (dropped), .3 -> .4, ... .1 -> .2, run.log -> .1.
  i=$((KEEP))
  while [ "$i" -gt 1 ]; do
    prev=$((i - 1))
    [ -f "$LOG.$prev" ] && mv "$LOG.$prev" "$LOG.$i"
    i=$((i - 1))
  done
  mv "$LOG" "$LOG.1"
  echo "=== log rotated at $(date -u +%FT%TZ) (>${MAX_BYTES} bytes); kept $KEEP generations ===" | tee "$LOG"
fi

# Collapse detection (Option D): if the last commits share a fingerprint,
# abandon the stale draw so a fresh one gets pulled below.
if [ -f "$ACTIVE" ] && ! python3 "$HARNESS/converge.py" >/dev/null 2>&1; then
  echo "collapse detected — clearing stale draw for a fresh restart" | tee -a "$LOG"
  rm -f "$ACTIVE"
fi

# External randomizer (Option B): fresh draw if none active, OR on a random
# coin flip even when convergence is fine — non-agent noise that breaks the
# drift to a local novelty optimum without waiting for a full collapse.
# PI_GARDEN_REDRAW_P sets the re-draw probability per run (0 disables).
REDRAW_P="${PI_GARDEN_REDRAW_P:-0.15}"
if [ -f "$ACTIVE" ]; then
  if awk -v p="$REDRAW_P" 'BEGIN{srand(); exit !(rand()<p)}'; then
    echo "random redraw (p=$REDRAW_P) — reshuffling despite healthy convergence" | tee -a "$LOG"
    python3 "$HARNESS/draw.py"
  fi
else
  python3 "$HARNESS/draw.py"
fi

echo "=== run $(date -u +%FT%TZ) budget=${BUDGET}s ===" | tee -a "$LOG"

# -p              non-interactive: process the prompt, run the full agent loop, exit
# --mode json     stream EVERY event (tool calls, results, reasoning) to the log
#                 — text mode would discard all intermediate work
# timeout         SIGTERM at budget — the one stop condition the agent can't game
# cwd = project root so the agent sees README.md + garden/ and can git from root
# AGENT_PROMPT.md is passed as the USER PROMPT (not --system-prompt): pi's built-in
# system prompt enumerates the available tools/skills, and replacing it would
# blind the agent to its own toolset. The file already tells the agent to read
# harness/.constraints.active first and put new files in garden/.
cd "$ROOT"
timeout "$BUDGET" pi -p --mode json "$@" "$(cat "$prompt")" \
  >> "$LOG" 2>&1 || {
    code=$?
    # 124 = timeout fired (expected on long explorations); anything else is real.
    [ "$code" = 124 ] && echo "=== budget reached, run stopped at $(date -u +%FT%TZ) ===" | tee -a "$LOG" \
                       || echo "=== pi exited $code at $(date -u +%FT%TZ) ===" | tee -a "$LOG"
  }

echo "--- next: python3 harness/converge.py to check for collapse before the next run ---"
