#!/bin/bash
sed -i 's#proxy_pass http://127.0.0.1:3443#proxy_pass https://127.0.0.1:3443#' /opt/prodbreak/nginx.conf
nginx -t -c /opt/prodbreak/nginx.conf
nginx -c /opt/prodbreak/nginx.conf -s reload
sleep 1
