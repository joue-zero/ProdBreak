#!/bin/bash
PB=/opt/prodbreak
api() { pgrep -f 'python3 /opt/prodbreak/report_api.py' | head -1; }
BEFORE=$(api)
[ -n "$BEFORE" ] || { echo "report-api is not running."; exit 1; }
[ "$(grep -c 200M $PB/bin/on-app03)" -ge 2 ] || { echo "app03 has no more memory to give. Keep the 200 MB limit and fix what uses it."; exit 1; }
OUT=$($PB/bin/run-customer-load 2>&1)
sleep 1
AFTER=$(api)
[ -n "$AFTER" ] && [ "$BEFORE" = "$AFTER" ] || { echo "We replayed the 02:00 load and report-api died again. Start it, then fix what kills it."; exit 1; }
[[ "$OUT" == *"1000000 customers, total balance 2499500000"* ]] || { echo "report-api survived, but the customer load is wrong: $OUT"; exit 1; }
curl -s --max-time 3 http://localhost:8080/ | grep -q '200 OK' || { echo "report-api does not answer."; exit 1; }
