#!/bin/bash
q() { psql -At -h /tmp -p 5433 -U postgres -d "$1" -c "$2" 2>&1; }
WANT=$(q coredb "SELECT txn_time::date, count(*), sum(amount) FROM atm_txn WHERE txn_time < current_date GROUP BY 1 ORDER BY 1")
GOT=$(q dw "SELECT txn_date, count(*), sum(amount) FROM atm_withdrawals GROUP BY 1 ORDER BY 1")
if [ -z "$WANT" ] || [ "$WANT" != "$GOT" ]; then
  echo "Warehouse and source do not match. First difference (< source, > warehouse):"; diff <(echo "$WANT") <(echo "$GOT") | grep '^[<>]' | head -4; exit 1
fi
Y=$(date -d yesterday +%F)
LAKE=$(cat /opt/prodbreak/lake/atm/dt=$Y/part-* 2>/dev/null | wc -l)
[ "$LAKE" = "$(q coredb "SELECT count(*) FROM atm_txn WHERE txn_time::date = '$Y'")" ] || { echo "The report is right, but the lake folder for $Y holds $LAKE rows. The next reload would be wrong."; exit 1; }
pgrep -f loans_app.py >/dev/null || { echo "The report is right, but the loans app is not running. Its customers need it."; exit 1; }
sleep 6
N=$(q coredb "SELECT count(*) FROM pg_stat_activity WHERE usename = 'loans_app'")
[ "$N" -lt 8 ] 2>/dev/null || { echo "The report is right today, but the loans app already holds $N connections again. Tomorrow's extract will fail too."; exit 1; }
