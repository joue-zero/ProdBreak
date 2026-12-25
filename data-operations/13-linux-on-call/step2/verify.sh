#!/bin/bash
PID=$(cat /tmp/pb-gateway.pid 2>/dev/null)
if ! grep -qa gateway.py "/proc/$PID/cmdline" 2>/dev/null; then
  echo "The gateway was restarted (original PID $PID is gone), so 40 analysts lost their sessions. Restart the scenario and free the space while it runs."; exit 1
fi
RESP=$(curl -s --max-time 3 http://localhost:8080/)
[[ "$RESP" == *"200 OK"* ]] || { echo "Queries still fail: '$RESP'"; exit 1; }
sleep 7
USE=$(df --output=pcent /opt/prodbreak/data | tail -1 | tr -dc 0-9)
[ "$USE" -lt 80 ] || { echo "The volume is still ${USE}% full."; exit 1; }
if grep -qiE '^\s*LOG_LEVEL=DEBUG' /opt/prodbreak/gateway.conf; then
  echo "Space is free for now (${USE}% used), but it is filling up again. Why is this program writing so much?"; exit 1
fi
exit 0
