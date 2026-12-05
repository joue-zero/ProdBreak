#!/bin/bash
# Case 3: CPU-bound endpoint under a 15m CPU limit. Probes are tiny and pass; real work is throttled.
cat <<'EOF' | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: crypto-hasher
  namespace: payments
spec:
  replicas: 1
  selector:
    matchLabels: {app: crypto-hasher}
  template:
    metadata:
      labels: {app: crypto-hasher}
    spec:
      containers:
      - name: hasher
        image: python:3.11-alpine
        ports: [{containerPort: 8080}]
        resources:
          requests: {cpu: 10m, memory: 32Mi}
          limits: {cpu: 15m, memory: 128Mi}
        command: ["python3", "-u", "-c"]
        args:
        - |
          import hashlib
          from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
          class Handler(BaseHTTPRequestHandler):
              def do_GET(self):
                  if self.path == "/healthz":
                      body = b"ok"
                  else:
                      data = b"prodbreak-payload"
                      for _ in range(250000):  # roughly 0.1-0.2s of real CPU work
                          data = hashlib.sha256(data).digest()
                      body = b"hash-complete: " + data.hex()[:16].encode() + b"\n"
                  self.send_response(200)
                  self.send_header("Content-Length", str(len(body)))
                  self.end_headers()
                  self.wfile.write(body)
          ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
        readinessProbe:
          httpGet: {path: /healthz, port: 8080}
          periodSeconds: 5
          timeoutSeconds: 5
          failureThreshold: 6
---
apiVersion: v1
kind: Service
metadata:
  name: crypto-hasher-svc
  namespace: payments
spec:
  selector: {app: crypto-hasher}
  ports: [{port: 80, targetPort: 8080}]
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: hasher-gateway-conf
  namespace: payments
data:
  nginx.conf: |
    events {}
    http {
      server {
        listen 80;
        location / {
          proxy_pass http://crypto-hasher-svc.payments.svc.cluster.local;
          proxy_read_timeout 2s;
        }
      }
    }
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hasher-gateway
  namespace: payments
spec:
  replicas: 1
  selector:
    matchLabels: {app: hasher-gateway}
  template:
    metadata:
      labels: {app: hasher-gateway}
    spec:
      containers:
      - name: nginx
        image: nginx:1.25-alpine
        ports: [{containerPort: 80}]
        volumeMounts:
        - {name: conf, mountPath: /etc/nginx/nginx.conf, subPath: nginx.conf}
      volumes:
      - name: conf
        configMap: {name: hasher-gateway-conf}
---
apiVersion: v1
kind: Service
metadata:
  name: hasher-gateway-svc
  namespace: payments
spec:
  type: NodePort
  selector: {app: hasher-gateway}
  ports:
  - {port: 80, targetPort: 80, nodePort: 30093}
EOF

for d in crypto-hasher hasher-gateway; do
  kubectl rollout status deployment/$d -n payments --timeout=300s
done
touch /tmp/pb-ready-step3
