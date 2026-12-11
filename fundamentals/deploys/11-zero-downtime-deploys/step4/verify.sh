#!/bin/bash
# an order that takes 3 seconds is in flight while the new version is deployed
curl -s -o /tmp/pb-slow.out -m 10 -w "%{http_code}" http://localhost:8080/slow > /tmp/pb-slow.code 2>/dev/null &
SP=$!
sleep 0.4
/opt/prodbreak/bin/deploy.sh v3 > /tmp/pb-deploy.out 2>&1
RC=$?
wait $SP
CODE=$(cat /tmp/pb-slow.code)
if [ "$RC" -ne 0 ]; then echo "deploy.sh failed:"; tail -n 5 /tmp/pb-deploy.out; exit 1; fi
if [ "$CODE" != "200" ]; then
  echo "The order that was in flight during the deploy did NOT complete (HTTP '$CODE'). It was dropped."
  exit 1
fi
RESP=$(curl -s -m 3 http://localhost:8080/)
[[ "$RESP" == *"orders-api: v3"* ]] || { echo "After the deploy, expected v3 but got: '$RESP'"; exit 1; }
exit 0
