#!/bin/bash
if ! pgrep -f /opt/prodbreak/db.py >/dev/null || ! pgrep -f /opt/prodbreak/app.py >/dev/null; then
  echo "Don't restart or kill the app or the database: find and remove what is blocking them."
  exit 1
fi
RESP=$(curl -s --max-time 8 http://localhost:8080/orders)
if [[ "$RESP" == *"orders: 3 rows"* ]]; then exit 0; fi
echo "Expected 'orders: 3 rows' through the proxy, got: '$(echo "$RESP" | head -c 100)'"
exit 1
