#!/bin/bash
CRON=/etc/cron.d/nilebank-backup
for _ in $(seq 1 5); do pgrep -f 'backup_exports.sh|of=/dev/null bs=4M' >/dev/null || break; sleep 1; done
if pgrep -f 'backup_exports.sh|of=/dev/null bs=4M' >/dev/null; then
  echo "The disk is still being hammered: $(pgrep -af 'backup_exports.sh|of=/dev/null bs=4M' | head -1)"; exit 1
fi
LINE=$(grep -vE '^\s*(#|$)' $CRON 2>/dev/null | grep backup_exports.sh)
[ -n "$LINE" ] || { echo "The backup is no longer scheduled at all. The bank still needs it, just at 9 PM."; exit 1; }
read -r MIN HOUR _ <<<"$LINE"
[ "$HOUR" = "21" ] && [ "$MIN" = "0" ] || { echo "Users are happy now, but cron will start it again. Schedule is still minute=$MIN hour=$HOUR, expected 9 PM."; exit 1; }
timeout 30 python3 /opt/prodbreak/bin/report_query.py || { echo "The report query does not work any more."; exit 1; }
