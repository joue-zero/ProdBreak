#!/bin/bash
sed -i 's/limit_req zone=api;/limit_req zone=api burst=30 nodelay;\n      limit_req_status 429;/' /opt/prodbreak/nginx.conf
nginx -t -c /opt/prodbreak/nginx.conf
nginx -c /opt/prodbreak/nginx.conf -s reload
sleep 1
