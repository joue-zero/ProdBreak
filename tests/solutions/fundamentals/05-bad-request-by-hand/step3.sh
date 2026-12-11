#!/bin/bash
sed -i 's/large_client_header_buffers 4 1k;/large_client_header_buffers 4 16k;/' /opt/prodbreak/nginx.conf
nginx -t -c /opt/prodbreak/nginx.conf
nginx -c /opt/prodbreak/nginx.conf -s reload
sleep 1
