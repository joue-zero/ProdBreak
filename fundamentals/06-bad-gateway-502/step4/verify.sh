#!/bin/bash
# warm-up request: the gateway may still hold a connection to a process that no longer exists
curl -s -o /dev/null --max-time 5 http://localhost:8080/
sleep 1
for i in 1 2 3; do
  code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 http://localhost:8080/)
  if [ "$code" != "200" ]; then
    echo "Request $i (after a 3s pause) returned $code, expected 200. Why does the first request after a quiet period fail?"
    exit 1
  fi
  sleep 3
done
exit 0
