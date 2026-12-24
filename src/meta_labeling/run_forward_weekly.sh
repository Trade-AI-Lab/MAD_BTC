#!/bin/bash
# Weekly forward update, started by the systemd user timer mad-forward.timer (~/.config/systemd/user/).
# If the PC was off at the planned time, systemd runs it at the next start (Persistent=true); missed weeks are caught up by the fetch scripts.
# A stop on a download error (exit 2: HTTP 403/418/429 or network) writes data/forward_logs/STOPPED and blocks every later run
# until that file is deleted by hand, so a rate limit is never retried automatically.
ROOT=/home/disc/a.bertin/Documents/Git_2/MAD_BTC
LOGS=$ROOT/data/forward_logs; mkdir -p "$LOGS"
LOG=$LOGS/$(date +%Y-%m-%d_%H%M).log
if [ -e "$LOGS/STOPPED" ]; then echo "$(date -Is) skipped: $LOGS/STOPPED exists (see it, then delete it)" >> "$LOGS/runs.txt"; exit 0; fi
for i in $(seq 30); do getent hosts fapi.binance.com > /dev/null && break; sleep 10; done   # after a boot, wait up to 5 min for the network
cd "$ROOT/src/meta_labeling" && "$ROOT/.venv/bin/python" -W ignore update_forward.py > "$LOG" 2>&1
rc=$?
if [ $rc -eq 2 ]; then cp "$LOG" "$LOGS/STOPPED"; fi
echo "$(date -Is) exit $rc log $LOG" >> "$LOGS/runs.txt"
exit $rc
