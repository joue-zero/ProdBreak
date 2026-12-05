#!/bin/bash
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
  egress:
  - to:
    - podSelector:
        matchLabels: {app: postgres-db}
    ports:
    - {protocol: TCP, port: 5432}
  - ports:
    - {protocol: UDP, port: 53}
    - {protocol: TCP, port: 53}
EOF
