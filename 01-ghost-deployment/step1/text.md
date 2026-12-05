### Incident Ticket #101
The release team deployed `checkout-v2` in namespace `checkout`. `kubectl get pods -n checkout` shows both `checkout-v2` pods `1/1 Running`, yet users calling `http://localhost:30081` still get `checkout-service: v1.0.0 (OLD)`.

**Goal:** make `http://localhost:30081` serve **only** `checkout-service: v2.0.0 (NEW)`.

<details>
<summary>Hint 1: Where to look first</summary>
Are the v2 pod IPs actually behind the Service?
<pre><code>kubectl get pods -n checkout -o wide --show-labels
kubectl get endpoints checkout-svc -n checkout
kubectl describe svc checkout-svc -n checkout</code></pre>
</details>

<details>
<summary>Hint 2: Root cause</summary>
<code>checkout-svc</code> selects <code>version: v1</code>. A Service only routes to pods whose labels match its selector, so the <code>version: v2</code> pods are never added to its Endpoints, however healthy they are.
</details>

<details>
<summary>Solution</summary>
Point the selector at v2:
<pre><code>kubectl patch svc checkout-svc -n checkout -p '{"spec":{"selector":{"app":"checkout","version":"v2"}}}'
for i in 1 2 3 4; do curl -s http://localhost:30081; done</code></pre>
</details>
