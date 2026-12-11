#!/bin/bash
/opt/prodbreak/bin/deploy.sh v9 > /tmp/pb-deploy.out 2>&1
RC=$?
sleep 1
if [ "$RC" -ne 0 ]; then echo "deploy.sh failed:"; tail -n 4 /tmp/pb-deploy.out; exit 1; fi
RESP=$(curl -s -m 3 http://localhost:8080/)
[[ "$RESP" == *"orders-api: v9"* ]] || { echo "After the deploy, expected v9 but got: '$RESP'"; exit 1; }
N=$(pgrep -fc /opt/prodbreak/app.py)
if [ "$N" -ne 1 ]; then
  echo "The deploy worked, but $N copies of the app are running (expected 1). Leftovers:"
  ps -eo pid,ppid,args | grep '[/]opt/prodbreak/app.py'
  echo "Stop the leftover(s) by PID, and make sure your fix prevents the next deploy from leaking."
  exit 1
fi
exit 0
