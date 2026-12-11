#!/bin/bash
cd /opt/prodbreak
bin/c4.sh restart >/dev/null 2>&1
bin/c4.sh exec 'echo order-9001 >> /data/orders.txt' >/dev/null 2>&1
bin/c4.sh restart >/dev/null 2>&1
OUT=$(bin/c4.sh exec 'cat /data/orders.txt' 2>&1)
if [[ "$OUT" == *"order-9001"* ]]; then exit 0; fi
echo "After restart, /data/orders.txt contained: '$OUT'"
echo "Where did the file live, and what happens to that location when the container restarts?"
exit 1
