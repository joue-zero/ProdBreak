#!/bin/bash
cat > /opt/prodbreak/c1/entrypoint.sh <<'EOF'
#!/bin/bash
echo "orders-worker: started as pid $$"
trap 'echo "orders-worker: SIGTERM received, flushing orders"; sleep 0.3; echo "orders-worker: clean exit"; exit 0' TERM
while true; do
  echo "orders-worker: processed a batch"
  sleep 1
done
EOF
