#!/bin/bash
if ! kubectl rollout status deployment/checkout -n checkout --timeout=60s >/dev/null 2>&1; then
  echo "Rollout has not completed yet."
  exit 1
fi
PROBE=$(kubectl get deployment checkout -n checkout -o jsonpath='{.spec.template.spec.containers[0].readinessProbe.httpGet.path}')
if [ -z "$PROBE" ]; then
  echo "The readiness probe was removed. Fix the cause instead."
  exit 1
fi
for i in $(seq 1 10); do
  RESP=$(curl -s --max-time 3 http://localhost:30081)
  if [[ "$RESP" != *"v2.0.0 (NEW)"* ]]; then
    echo "Request $i: expected v2.0.0 (NEW), got: '$RESP'"
    exit 1
  fi
done
exit 0
