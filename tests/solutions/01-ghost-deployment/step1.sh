#!/bin/bash
kubectl patch svc checkout-svc -n checkout -p '{"spec":{"selector":{"app":"checkout","version":"v2"}}}'
