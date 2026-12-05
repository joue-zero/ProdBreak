#!/bin/bash
# Case 4: stale node image cache. On every node, the moving tag nginx:stable-alpine is made to point
# at an OLD build (1.24), while the registry's stable-alpine is much newer. With IfNotPresent the
# kubelet never asks the registry, so a "new release" restarts the pod but keeps the old code.
CMD='ctr -n k8s.io images pull docker.io/library/nginx:1.24-alpine >/dev/null 2>&1 && ctr -n k8s.io images tag --force docker.io/library/nginx:1.24-alpine docker.io/library/nginx:stable-alpine'
for node in $(kubectl get nodes -o jsonpath='{.items[*].metadata.name}'); do
  if [ "$node" = "$(hostname)" ]; then
    bash -c "$CMD" || { echo "failed to prepare $node"; exit 1; }
  else
    ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 "$node" "$CMD" || { echo "failed to prepare $node"; exit 1; }
  fi
done

cat <<'EOF' | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: checkout-cached
  namespace: checkout
spec:
  replicas: 1
  selector:
    matchLabels: {app: checkout-cached}
  template:
    metadata:
      labels: {app: checkout-cached}
    spec:
      containers:
      - name: app
        image: nginx:stable-alpine
        imagePullPolicy: IfNotPresent
        ports: [{containerPort: 80}]
        readinessProbe: {httpGet: {path: /, port: 80}, periodSeconds: 2}
---
apiVersion: v1
kind: Service
metadata:
  name: checkout-cached-svc
  namespace: checkout
spec:
  type: NodePort
  selector: {app: checkout-cached}
  ports:
  - {port: 80, targetPort: 80, nodePort: 30083}
EOF
kubectl rollout status deployment/checkout-cached -n checkout --timeout=240s
touch /tmp/pb-ready-step4
