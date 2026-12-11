#!/bin/bash
python3 - <<'PY'
p = "/opt/prodbreak/bin/deploy.sh"
s = open(p).read()
s = s.replace("sleep 0.5    # give it a moment to start", """for i in $(seq 1 60); do
  [ "$(curl -s -m 1 http://127.0.0.1:$NEW/health)" = "ok $VER" ] && break
  sleep 0.25
  if [ "$i" = 60 ]; then echo "deploy: $VER never became healthy on :$NEW, aborting (old version stays live)"; exit 1; fi
done""")
open(p, "w").write(s)
PY
