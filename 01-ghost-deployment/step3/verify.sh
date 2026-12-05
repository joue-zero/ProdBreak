#!/bin/bash
if ! kubectl rollout status deployment/edge-router -n checkout --timeout=60s >/dev/null 2>&1; then
  echo "edge-router rollout not finished."
  exit 1
fi
SEL=$(kubectl get svc checkout-gateway -n checkout -o jsonpath='{.spec.selector.app}')
if [ "$SEL" != "edge-router" ]; then
  echo "Traffic must keep flowing through the edge-router (gateway selector is '$SEL')."
  exit 1
fi
for i in $(seq 1 10); do
  RESP=$(curl -s --max-time 3 http://localhost:30082)
  if [[ "$RESP" != *"v2.0.0 (CANARY)"* ]]; then
    echo "Request $i: expected v2.0.0 (CANARY), got: '$RESP'"
    exit 1
  fi
done
exit 0
