#!/bin/bash
RESP=$(curl -s --max-time 5 http://localhost:8080/pay)
if [[ "$RESP" == *"payment-ok"* ]]; then exit 0; fi
echo "Expected 'payment-ok' from /pay, got: '$RESP'"
exit 1
