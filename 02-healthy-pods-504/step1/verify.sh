#!/bin/bash
if ! kubectl rollout status deployment/payments-gateway -n payments --timeout=60s >/dev/null 2>&1; then
  echo "Gateway rollout not finished."
  exit 1
fi
RESP=$(curl -s --max-time 8 http://localhost:30091/report)
if [[ "$RESP" == *"report-generated: 200 OK"* ]]; then
  exit 0
fi
echo "Expected the report, got: '$RESP'"
exit 1
