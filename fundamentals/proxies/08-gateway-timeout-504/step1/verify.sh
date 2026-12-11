#!/bin/bash
RESP=$(curl -s --max-time 12 http://localhost:8080/report)
if [[ "$RESP" == *"report-generated: 200 OK"* ]]; then exit 0; fi
echo "Expected the report through the proxy, got: '$(echo "$RESP" | head -c 100)'"
exit 1
