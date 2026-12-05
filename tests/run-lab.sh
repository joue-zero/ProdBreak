#!/bin/bash
# Replay a lab the way Killercoda does and prove it is solvable:
#   for each step: run background.sh -> incident must be loaded -> verify.sh must FAIL
#                  -> apply the reference solution -> verify.sh must PASS
#
# Run it on any disposable cluster, e.g. the free Killercoda Kubernetes playground:
#   git clone https://github.com/<you>/ProdBreak && cd ProdBreak
#   bash tests/run-lab.sh kubernetes/01-ghost-deployment
#   bash tests/run-lab.sh kubernetes/02-healthy-pods-504
#
# WARNING: creates/deletes namespaces and edits node image caches. Never run on a real cluster.
set -u
LAB="${1:?usage: $0 <lab-dir>   e.g. kubernetes/01-ghost-deployment}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LABDIR="$ROOT/$LAB"
[ -d "$LABDIR" ] || { echo "no such lab: $LABDIR"; exit 2; }

pass=0; fail=0
ok()  { echo "  PASS: $*"; pass=$((pass+1)); }
bad() { echo "  FAIL: $*"; fail=$((fail+1)); }

for stepdir in "$LABDIR"/step*/; do
  n=$(basename "$stepdir" | sed 's/^step//')
  echo "== $LAB / step$n"
  rm -f "/tmp/pb-ready-step$n"

  bash "$stepdir/background.sh" >/tmp/pb-run-bg-"$n".log 2>&1
  if [ -f "/tmp/pb-ready-step$n" ]; then ok "incident loaded"; else bad "background.sh did not finish (see /tmp/pb-run-bg-$n.log)"; tail -5 /tmp/pb-run-bg-"$n".log; continue; fi

  if bash "$stepdir/verify.sh" >/tmp/pb-run-v0-"$n".log 2>&1; then
    bad "verify.sh passes BEFORE any fix (broken state is not actually broken)"
  else
    ok "verify fails on the broken state: $(head -1 /tmp/pb-run-v0-"$n".log)"
  fi

  bash "$ROOT/tests/solutions/$LAB/step$n.sh" >/tmp/pb-run-sol-"$n".log 2>&1 || echo "  (solution exited non-zero, see /tmp/pb-run-sol-$n.log)"

  solved=0
  for attempt in 1 2 3 4 5 6; do
    if bash "$stepdir/verify.sh" >/tmp/pb-run-v1-"$n".log 2>&1; then solved=1; break; fi
    sleep 5
  done
  if [ $solved -eq 1 ]; then ok "verify passes after the reference solution"; else bad "verify still fails after solution: $(head -1 /tmp/pb-run-v1-"$n".log)"; fi
done

echo
echo "RESULT: $pass passed, $fail failed"
[ $fail -eq 0 ]
