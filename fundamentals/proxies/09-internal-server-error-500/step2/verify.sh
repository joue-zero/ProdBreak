#!/bin/bash
RESP=$(curl -s --max-time 5 http://localhost:8080/orders)
if [[ "$RESP" == *"orders: 3 rows"* ]]; then exit 0; fi
echo "Expected 'orders: 3 rows', got: '$RESP'"
exit 1
