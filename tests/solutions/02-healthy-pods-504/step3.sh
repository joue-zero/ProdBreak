#!/bin/bash
kubectl set resources deployment/crypto-hasher -n payments --requests=cpu=200m,memory=64Mi --limits=cpu=500m,memory=128Mi
kubectl rollout status deployment/crypto-hasher -n payments --timeout=180s
