#!/bin/bash
OUT=$(bash /opt/prodbreak/client.sh 2>/dev/null)
if [[ "$OUT" == *"orders-api: 200 OK"* ]]; then exit 0; fi
echo "Expected 'orders-api: 200 OK' from the client, got: '$(echo "$OUT" | tr -d '\n' | head -c 110)'"
exit 1
