#!/bin/bash
sed -i 's/proxy_read_timeout 3s;/proxy_read_timeout 30s;/' /opt/prodbreak/gateway.conf
nginx -t -c /opt/prodbreak/gateway.conf
nginx -c /opt/prodbreak/gateway.conf -s reload
sleep 1
