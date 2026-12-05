#!/bin/bash
kubectl set env deployment/checkout -n checkout FEATURE_FLAG_URL=http://flags.internal
kubectl rollout status deployment/checkout -n checkout --timeout=120s
