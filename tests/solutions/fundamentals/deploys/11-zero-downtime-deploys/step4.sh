#!/bin/bash
python3 - <<'PY'
p = "/opt/prodbreak/bin/deploy.sh"
s = open(p).read()
s = s.replace("""nginx -c $PB/nginx.conf -s stop
sleep 0.5
nginx -c $PB/nginx.conf""", "nginx -c $PB/nginx.conf -s reload")
open(p, "w").write(s)
PY
