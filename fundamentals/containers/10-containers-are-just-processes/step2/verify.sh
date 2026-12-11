#!/bin/bash
OUT=$(/opt/prodbreak/bin/run-c2.sh 2>&1)
if [ "$OUT" = "orders-api: 200 OK" ]; then exit 0; fi
echo "run-c2.sh printed: '$OUT'"
exit 1
