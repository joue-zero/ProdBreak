### Incident Ticket #103
`checkout-stable` (v1) and `checkout-canary` (v2) are both running and both Services have endpoints. Traffic enters through the edge router at `http://localhost:30082`, and 100% of it still lands on `v1.0.0 (STABLE)`.

**Goal:** promote the canary so **all** traffic through `http://localhost:30082` is served by `checkout-service: v2.0.0 (CANARY)`. Keep the traffic flowing through the `edge-router`.

<details>
<summary>Hint 1: Trace the gateway path</summary>
<pre><code>kubectl get svc,deploy,cm -n checkout
kubectl get cm edge-router-conf -n checkout -o yaml</code></pre>
What does the router believe its backends are?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The router's nginx config only lists <code>checkout-stable-svc</code> as an upstream, so the canary can never receive traffic. And once you edit the ConfigMap, remember that a ConfigMap mounted with <code>subPath</code> is <b>not</b> updated in a running pod, and nginx only reads its config at start or reload.
</details>

<details>
<summary>Solution</summary>
Point the upstream at the canary, then restart the router:
<pre><code>kubectl create configmap edge-router-conf -n checkout --from-literal=nginx.conf='events {}
http {
  upstream checkout_backend {
    server checkout-canary-svc.checkout.svc.cluster.local:80;
  }
  server {
    listen 80;
    location / {
      proxy_pass http://checkout_backend;
    }
  }
}' --dry-run=client -o yaml | kubectl apply -f -

kubectl rollout restart deployment/edge-router -n checkout
kubectl rollout status deployment/edge-router -n checkout
for i in 1 2 3 4; do curl -s http://localhost:30082; done</code></pre>
</details>
