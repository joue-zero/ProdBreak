#!/bin/bash
kubectl create configmap edge-router-conf -n checkout --from-literal=nginx.conf='events {}
http {
  upstream checkout_backend {
    server checkout-canary-svc.checkout.svc.cluster.local:80;
  }
  server {
    listen 80;
    location / {
      proxy_pass http://checkout_backend;
    }
  }
}' --dry-run=client -o yaml | kubectl apply -f -
kubectl rollout restart deployment/edge-router -n checkout
kubectl rollout status deployment/edge-router -n checkout --timeout=120s
