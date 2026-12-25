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

# Case 2: Access Denied, Twice
echo "krb5-config krb5-config/default_realm string NILEBANK.EXAMPLE" | debconf-set-selections 2>/dev/null
pb_install postgresql krb5-kdc krb5-admin-server krb5-user
systemctl disable --now krb5-kdc krb5-admin-server >/dev/null 2>&1 || true
pb_reset
pkill -x krb5kdc 2>/dev/null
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
# --- a real Kerberos realm on this machine ---
grep -q db.nilebank.example /etc/hosts || echo "127.0.0.1 db.nilebank.example" >> /etc/hosts
cat > /etc/krb5.conf <<'EOF'
[libdefaults]
  default_realm = NILEBANK.EXAMPLE
  dns_lookup_kdc = false
  dns_lookup_realm = false
  dns_canonicalize_hostname = false
  rdns = false
  ticket_lifetime = 10h
[realms]
  NILEBANK.EXAMPLE = {
    kdc = 127.0.0.1:8800
  }
[domain_realm]
  .nilebank.example = NILEBANK.EXAMPLE
EOF
mkdir -p $PB/kdc
cat > $PB/kdc/kdc.conf <<'EOF'
[kdcdefaults]
  kdc_listen = 127.0.0.1:8800
  kdc_tcp_listen = 127.0.0.1:8800
[realms]
  NILEBANK.EXAMPLE = {
    database_name = /opt/prodbreak/kdc/principal
    key_stash_file = /opt/prodbreak/kdc/stash
    max_life = 10h
  }
[logging]
  kdc = FILE:/opt/prodbreak/logs/kdc.log
EOF
export KRB5_KDC_PROFILE=$PB/kdc/kdc.conf
kdb5_util create -s -r NILEBANK.EXAMPLE -P lab-master-key >/dev/null 2>&1
kadmin.local -q "addprinc -pw sara-lab-pass sara" >/dev/null 2>&1
kadmin.local -q "addprinc -randkey postgres/db.nilebank.example" >/dev/null 2>&1
kadmin.local -q "ktadd -k $PB/kdc/postgres.keytab postgres/db.nilebank.example" >/dev/null 2>&1
setsid nohup krb5kdc -n >/dev/null 2>&1 &

pb_pg_init
cp $PB/kdc/postgres.keytab $PB/pg/postgres.keytab && chown postgres $PB/pg/postgres.keytab && chmod 600 $PB/pg/postgres.keytab
cat >> $PB/pg/postgresql.conf <<'EOF'
port = 5433
unix_socket_directories = '/tmp'
listen_addresses = '127.0.0.1'
shared_buffers = 32MB
log_connections = on
log_line_prefix = '%t user=%u '
krb_server_keyfile = '/opt/prodbreak/pg/postgres.keytab'
EOF
cat > $PB/pg/pg_hba.conf <<'EOF'
# the DBA, locally
local all postgres trust
# everybody else must prove who they are with Kerberos
host  all all 127.0.0.1/32 gss include_realm=0 krb_realm=NILEBANK.EXAMPLE
EOF
chown postgres $PB/pg/pg_hba.conf
pb_pg_start
psql -q -h /tmp -p 5433 -U postgres <<'EOF'
CREATE DATABASE bank;
CREATE ROLE cards_analysts NOLOGIN;
CREATE ROLE loans_analysts NOLOGIN;
CREATE ROLE sara LOGIN;
GRANT loans_analysts TO sara;
\c bank
CREATE SCHEMA cards; CREATE SCHEMA loans;
CREATE TABLE cards.transactions AS SELECT g AS id, 'card-' || g % 50 AS card, g % 900 + 10 AS amount FROM generate_series(1, 500) g;
CREATE TABLE loans.contracts AS SELECT g AS id, g * 1000 AS amount FROM generate_series(1, 100) g;
GRANT USAGE ON SCHEMA cards TO cards_analysts; GRANT SELECT ON cards.transactions TO cards_analysts;
GRANT USAGE ON SCHEMA loans TO loans_analysts; GRANT SELECT ON loans.contracts TO loans_analysts;
EOF
cat > /usr/local/bin/bank-dba <<'EOF'
#!/bin/bash
# psql into the bank database as the DBA
exec psql -h /tmp -p 5433 -U postgres -d bank "$@"
EOF
cat > /usr/local/bin/bank-db <<'EOF'
#!/bin/bash
# What an analyst runs: psql into the bank database with their own Kerberos ticket
exec psql -h db.nilebank.example -p 5433 -d bank "$@"
EOF
chmod +x /usr/local/bin/bank-dba /usr/local/bin/bank-db

userdel -rf sara >/dev/null 2>&1; useradd -m -s /bin/bash sara
cat > $PB/approval.txt <<'EOF'
From:    Head of Cards (owner of the cards data)
Subject: Sara, new cards analyst

Approved: Sara may read card transactions, through the group cards_analysts like the rest of the team.
She left the loans team on Sunday, so please remove her loans access at the same time.
EOF
chmod 755 $PB $PB/kdc; chmod 600 $PB/kdc/principal* $PB/kdc/stash $PB/kdc/postgres.keytab; chmod 644 $PB/approval.txt
# this morning's ticket, which has already run out
for _ in $(seq 1 10); do su - sara -c "echo sara-lab-pass | kinit -l 3s sara" >/dev/null 2>&1 && break; sleep 1; done
sleep 5
cd /opt/prodbreak

touch /tmp/pb-ready-step2
