#!/bin/bash
COOKIE=$(python3 -c "print('a'*3000)")
OUT=$(curl -s --max-time 5 -H "Cookie: session=$COOKIE" http://localhost:8080/)
if [[ "$OUT" == *"orders-api: 200 OK"* ]]; then exit 0; fi
echo "A request with a ~3000-byte cookie should return 'orders-api: 200 OK'. Got: '$(echo "$OUT" | tr -d '\n' | head -c 100)'"
exit 1
