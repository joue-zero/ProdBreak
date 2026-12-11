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
  pkill -f /opt/prodbreak >/dev/null 2>&1 || true
  pkill -x nginx >/dev/null 2>&1 || true      # workers can outlive a killed master and keep the port
  pkill -x haproxy >/dev/null 2>&1 || true
  sleep 1
  pkill -9 -f /opt/prodbreak >/dev/null 2>&1 || true
  pkill -9 -x nginx >/dev/null 2>&1 || true
  mkdir -p $PB
  mountpoint -q $PB/data 2>/dev/null && umount -l $PB/data 2>/dev/null
  find $PB -mindepth 1 -delete 2>/dev/null || true
  mkdir -p $PB/logs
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

# Case 4: The Orders That Vanish on Restart (Layers and Volumes)
umount -R /mnt/pb-c4 2>/dev/null; pb_install busybox-static; pb_reset

mkdir -p $PB/c4/image/bin $PB/c4/image/data $PB/c4/image/proc $PB/bin $PB/c4/volume
cp /usr/bin/busybox $PB/c4/image/bin/busybox
for t in sh cat echo ls; do ln -sf busybox $PB/c4/image/bin/$t; done
echo "orders-v1 image" > $PB/c4/image/version
: > $PB/c4/volumes.conf
cat > $PB/c4/volumes.conf <<'EOF'
# one volume per line: <host path>:<path inside the container>
# (empty for now)
EOF
cat > $PB/bin/c4.sh <<'EOF'
#!/bin/bash
# a tiny container runtime: usage c4.sh start|stop|restart|exec <cmd...>
PB=/opt/prodbreak
M=/mnt/pb-c4
case "$1" in
  start)
    mkdir -p $M $PB/c4/upper $PB/c4/work
    rm -rf $PB/c4/upper $PB/c4/work; mkdir -p $PB/c4/upper $PB/c4/work       # a NEW writable layer for every container
    mount -t overlay overlay -o lowerdir=$PB/c4/image,upperdir=$PB/c4/upper,workdir=$PB/c4/work $M
    grep -v '^#' $PB/c4/volumes.conf | grep ':' | while IFS=: read -r host inside; do
      mkdir -p "$host" "$M$inside" && mount --bind "$host" "$M$inside"
    done
    echo "c4 started (image = read-only lower layer, new empty writable layer)" ;;
  stop)
    umount -R $M 2>/dev/null; echo "c4 stopped (writable layer discarded on next start)" ;;
  restart) $0 stop; $0 start ;;
  exec) shift; chroot $M /bin/sh -c "$*" ;;
  *) echo "usage: c4.sh start|stop|restart|exec <cmd>"; exit 1 ;;
esac
EOF
chmod +x $PB/bin/c4.sh
$PB/bin/c4.sh start >/dev/null

cd /opt/prodbreak

touch /tmp/pb-ready-step4
