#!/bin/bash
sed -i 's/^BIND=.*/BIND=0.0.0.0/' /opt/prodbreak/app.conf
/opt/prodbreak/restart-app.sh
