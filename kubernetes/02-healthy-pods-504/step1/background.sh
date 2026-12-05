#!/bin/bash
# Case 1: the backend needs 4s for /report, the gateway only waits 2s.
until kubectl get nodes >/dev/null 2>&1; do sleep 2; done
kubectl wait --for=condition=Ready node --all --timeout=180s

kubectl create namespace payments --dry-run=client -o yaml | kubectl apply -f -

cat <<'EOF' | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: report-api
  namespace: payments
spec:
  replicas: 1
  selector:
    matchLabels: {app: report-api}
  template:
    metadata:
      labels: {app: report-api}
    spec:
      containers:
      - name: api
        image: python:3.11-alpine
        ports: [{containerPort: 8080}]
        command: ["python3", "-u", "-c"]
        args:
        - |
          import time
          from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
          class Handler(BaseHTTPRequestHandler):
              def do_GET(self):
                  if self.path == "/healthz":
                      body = b"ok"
                  else:
                      time.sleep(4)  # a legitimately slow report
                      body = b"report-generated: 200 OK\n"
                  self.send_response(200)
                  self.send_header("Content-Length", str(len(body)))
                  self.end_headers()
                  self.wfile.write(body)
          ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
        readinessProbe:
          httpGet: {path: /healthz, port: 8080}
          periodSeconds: 3
          timeoutSeconds: 3
---
apiVersion: v1
kind: Service
metadata:
  name: report-api-svc
  namespace: payments
spec:
  selector: {app: report-api}
  ports: [{port: 80, targetPort: 8080}]
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: payments-gateway-conf
  namespace: payments
data:
  nginx.conf: |
    events {}
    http {
      server {
        listen 80;
        location / {
          proxy_pass http://report-api-svc.payments.svc.cluster.local;
          proxy_connect_timeout 2s;
          proxy_read_timeout 2s;
        }
      }
    }
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: payments-gateway
  namespace: payments
spec:
  replicas: 1
  selector:
    matchLabels: {app: payments-gateway}
  template:
    metadata:
      labels: {app: payments-gateway}
    spec:
      containers:
      - name: nginx
        image: nginx:1.25-alpine
        ports: [{containerPort: 80}]
        volumeMounts:
        - {name: conf, mountPath: /etc/nginx/nginx.conf, subPath: nginx.conf}
      volumes:
      - name: conf
        configMap: {name: payments-gateway-conf}
---
apiVersion: v1
kind: Service
metadata:
  name: payments-gateway-svc
  namespace: payments
spec:
  type: NodePort
  selector: {app: payments-gateway}
  ports:
  - {port: 80, targetPort: 80, nodePort: 30091}
EOF

kubectl rollout status deployment/report-api -n payments --timeout=240s
kubectl rollout status deployment/payments-gateway -n payments --timeout=240s
touch /tmp/pb-ready-step1
