#!/bin/bash
HOSTIP=$(hostname -I | awk '{print $1}')
RESP=$(curl -s --max-time 3 http://$HOSTIP:8080/)
if [[ "$RESP" == *"orders-api: 200 OK"* ]]; then exit 0; fi
echo "Expected 'orders-api: 200 OK' from http://$HOSTIP:8080/ within 3s, got: '$RESP'"
exit 1
