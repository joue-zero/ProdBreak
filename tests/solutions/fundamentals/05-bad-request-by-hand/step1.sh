#!/bin/bash
sed -i 's#GET /orders HTTP/1.1\\r\\n#GET /orders HTTP/1.1\\r\\nHost: orders.local\\r\\n#' /opt/prodbreak/legacy-client.sh
