#!/bin/bash
sed -i 's/^DB_PORT=.*/DB_PORT=5433/' /opt/prodbreak/app.conf
/opt/prodbreak/restart-app.sh
