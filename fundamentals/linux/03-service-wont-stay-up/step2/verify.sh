#!/bin/bash
for _ in $(seq 1 20); do
  RESP=$(curl -s --max-time 2 http://localhost:8080/)
  [[ "$RESP" == *"orders-api: 200 OK (v2)"* ]] && exit 0
  sleep 1
done
echo "localhost:8080 still returns: '$RESP'"
echo "Who owns the port?"; ss -ltnp 'sport = :8080' | tail -n +2
exit 1
