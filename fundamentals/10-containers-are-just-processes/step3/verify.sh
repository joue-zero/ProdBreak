#!/bin/bash
RESP=$(curl -s -m 4 http://10.200.0.2:8080/)
if [[ "$RESP" == *"orders-api: 200 OK (from inside the container)"* ]]; then exit 0; fi
echo "From the host, http://10.200.0.2:8080/ returned: '$RESP'"
exit 1
