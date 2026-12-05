#!/bin/bash
# Case 2: ledger-api's /healthz never touches the DB; an egress NetworkPolicy with no rules
# silently drops its DNS and DB traffic. Requires a CNI that enforces NetworkPolicy.
cat <<'EOF' | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: postgres-db
  namespace: payments
spec:
  replicas: 1
  selector:
    matchLabels: {app: postgres-db}
  template:
    metadata:
      labels: {app: postgres-db}
    spec:
      containers:
      - name: db
        image: hashicorp/http-echo:0.2.3
        args: ["-listen=:5432", "-text=db-row-ok"]
        ports: [{containerPort: 5432}]
---
apiVersion: v1
kind: Service
metadata:
  name: postgres-db
  namespace: payments
spec:
  selector: {app: postgres-db}
  ports: [{port: 5432, targetPort: 5432}]
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ledger-api
  namespace: payments
spec:
  replicas: 1
  selector:
    matchLabels: {app: ledger-api}
  template:
    metadata:
      labels: {app: ledger-api}
    spec:
      containers:
      - name: api
        image: python:3.11-alpine
        ports: [{containerPort: 8080}]
        command: ["python3", "-u", "-c"]
        args:
        - |
          import urllib.request
          from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
          class Handler(BaseHTTPRequestHandler):
              def reply(self, code, body):
                  self.send_response(code)
                  self.send_header("Content-Length", str(len(body)))
                  self.end_headers()
                  self.wfile.write(body)
              def do_GET(self):
                  if self.path == "/healthz":
                      # shallow check: says nothing about the database
                      self.reply(200, b"healthy")
                      return
                  try:
                      res = urllib.request.urlopen("http://postgres-db:5432", timeout=10).read()
                      self.reply(200, b"ledger-ok: " + res)
                  except Exception as e:
                      self.reply(500, str(e).encode())
          ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
        readinessProbe:
          httpGet: {path: /healthz, port: 8080}
          periodSeconds: 3
          timeoutSeconds: 3
---
apiVersion: v1
kind: Service
metadata:
  name: ledger-api-svc
  namespace: payments
spec:
  selector: {app: ledger-api}
  ports: [{port: 80, targetPort: 8080}]
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: ledger-gateway-conf
  namespace: payments
data:
  nginx.conf: |
    events {}
    http {
      server {
        listen 80;
        location / {
          proxy_pass http://ledger-api-svc.payments.svc.cluster.local;
          proxy_read_timeout 3s;
        }
      }
    }
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ledger-gateway
  namespace: payments
spec:
  replicas: 1
  selector:
    matchLabels: {app: ledger-gateway}
  template:
    metadata:
      labels: {app: ledger-gateway}
    spec:
      containers:
      - name: nginx
        image: nginx:1.25-alpine
        ports: [{containerPort: 80}]
        volumeMounts:
        - {name: conf, mountPath: /etc/nginx/nginx.conf, subPath: nginx.conf}
      volumes:
      - name: conf
        configMap: {name: ledger-gateway-conf}
---
apiVersion: v1
kind: Service
metadata:
  name: ledger-gateway-svc
  namespace: payments
spec:
  type: NodePort
  selector: {app: ledger-gateway}
  ports:
  - {port: 80, targetPort: 80, nodePort: 30092}
EOF

for d in postgres-db ledger-api ledger-gateway; do
  kubectl rollout status deployment/$d -n payments --timeout=240s
done

# Inject the fault last: egress policy selected, zero egress rules => all egress dropped.
cat <<'EOF' | kubectl apply -f -
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: ledger-api-egress
  namespace: payments
spec:
  podSelector:
    matchLabels: {app: ledger-api}
  policyTypes: [Egress]
EOF
sleep 5
touch /tmp/pb-ready-step2
