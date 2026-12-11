#!/bin/bash
sed -i 's/proxy_read_timeout 2s;/proxy_read_timeout 10s;/' /opt/prodbreak/nginx.conf
nginx -t -c /opt/prodbreak/nginx.conf
nginx -c /opt/prodbreak/nginx.conf -s reload
sleep 1
