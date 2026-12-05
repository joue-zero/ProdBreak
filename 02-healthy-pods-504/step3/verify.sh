#!/bin/bash
if ! kubectl rollout status deployment/crypto-hasher -n payments --timeout=90s >/dev/null 2>&1; then
  echo "crypto-hasher rollout not finished."
  exit 1
fi
# Must answer well inside the gateway's 2s timeout, so raising that timeout will not pass.
RESP=$(curl -s --max-time 1.5 http://localhost:30093/hash)
if [[ "$RESP" == *"hash-complete:"* ]]; then
  exit 0
fi
echo "Too slow or unexpected response: '$RESP'"
exit 1
