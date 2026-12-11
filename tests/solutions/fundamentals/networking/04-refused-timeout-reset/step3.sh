#!/bin/bash
HOSTIP=$(hostname -I | awk '{print $1}')
sed -i "s#^ALLOW=.*#ALLOW=127.0.0.1/32,$HOSTIP/32#" /opt/prodbreak/app.conf
/opt/prodbreak/restart-app.sh
