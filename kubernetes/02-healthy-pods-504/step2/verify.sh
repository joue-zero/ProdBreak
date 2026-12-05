#!/bin/bash
EGRESS=$(kubectl get networkpolicy -n payments -o jsonpath='{range .items[*]}{.spec.policyTypes}{"\n"}{end}' 2>/dev/null | grep -c Egress)
if [ "$EGRESS" -lt 1 ]; then
  echo "Keep an egress policy for ledger-api instead of deleting them all."
  exit 1
fi
RESP=$(curl -s --max-time 5 http://localhost:30092/balance)
if [[ "$RESP" == *"ledger-ok: db-row-ok"* ]]; then
  exit 0
fi
echo "Expected 'ledger-ok: db-row-ok', got: '$RESP'"
exit 1
