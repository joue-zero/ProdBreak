#!/bin/bash
sed -i 's#httpchk GET /healthz#httpchk GET /health#' /opt/prodbreak/haproxy.cfg
/opt/prodbreak/restart-haproxy.sh
sleep 3
