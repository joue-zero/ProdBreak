#!/bin/bash
if ! grep -q '^BIND=127.0.0.1' /opt/prodbreak/app.conf; then
  echo "Keep the service bound to 127.0.0.1: the problem is the name, not the service."
  exit 1
fi
RESP=$(curl -s --max-time 5 http://orders.internal:8080/)
if [[ "$RESP" == *"orders-api: 200 OK"* ]]; then exit 0; fi
echo "orders.internal resolves to: $(getent hosts orders.internal | awk '{print $1}'). Expected 'orders-api: 200 OK', got: '$RESP'"
exit 1
