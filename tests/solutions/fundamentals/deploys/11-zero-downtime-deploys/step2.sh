#!/bin/bash
sed -i 's|^python3 /opt/prodbreak/app.py|exec python3 /opt/prodbreak/app.py|' /opt/prodbreak/bin/run-app.sh
kill $(ss -ltnp 'sport = :9002' | grep -o 'pid=[0-9]*' | head -n1 | cut -d= -f2)
sleep 1
/opt/prodbreak/bin/deploy.sh v4 >/dev/null 2>&1
sleep 1
kill $(ss -ltnp 'sport = :9001' | grep -o 'pid=[0-9]*' | head -n1 | cut -d= -f2)
sleep 1
