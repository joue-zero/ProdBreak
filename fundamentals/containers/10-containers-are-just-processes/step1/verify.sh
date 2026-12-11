#!/bin/bash
/opt/prodbreak/bin/run-c1.sh >/dev/null 2>&1
sleep 1
OUT=$(/opt/prodbreak/bin/stop-c1.sh 2>&1); RC=$?
if [ $RC -ne 0 ]; then echo "$OUT"; exit 1; fi
SECS=$(echo "$OUT" | grep -o 'in [0-9.]*s' | grep -o '[0-9.]*')
if ! grep -q "orders-worker: clean exit" /opt/prodbreak/logs/c1.log; then echo "The worker stopped but never logged 'orders-worker: clean exit' (no clean-up ran)."; exit 1; fi
if awk -v s="$SECS" 'BEGIN{exit !(s+0 > 3)}'; then echo "Stopped, but took ${SECS}s (must be under 3s)."; exit 1; fi
exit 0
