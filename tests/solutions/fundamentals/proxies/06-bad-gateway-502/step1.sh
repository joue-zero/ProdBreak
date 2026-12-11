#!/bin/bash
sed -i 's/127.0.0.1:3001/127.0.0.1:3000/' /opt/prodbreak/nginx.conf
nginx -t -c /opt/prodbreak/nginx.conf
nginx -c /opt/prodbreak/nginx.conf -s reload
sleep 1
