#!/bin/bash
sed -i 's#^\(\s*server 10.0.1.13:3000\);#\1 down;#' /opt/prodbreak/pool.conf
