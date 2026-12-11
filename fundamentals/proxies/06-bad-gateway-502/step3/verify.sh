#!/bin/bash
for i in 1 2 3 4; do
  code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 http://localhost:8080/orders/$i)
  if [ "$code" != "200" ]; then echo "/orders/$i returned $code, expected 200."; exit 1; fi
done
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 http://localhost:8080/orders/99)
if [ "$code" != "404" ]; then echo "/orders/99 returned $code, expected 404."; exit 1; fi
exit 0
