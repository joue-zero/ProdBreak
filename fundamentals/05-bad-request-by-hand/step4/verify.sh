#!/bin/bash
START=$(date +%s)
OUT=$(timeout 4 bash /opt/prodbreak/post-client.sh 2>/dev/null)
if [[ "$OUT" == *"201 Created"* && "$OUT" == *"created: item=widget&qty=3"* ]]; then exit 0; fi
echo "Expected '201 Created' with the echoed body within 4s. Got: '$(echo "$OUT" | head -n 1)' after $(( $(date +%s) - START ))s"
exit 1
