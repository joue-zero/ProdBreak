#!/bin/bash
kubectl create configmap payments-gateway-conf -n payments --from-literal=nginx.conf='events {}
http {
  server {
    listen 80;
    location / {
      proxy_pass http://report-api-svc.payments.svc.cluster.local;
      proxy_connect_timeout 5s;
      proxy_read_timeout 10s;
    }
  }
}' --dry-run=client -o yaml | kubectl apply -f -
kubectl rollout restart deployment/payments-gateway -n payments
kubectl rollout status deployment/payments-gateway -n payments --timeout=120s
