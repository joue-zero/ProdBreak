#!/bin/bash
# Case 1: Service selector drift. v2 pods are healthy but the Service still selects version=v1.
until kubectl get nodes >/dev/null 2>&1; do sleep 2; done
kubectl wait --for=condition=Ready node --all --timeout=180s

kubectl create namespace checkout --dry-run=client -o yaml | kubectl apply -f -

cat <<'EOF' | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: checkout-v1
  namespace: checkout
spec:
  replicas: 2
  selector:
    matchLabels: {app: checkout, version: v1}
  template:
    metadata:
      labels: {app: checkout, version: v1}
    spec:
      containers:
      - name: app
        image: hashicorp/http-echo:0.2.3
        args: ["-listen=:8080", "-text=checkout-service: v1.0.0 (OLD)"]
        ports: [{containerPort: 8080}]
        readinessProbe: {httpGet: {path: /, port: 8080}, periodSeconds: 2}
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: checkout-v2
  namespace: checkout
spec:
  replicas: 2
  selector:
    matchLabels: {app: checkout, version: v2}
  template:
    metadata:
      labels: {app: checkout, version: v2}
    spec:
      containers:
      - name: app
        image: hashicorp/http-echo:0.2.3
        args: ["-listen=:8080", "-text=checkout-service: v2.0.0 (NEW)"]
        ports: [{containerPort: 8080}]
        readinessProbe: {httpGet: {path: /, port: 8080}, periodSeconds: 2}
---
apiVersion: v1
kind: Service
metadata:
  name: checkout-svc
  namespace: checkout
spec:
  type: NodePort
  selector: {app: checkout, version: v1}
  ports:
  - {port: 80, targetPort: 8080, nodePort: 30081}
EOF

kubectl rollout status deployment/checkout-v1 -n checkout --timeout=240s
kubectl rollout status deployment/checkout-v2 -n checkout --timeout=240s
touch /tmp/pb-ready-step1
