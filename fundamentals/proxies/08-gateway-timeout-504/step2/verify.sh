#!/bin/bash
if ! pgrep -f nightly-export.sh >/dev/null; then
  echo "The nightly export job must keep running; the fix is on the app side."
  exit 1
fi
for i in 1 2 3 4 5 6; do
  OUT=$(curl -s -o /dev/null -w '%{http_code} %{time_total}' --max-time 6 http://localhost:8080/)
  CODE=${OUT%% *}; T=${OUT##* }
  if [ "$CODE" != "200" ] || awk "BEGIN{exit !($T > 1.5)}"; then
    echo "Request $i to the fast endpoint: HTTP $CODE in ${T}s (need 200 in under 1.5s while the batch job runs)."
    exit 1
  fi
  sleep 0.4
done
exit 0
