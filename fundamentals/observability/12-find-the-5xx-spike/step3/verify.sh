#!/bin/bash
F=/opt/prodbreak/pool.conf
for ok in 10.0.1.11 10.0.1.12 10.0.1.14; do
  if ! grep -E "server $ok:3000;" $F | grep -qv down; then
    echo "The healthy instance $ok must stay in the pool and active."; exit 1
  fi
done
if grep -E "server 10.0.1.13:3000" $F | grep -qv down; then
  echo "10.0.1.13 is still active. Slice the log by upstream (\$8) to find which instance is failing."
  exit 1
fi
exit 0
