#!/bin/bash
if grep -E '^ALLOW=.*(0\.0\.0\.0/0|\*)' /opt/prodbreak/app.conf >/dev/null; then
  echo "Don't allow the whole internet (0.0.0.0/0). Allow only the client that needs access."
  exit 1
fi
HOSTIP=$(hostname -I | awk '{print $1}')
RESP=$(curl -s --max-time 5 http://$HOSTIP:8080/)
if [[ "$RESP" == *"orders-api: 200 OK"* ]]; then exit 0; fi
echo "Expected 'orders-api: 200 OK' from http://$HOSTIP:8080/, got: '$RESP'"
exit 1
