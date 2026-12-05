#!/bin/bash
if ! kubectl rollout status deployment/checkout-cached -n checkout --timeout=90s >/dev/null 2>&1; then
  echo "Rollout not finished."
  exit 1
fi
SERVER=$(curl -sI --max-time 3 http://localhost:30083 | tr -d '\r' | grep -i '^server:')
if [[ -z "$SERVER" || "$SERVER" == *"nginx/1.24"* ]]; then
  echo "Still serving the stale build: '$SERVER'"
  exit 1
fi
POLICY=$(kubectl get deployment checkout-cached -n checkout -o jsonpath='{.spec.template.spec.containers[0].imagePullPolicy}')
IMAGE=$(kubectl get deployment checkout-cached -n checkout -o jsonpath='{.spec.template.spec.containers[0].image}')
# Accept any durable fix: always pull, a digest pin, or a tag that is not a moving one.
if [[ "$POLICY" == "Always" || "$IMAGE" == *"@sha256:"* || ( "$IMAGE" != *":stable"* && "$IMAGE" != *":latest" && "$IMAGE" == *":"* ) ]]; then
  exit 0
fi
echo "Running the right build now, but a restart could still reuse a stale cache (image=$IMAGE, pullPolicy=$POLICY)."
exit 1
