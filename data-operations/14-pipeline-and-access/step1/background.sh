#!/bin/bash
# ---- ProdBreak shared helpers (every step script is self-contained) ----
export DEBIAN_FRONTEND=noninteractive
PB=/opt/prodbreak

pb_install() {
  for p in "$@"; do
    dpkg -s "$p" >/dev/null 2>&1 && continue
    if [ -z "${PB_APT_UPDATED:-}" ]; then apt-get update -qq >/dev/null 2>&1; PB_APT_UPDATED=1; fi
    apt-get install -y -qq "$p" >/dev/null 2>&1
  done
  # distro packages auto-start a default instance on :80; the labs run their own instances instead
  systemctl stop nginx haproxy >/dev/null 2>&1 || true
  systemctl disable nginx haproxy >/dev/null 2>&1 || true
}

pb_reset() {
  # leftovers from other data-operations cases
  rm -f /etc/cron.d/nilebank-backup
  iptables -D INPUT -i pb-srv -j PB-IN 2>/dev/null; iptables -F PB-IN 2>/dev/null; iptables -X PB-IN 2>/dev/null
  ip netns del branch 2>/dev/null; ip link del pb-srv 2>/dev/null
  pkill -f /opt/prodbreak >/dev/null 2>&1 || true
  pkill -x nginx >/dev/null 2>&1 || true      # workers can outlive a killed master and keep the port
  pkill -x haproxy >/dev/null 2>&1 || true
  sleep 1
  pkill -9 -f /opt/prodbreak >/dev/null 2>&1 || true
  pkill -9 -x nginx >/dev/null 2>&1 || true
  for m in $(awk '$2 ~ "^/opt/prodbreak/disks/" {print $2}' /proc/mounts); do umount -l "$m"; done
  mkdir -p $PB
  mountpoint -q $PB/data 2>/dev/null && umount -l $PB/data 2>/dev/null
  find $PB -mindepth 1 -delete 2>/dev/null || true
  rmdir /sys/fs/cgroup/pb-app03 /sys/fs/cgroup/memory/pb-app03 2>/dev/null
  mkdir -p $PB/logs $PB/bin
}

pb_wait_port() { # pb_wait_port <port> [seconds]
  for _ in $(seq 1 "${2:-30}"); do
    (exec 3<>/dev/tcp/127.0.0.1/"$1") 2>/dev/null && return 0
    sleep 1
  done
  echo "port $1 never opened" >&2
  return 1
}
# ------------------------------------------------------------------------

# Case 1: The Morning Report Is Empty
pb_install postgresql python3-psycopg2
pb_reset
# --- a private PostgreSQL on port 5433 (never the distro's default cluster) ---
pb_pg_init() {
  systemctl disable --now postgresql >/dev/null 2>&1 || true
  PGBIN=$(ls -d /usr/lib/postgresql/*/bin | sort -V | tail -1)
  mkdir -p $PB/pg && chown postgres:postgres $PB/pg && chmod 700 $PB/pg
  runuser -u postgres -- $PGBIN/initdb -D $PB/pg -A trust -E UTF8 --locale=C.UTF-8 >/dev/null
  touch $PB/logs/postgres.log && chown postgres $PB/logs/postgres.log
}
pb_pg_start() {
  (cd /tmp && setsid nohup runuser -u postgres -- $PGBIN/postgres -D $PB/pg >> $PB/logs/postgres.log 2>&1 &)
  for _ in $(seq 1 30); do $PGBIN/pg_isready -q -h /tmp -p 5433 && return 0; sleep 1; done
  return 1
}
pb_pg_init
cat >> $PB/pg/postgresql.conf <<'EOF'
port = 5433
unix_socket_directories = '/tmp'
listen_addresses = '127.0.0.1'
max_connections = 30
shared_buffers = 32MB
EOF
pb_pg_start

DB="psql -q -v ON_ERROR_STOP=1 -h /tmp -p 5433 -U postgres"
$DB -c "CREATE DATABASE coredb" -c "CREATE DATABASE dw" -c "CREATE ROLE etl LOGIN" -c "CREATE ROLE loans_app LOGIN"
$DB -d coredb <<'EOF'
CREATE TABLE atm_txn (txn_id bigint PRIMARY KEY, atm_id int, account_id int, amount int, txn_time timestamp);
INSERT INTO atm_txn
SELECT row_number() OVER (), g % 120 + 1, g % 9000 + 1, (g % 20 + 1) * 100, (current_date - d) + (g % 86400) * interval '1 second'
FROM generate_series(1, 5) d, generate_series(1, 18000 + d * 244) g;
CREATE TABLE loans (id int PRIMARY KEY, amount int);
INSERT INTO loans SELECT g, g * 1000 FROM generate_series(1, 100) g;
GRANT SELECT ON atm_txn TO etl; GRANT SELECT ON loans TO loans_app;
EOF
$DB -d dw <<'EOF'
CREATE TABLE atm_withdrawals (txn_date date, txn_id bigint, atm_id int, account_id int, amount int);
GRANT SELECT, INSERT, DELETE ON atm_withdrawals TO etl;
EOF

# Two doors into the same server, to save memory: the core banking database and the warehouse
cat > /usr/local/bin/core-db <<'EOF'
#!/bin/bash
# psql into the core banking database as the DBA, e.g.: core-db -c "SELECT 1"
exec psql -h /tmp -p 5433 -U postgres -d coredb "$@"
EOF
cat > /usr/local/bin/dw-db <<'EOF'
#!/bin/bash
# psql into the warehouse as the DBA
exec psql -h /tmp -p 5433 -U postgres -d dw "$@"
EOF

mkdir -p $PB/lake/atm
cat > $PB/bin/extract_atm.sh <<'EOF'
#!/bin/bash
# extract_atm.sh --date YYYY-MM-DD [--mode append|overwrite]     core database -> lake
MODE=append
while [ $# -gt 0 ]; do case "$1" in --date) D=$2; shift 2;; --mode) MODE=$2; shift 2;; *) shift;; esac; done
[ -n "$D" ] || { echo "usage: extract_atm.sh --date YYYY-MM-DD [--mode append|overwrite]"; exit 2; }
DIR=/opt/prodbreak/lake/atm/dt=$D; LOG=/opt/prodbreak/logs/extract_atm.log; TMP=$(mktemp)
say() { echo "$(date '+%F %T') $*" | tee -a $LOG; }
say "INFO  extract $D started, mode=$MODE"
if ! ERR=$(psql -q -h 127.0.0.1 -p 5433 -U etl -d coredb -v ON_ERROR_STOP=1 -c \
  "\copy (SELECT txn_id, atm_id, account_id, amount FROM atm_txn WHERE txn_time >= DATE '$D' AND txn_time < DATE '$D' + 1) TO '$TMP' CSV" 2>&1); then
  say "ERROR $ERR"; rm -f "$TMP"; say "FATAL extract $D failed"; exit 1
fi
mkdir -p "$DIR"; [ "$MODE" = overwrite ] && rm -f "$DIR"/part-*
mv "$TMP" "$DIR/part-$(date +%s%N).csv"
say "INFO  extract $D finished, $(cat "$DIR"/part-* | wc -l) rows now in $DIR"
EOF
cat > $PB/bin/load_atm.sh <<'EOF'
#!/bin/bash
# load_atm.sh --date YYYY-MM-DD [--mode append|overwrite]        lake -> warehouse
MODE=append
while [ $# -gt 0 ]; do case "$1" in --date) D=$2; shift 2;; --mode) MODE=$2; shift 2;; *) shift;; esac; done
[ -n "$D" ] || { echo "usage: load_atm.sh --date YYYY-MM-DD [--mode append|overwrite]"; exit 2; }
DIR=/opt/prodbreak/lake/atm/dt=$D; LOG=/opt/prodbreak/logs/load_atm.log
say() { echo "$(date '+%F %T') $*" | tee -a $LOG; }
ls "$DIR"/part-* >/dev/null 2>&1 || { say "ERROR nothing to load, $DIR does not exist or is empty"; exit 1; }
DEL=""; [ "$MODE" = overwrite ] && DEL="DELETE FROM atm_withdrawals WHERE txn_date = DATE '$D';"
if ERR=$(cat "$DIR"/part-* | psql -q -h 127.0.0.1 -p 5433 -U etl -d dw -v ON_ERROR_STOP=1 --single-transaction \
  -c "CREATE TEMP TABLE s (txn_id bigint, atm_id int, account_id int, amount int)" -c "\copy s FROM pstdin CSV" \
  -c "$DEL INSERT INTO atm_withdrawals SELECT DATE '$D', * FROM s" 2>&1); then
  say "INFO  load $D finished, mode=$MODE, $(cat "$DIR"/part-* | wc -l) rows"
else
  say "ERROR $ERR"; exit 1
fi
EOF
cat > $PB/bin/cash-report <<'EOF'
#!/bin/bash
# The morning cash report, straight from the warehouse.
exec psql -h /tmp -p 5433 -U postgres -d dw -c "SELECT d::date AS day, count(w.txn_id) AS withdrawals, coalesce(sum(amount), 0) AS cash_out
FROM generate_series(current_date - 5, current_date - 1, interval '1 day') d LEFT JOIN atm_withdrawals w ON w.txn_date = d::date GROUP BY 1 ORDER BY 1"
EOF

cat > $PB/loans.conf <<'EOF'
# loans app settings (read at start)
# CLOSE_CONNECTIONS: give the database connection back after each request
CLOSE_CONNECTIONS=false
EOF
cat > $PB/loans_app.py <<'EOF'
# Loans app: one small query for every customer request.
import time, psycopg2
close = "CLOSE_CONNECTIONS=true" in open("/opt/prodbreak/loans.conf").read().replace(" ", "")
kept = []
print("loans app started, close connections after use: %s" % close, flush=True)
while True:
    try:
        c = psycopg2.connect(host="127.0.0.1", port=5433, dbname="coredb", user="loans_app", application_name="loans-app")
        c.autocommit = True
        cur = c.cursor(); cur.execute("SELECT count(*) FROM loans"); cur.fetchone()
        if close: c.close()
        else: kept.append(c)
    except psycopg2.OperationalError as e:
        print("loans app: %s" % str(e).strip(), flush=True)
        time.sleep(2)
    time.sleep(0.2)
EOF
cat > /usr/local/bin/loans-ctl <<'EOF'
#!/bin/bash
# loans-ctl restart     (in real life the loans team does this, not you)
pkill -f loans_app.py; sleep 1
setsid nohup python3 /opt/prodbreak/loans_app.py >> /opt/prodbreak/logs/loans_app.log 2>&1 &
sleep 1; echo "loans app restarted"
EOF
chmod +x $PB/bin/* /usr/local/bin/core-db /usr/local/bin/dw-db /usr/local/bin/loans-ctl

# four good days, then the night it broke
for d in 5 4 3 2; do
  DAY=$(date -d "-$d day" +%F)
  $PB/bin/extract_atm.sh --date $DAY --mode overwrite >/dev/null; $PB/bin/load_atm.sh --date $DAY --mode overwrite >/dev/null
done
: > $PB/logs/extract_atm.log; : > $PB/logs/load_atm.log
setsid nohup python3 $PB/loans_app.py >> $PB/logs/loans_app.log 2>&1 &
sleep 9
DAY=$(date -d yesterday +%F)
$PB/bin/extract_atm.sh --date $DAY >/dev/null; $PB/bin/load_atm.sh --date $DAY >/dev/null
cd /opt/prodbreak

touch /tmp/pb-ready-step1
