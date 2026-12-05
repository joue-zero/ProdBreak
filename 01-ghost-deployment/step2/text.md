### Incident Ticket #102
CI ran `kubectl apply` for `checkout` v2 and exited `0`. Users still only get `checkout-service: v1.0.0 (OLD)`.

**Goal:** find out why the rollout stalled and fix it so the `checkout` Deployment finishes rolling out and `http://localhost:30081` serves only `v2.0.0 (NEW)`.
Keep the readiness probe. Removing the safety net is not a fix.

<details>
<summary>Hint 1: Rollout state and pod readiness</summary>
<pre><code>kubectl get pods -n checkout -o wide
kubectl rollout status deployment/checkout -n checkout --timeout=5s
kubectl describe pod -n checkout -l release=v2</code></pre>
Look at the pod's <code>READY</code> column and the Events section.
</details>

<details>
<summary>Hint 2: Root cause</summary>
The v2 pod fails its readiness probe (<code>/readyz</code> returns 404). With <code>maxUnavailable: 0</code> Kubernetes will not remove a healthy v1 pod until a v2 pod is Ready, so the v1 pods keep serving and the rollout hangs. Read the container's startup script (<code>kubectl get deploy checkout -n checkout -o yaml</code>) to see what v2 needs before it creates <code>/readyz</code>.
</details>

<details>
<summary>Solution</summary>
v2 only reports ready when <code>FEATURE_FLAG_URL</code> is set:
<pre><code>kubectl set env deployment/checkout -n checkout FEATURE_FLAG_URL=http://flags.internal
kubectl rollout status deployment/checkout -n checkout
for i in 1 2 3 4; do curl -s http://localhost:30081; done</code></pre>
</details>
