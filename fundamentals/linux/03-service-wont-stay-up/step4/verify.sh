#!/bin/bash
USED=$(df --output=pcent /opt/prodbreak/data | tail -n1 | tr -dc '0-9')
if [ -z "$USED" ] || [ "$USED" -ge 50 ]; then
  echo "The data volume is still ${USED}% used. Who is holding the deleted file? (lsof +L1)"
  exit 1
fi
if ! pgrep -f /opt/prodbreak/app.py >/dev/null; then echo "The orders service is not running."; exit 1; fi
RESP=$(curl -s --max-time 5 http://localhost:8080/)
if [[ "$RESP" == *"orders-api: 200 OK (v2)"* ]]; then exit 0; fi
echo "Expected 'orders-api: 200 OK (v2)', got: '$RESP'"
exit 1
