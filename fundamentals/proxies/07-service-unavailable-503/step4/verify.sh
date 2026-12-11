#!/bin/bash
if ! grep -q 'limit_req ' /opt/prodbreak/nginx.conf; then
  echo "Keep rate limiting in place (tune it, don't delete it)."
  exit 1
fi
sleep 1
OUT=$(seq 20 | xargs -P 20 -I{} curl -s -o /dev/null -w '%{http_code}\n' --max-time 10 http://localhost:8080/)
C503=$(echo "$OUT" | grep -c '^503$')
C200=$(echo "$OUT" | grep -c '^200$')
if [ "$C503" -gt 0 ] || [ "$C200" -lt 18 ]; then
  echo "Burst of 20 gave: $(echo "$OUT" | sort | uniq -c | tr '\n' ' ')(need no 503s and at least 18 x 200)"
  exit 1
fi
exit 0
