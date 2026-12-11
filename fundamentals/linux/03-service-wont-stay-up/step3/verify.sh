#!/bin/bash
for _ in $(seq 1 20); do
  (exec 3<>/dev/tcp/127.0.0.1/8080) 2>/dev/null && break
  sleep 1
done
OK=$(seq 100 | xargs -P100 -I{} curl -s -o /dev/null -m 5 -w "%{http_code}\n" http://localhost:8080/ | grep -c '^200$')
if [ "$OK" -ge 100 ]; then exit 0; fi
PID=$(pgrep -f /opt/prodbreak/app.py | head -n1)
echo "Only $OK of 100 concurrent requests succeeded within 5s."
echo "Process limit: $(grep 'open files' /proc/$PID/limits 2>/dev/null)"
exit 1
