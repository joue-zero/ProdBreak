#!/bin/bash
if ! ps -o user= -C python3 | grep -q pbapp; then
  echo "The app must keep running as the unprivileged user 'pbapp'."
  exit 1
fi
RESP=$(curl -s --max-time 5 -X POST http://localhost:8080/checkout)
if [[ "$RESP" == *"receipt-saved"* ]]; then exit 0; fi
echo "Expected 'receipt-saved' from POST /checkout, got: '$RESP'"
exit 1
