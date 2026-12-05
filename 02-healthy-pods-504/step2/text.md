### Incident Ticket #202
`ledger-api` and `postgres-db` are both `1/1 Running`, yet `http://localhost:30092/balance` returns `504 Gateway Time-out`.

**Goal:** find out why `ledger-api` stays `Ready` while hanging on real requests, and restore connectivity so `curl -s http://localhost:30092/balance` returns `ledger-ok: db-row-ok`.
Don't solve it by deleting every NetworkPolicy: `ledger-api` should keep an egress policy, allowing only what it needs.

<details>
<summary>Hint 1: Call the pod directly, then look at policies</summary>
<pre><code>POD_IP=$(kubectl get pod -n payments -l app=ledger-api -o jsonpath='{.items[0].status.podIP}')
kubectl run net-diag --rm -it --restart=Never -n payments --image=curlimages/curl -- curl -m 5 -i http://$POD_IP:8080/balance
kubectl run net-diag2 --rm -it --restart=Never -n payments --image=curlimages/curl -- curl -s -i http://$POD_IP:8080/healthz
kubectl get networkpolicy -n payments -o yaml</code></pre>
<code>/healthz</code> answers instantly but <code>/balance</code> hangs. What does that tell you about what the health check proves?
</details>

<details>
<summary>Hint 2: Root cause</summary>
<code>/healthz</code> returns <code>200</code> from memory, so readiness never notices the problem. NetworkPolicy <code>ledger-api-egress</code> selects <code>ledger-api</code> with <code>policyTypes: [Egress]</code> and no egress rules, which drops <b>all</b> outbound traffic: first DNS lookups for <code>postgres-db</code> (so the request hangs), and TCP 5432 behind it.
</details>

<details>
<summary>Solution</summary>
Allow only what the app needs: DNS and TCP 5432 to <code>postgres-db</code>.
<pre><code>cat &lt;&lt;'EOF' | kubectl apply -f -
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
curl -s http://localhost:30092/balance</code></pre>
</details>
