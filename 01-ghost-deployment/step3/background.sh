#!/bin/bash
# Case 3: both versions are healthy, but the edge router's upstream config only lists the stable backend.
kubectl delete deployment checkout -n checkout --ignore-not-found --wait=true

cat <<'EOF' | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: checkout-stable
  namespace: checkout
spec:
  replicas: 1
  selector:
    matchLabels: {app: checkout, track: stable}
  template:
    metadata:
      labels: {app: checkout, track: stable}
    spec:
      containers:
      - name: app
        image: hashicorp/http-echo:0.2.3
        args: ["-listen=:8080", "-text=checkout-service: v1.0.0 (STABLE)"]
        ports: [{containerPort: 8080}]
        readinessProbe: {httpGet: {path: /, port: 8080}, periodSeconds: 2}
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: checkout-canary
  namespace: checkout
spec:
  replicas: 1
  selector:
    matchLabels: {app: checkout, track: canary}
  template:
    metadata:
      labels: {app: checkout, track: canary}
    spec:
      containers:
      - name: app
        image: hashicorp/http-echo:0.2.3
        args: ["-listen=:8080", "-text=checkout-service: v2.0.0 (CANARY)"]
        ports: [{containerPort: 8080}]
        readinessProbe: {httpGet: {path: /, port: 8080}, periodSeconds: 2}
---
apiVersion: v1
kind: Service
metadata:
  name: checkout-stable-svc
  namespace: checkout
spec:
  selector: {app: checkout, track: stable}
  ports: [{port: 80, targetPort: 8080}]
---
apiVersion: v1
kind: Service
metadata:
  name: checkout-canary-svc
  namespace: checkout
spec:
  selector: {app: checkout, track: canary}
  ports: [{port: 80, targetPort: 8080}]
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: edge-router-conf
  namespace: checkout
data:
  nginx.conf: |
    events {}
    http {
      upstream checkout_backend {
        server checkout-stable-svc.checkout.svc.cluster.local:80;
        # canary backend removed when the progressive rollout was paused
      }
      server {
        listen 80;
        location / {
          proxy_pass http://checkout_backend;
        }
      }
    }
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: edge-router
  namespace: checkout
spec:
  replicas: 1
  selector:
    matchLabels: {app: edge-router}
  template:
    metadata:
      labels: {app: edge-router}
    spec:
      containers:
      - name: nginx
        image: nginx:1.25-alpine
        ports: [{containerPort: 80}]
        volumeMounts:
        - {name: conf, mountPath: /etc/nginx/nginx.conf, subPath: nginx.conf}
      volumes:
      - name: conf
        configMap: {name: edge-router-conf}
---
apiVersion: v1
kind: Service
metadata:
  name: checkout-gateway
  namespace: checkout
spec:
  type: NodePort
  selector: {app: edge-router}
  ports:
  - {port: 80, targetPort: 80, nodePort: 30082}
EOF

for d in checkout-stable checkout-canary edge-router; do
  kubectl rollout status deployment/$d -n checkout --timeout=240s
done
touch /tmp/pb-ready-step3
