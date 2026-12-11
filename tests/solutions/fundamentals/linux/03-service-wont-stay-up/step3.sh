#!/bin/bash
sed -i 's/^ulimit -n .*/ulimit -n 4096/' /opt/prodbreak/bin/start.sh
pkill -f /opt/prodbreak/app.py
sleep 3
