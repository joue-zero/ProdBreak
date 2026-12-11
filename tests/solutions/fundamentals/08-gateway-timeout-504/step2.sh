#!/bin/bash
sed -i 's/^WORKERS=.*/WORKERS=8/' /opt/prodbreak/app.conf
/opt/prodbreak/restart-app.sh
sleep 1
