#!/bin/bash
python3 - <<'PY'
p = "/opt/prodbreak/bin/deploy.sh"
s = open(p).read()
s = s.replace('  kill -9 "$OLDPID" 2>/dev/null', """  kill -TERM "$OLDPID" 2>/dev/null
  for i in $(seq 1 100); do kill -0 "$OLDPID" 2>/dev/null || break; sleep 0.2; done
  if kill -0 "$OLDPID" 2>/dev/null; then echo "deploy: old version still running after 20s, SIGKILL"; kill -KILL "$OLDPID"; fi""")
open(p, "w").write(s)
PY
