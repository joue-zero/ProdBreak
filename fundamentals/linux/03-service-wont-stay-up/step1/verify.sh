#!/bin/bash
if grep -q $'\r' /opt/prodbreak/bin/start.sh; then
  echo "start.sh still contains carriage returns (\\r). Look at it with: cat -A /opt/prodbreak/bin/start.sh"
  exit 1
fi
for _ in $(seq 1 15); do
  RESP=$(curl -s --max-time 2 http://localhost:8080/)
  [[ "$RESP" == *"orders-api: 200 OK (v2)"* ]] && exit 0
  sleep 1
done
echo "Service still not answering. Last supervisor lines:"; tail -n 3 /opt/prodbreak/logs/supervisor.log
exit 1
