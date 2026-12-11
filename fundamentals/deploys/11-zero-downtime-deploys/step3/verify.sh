#!/bin/bash
( while true; do curl -s -o /dev/null -m 2 -w "%{http_code}\n" http://localhost:8080/; sleep 0.1; done ) > /tmp/pb-loop.out 2>/dev/null &
LP=$!
sleep 0.6
/opt/prodbreak/bin/deploy.sh v3 > /tmp/pb-deploy.out 2>&1
RC=$?
sleep 1
kill $LP 2>/dev/null; wait $LP 2>/dev/null
TOTAL=$(grep -c . /tmp/pb-loop.out)
BAD=$(grep -vc '^200$' /tmp/pb-loop.out)
if [ "$RC" -ne 0 ]; then echo "deploy.sh failed:"; tail -n 4 /tmp/pb-deploy.out; exit 1; fi
if [ "$BAD" -gt 0 ]; then
  echo "$BAD of $TOTAL requests failed during the deploy (status codes seen: $(sort /tmp/pb-loop.out | uniq -c | tr '\n' ' '))"
  exit 1
fi
RESP=$(curl -s -m 3 http://localhost:8080/)
[[ "$RESP" == *"orders-api: v3"* ]] || { echo "After the deploy, expected v3 but got: '$RESP'"; exit 1; }
exit 0
