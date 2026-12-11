#!/bin/bash
sed -i 's/^KEEPALIVE_TIMEOUT=.*/KEEPALIVE_TIMEOUT=75/' /opt/prodbreak/app.conf
/opt/prodbreak/restart-app.sh
sleep 1
