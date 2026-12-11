#!/bin/bash
edge=$(grep -oE 'proxy_read_timeout [0-9]+' /opt/prodbreak/edge.conf | awk '{print $2}')
gw=$(grep -oE 'proxy_read_timeout [0-9]+' /opt/prodbreak/gateway.conf | awk '{print $2}')
if [ -n "$edge" ] && [ -n "$gw" ] && [ "$gw" -gt "$edge" ]; then
  echo "The inner timeout (${gw}s) must not exceed the edge timeout (${edge}s): timeouts must increase outward."
  exit 1
fi
RESP=$(curl -s --max-time 15 http://localhost:8080/export)
if [[ "$RESP" == *"export-ready"* ]]; then exit 0; fi
echo "Expected 'export-ready' through the edge, got: '$(echo "$RESP" | head -c 100)'"
exit 1
