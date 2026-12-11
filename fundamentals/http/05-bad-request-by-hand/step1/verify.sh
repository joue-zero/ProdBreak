#!/bin/bash
OUT=$(bash /opt/prodbreak/legacy-client.sh 2>/dev/null)
if [[ "$OUT" == *"200 OK"* && "$OUT" == *"orders-api: 200 OK"* ]]; then exit 0; fi
echo "The client script should get a 200 with the orders body. It got: '$(echo "$OUT" | head -n 1)'"
exit 1
