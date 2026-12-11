#!/bin/bash
RESP=$(curl -s --max-time 5 http://localhost:8080/)
if [[ "$RESP" == *"orders-api: 200 OK"* ]]; then exit 0; fi
echo "Expected 'orders-api: 200 OK' through the proxy, got: '$(echo "$RESP" | head -c 120)'"
exit 1
