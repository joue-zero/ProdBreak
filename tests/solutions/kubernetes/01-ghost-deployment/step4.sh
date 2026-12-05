#!/bin/bash
kubectl patch deployment checkout-cached -n checkout --type=json \
  -p='[{"op":"replace","path":"/spec/template/spec/containers/0/imagePullPolicy","value":"Always"}]'
kubectl rollout status deployment/checkout-cached -n checkout --timeout=180s
