#!/bin/bash
# Case 2: readiness stall. v2 needs FEATURE_FLAG_URL to report Ready; maxUnavailable=0 keeps v1 serving.
kubectl delete deployment checkout-v1 checkout-v2 -n checkout --ignore-not-found --wait=true

cat <<'EOF' | kubectl apply -f -
apiVersion: v1
kind: Service
metadata:
  name: checkout-svc
  namespace: checkout
spec:
  type: NodePort
  selector: {app: checkout}
  ports:
  - {port: 80, targetPort: 80, nodePort: 30081}
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: checkout
  namespace: checkout
spec:
  replicas: 2
  strategy:
    type: RollingUpdate
    rollingUpdate: {maxUnavailable: 0, maxSurge: 1}
  selector:
    matchLabels: {app: checkout}
  template:
    metadata:
      labels: {app: checkout, release: v1}
    spec:
      containers:
      - name: app
        image: nginx:1.25-alpine
        ports: [{containerPort: 80}]
        command: ["/bin/sh", "-c"]
        args:
        - |
          echo "checkout-service: v1.0.0 (OLD)" > /usr/share/nginx/html/index.html
          echo ok > /usr/share/nginx/html/readyz
          exec nginx -g 'daemon off;'
        readinessProbe:
          httpGet: {path: /readyz, port: 80}
          initialDelaySeconds: 2
          periodSeconds: 3
EOF
kubectl rollout status deployment/checkout -n checkout --timeout=240s

# "CI" ships v2. The new build only reports ready when FEATURE_FLAG_URL is configured, and nobody set it.
cat <<'EOF' | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: checkout
  namespace: checkout
spec:
  replicas: 2
  strategy:
    type: RollingUpdate
    rollingUpdate: {maxUnavailable: 0, maxSurge: 1}
  selector:
    matchLabels: {app: checkout}
  template:
    metadata:
      labels: {app: checkout, release: v2}
    spec:
      containers:
      - name: app
        image: nginx:1.25-alpine
        ports: [{containerPort: 80}]
        command: ["/bin/sh", "-c"]
        args:
        - |
          echo "checkout-service: v2.0.0 (NEW)" > /usr/share/nginx/html/index.html
          # v2 only reports ready when its feature-flag service is configured
          if [ -n "$FEATURE_FLAG_URL" ]; then echo ok > /usr/share/nginx/html/readyz; fi
          exec nginx -g 'daemon off;'
        readinessProbe:
          httpGet: {path: /readyz, port: 80}
          initialDelaySeconds: 2
          periodSeconds: 3
EOF
until kubectl get pods -n checkout -l release=v2 -o name 2>/dev/null | grep -q pod; do sleep 1; done
touch /tmp/pb-ready-step2
