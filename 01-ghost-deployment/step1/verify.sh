#!/bin/bash
# 10 requests, all must be v2: a Service that still includes v1 pods would fail with ~99.9% probability.
for i in $(seq 1 10); do
  RESP=$(curl -s --max-time 3 http://localhost:30081)
  if [[ "$RESP" != *"v2.0.0 (NEW)"* ]]; then
    echo "Request $i: expected v2.0.0 (NEW), got: '$RESP'"
    exit 1
  fi
done
exit 0
