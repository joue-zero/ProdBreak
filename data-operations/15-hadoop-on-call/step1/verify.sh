#!/bin/bash
ID=$(cat /tmp/pb-risk.id 2>/dev/null)
ST=$(yarn application -status "$ID" 2>/dev/null)
STATE=$(echo "$ST" | awk -F' : ' '/\tState :/ {print $2}')
FINAL=$(echo "$ST" | awk -F' : ' '/\tFinal-State :/ {print $2}')
case "$STATE/$FINAL" in
  FINISHED/SUCCEEDED) ;;
  RUNNING/*) echo "daily_risk is RUNNING now. Good. Wait a few seconds for it to finish, then click Check again."; exit 1 ;;
  KILLED/*) echo "The user's own job $ID was killed. It was the victim. Restart the scenario and find who holds the queue."; exit 1 ;;
  *) echo "daily_risk ($ID) is still ${STATE:-unknown}. What is it waiting for?"; exit 1 ;;
esac
[ -s /opt/prodbreak/out/daily_risk.txt ] || { echo "The job ended but wrote no result."; exit 1; }
