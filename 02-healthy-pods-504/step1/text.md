### Incident Ticket #201
Users calling the ledger report endpoint (`http://localhost:30091/report`) get `504 Gateway Time-out` after about 2 seconds, yet `kubectl get pods -n payments` shows everything `1/1 Running`.

**Goal:** work out whether the pod or the gateway is at fault, then fix it so `curl -s http://localhost:30091/report` returns `report-generated: 200 OK`. You can't make the report faster, because it's a legitimately slow job.

<details>
<summary>Hint 1: Gateway logs, then bypass the gateway</summary>
<pre><code>kubectl logs -n payments deployment/payments-gateway
POD_IP=$(kubectl get pod -n payments -l app=report-api -o jsonpath='{.items[0].status.podIP}')
kubectl run curl-test --rm -it --restart=Never -n payments --image=curlimages/curl -- \
  curl -s -w "\nTime: %{time_total}s\n" http://$POD_IP:8080/report</code></pre>
What does the gateway say, and how long does the pod really take?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The pod answers correctly in ~4 s. The gateway's config sets <code>proxy_read_timeout 2s</code>, so nginx abandons the request and returns 504 while the app is still working (and will log a perfectly good <code>200</code>).
</details>

<details>
<summary>Solution</summary>
Raise the read timeout above the endpoint's real latency, then restart the gateway (the config is mounted with <code>subPath</code>, so it won't hot-reload):
<pre><code>kubectl create configmap payments-gateway-conf -n payments --from-literal=nginx.conf='events {}
http {
  server {
    listen 80;
    location / {
      proxy_pass http://report-api-svc.payments.svc.cluster.local;
      proxy_connect_timeout 5s;
      proxy_read_timeout 10s;
    }
  }
}' --dry-run=client -o yaml | kubectl apply -f -

kubectl rollout restart deployment/payments-gateway -n payments
kubectl rollout status deployment/payments-gateway -n payments
curl -s http://localhost:30091/report</code></pre>
</details>
