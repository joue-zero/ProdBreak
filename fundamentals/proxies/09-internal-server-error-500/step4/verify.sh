#!/bin/bash
RESP=$(curl -s --max-time 5 http://localhost:8080/orders/1)
if [[ "$RESP" == *"discount=5"* ]]; then exit 0; fi
echo "Expected the order with discount=5, got: '$RESP'"
exit 1
