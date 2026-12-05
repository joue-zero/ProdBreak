### Incident Ticket #104
Platform promoted a new build to the `nginx:stable-alpine` tag. CI ran `kubectl rollout restart deployment/checkout-cached` and went green. The pod is fresh (`AGE` is seconds), `1/1 Running`, but the server is still the **old build**:

```
curl -sI http://localhost:30083 | grep -i '^server'
```
shows `nginx/1.24.x`. The current `stable-alpine` is a much newer nginx.

**Goal:** make `checkout-cached` actually run the current build, and change the Deployment so a restart can never silently reuse a stale local image again.

<details>
<summary>Hint 1: What did the kubelet actually do?</summary>
<pre><code>kubectl describe pod -n checkout -l app=checkout-cached | grep -iE 'image|pulled|present'
kubectl get pod -n checkout -l app=checkout-cached -o wide
kubectl get pod -n checkout -l app=checkout-cached -o jsonpath='{.items[0].status.containerStatuses[0].imageID}{"\n"}'</code></pre>
Read the pod Events carefully. Did it pull anything?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The event says <code>Container image "nginx:stable-alpine" already present on machine</code>. With <code>imagePullPolicy: IfNotPresent</code> the kubelet looks the <i>tag</i> up in its local cache and never asks the registry whether the tag moved. You can see the cached copy on the node that runs the pod (use <code>ssh &lt;node&gt;</code> if it is not the one you are on):
<pre><code>crictl images --digests | grep nginx</code></pre>
Two tags (<code>1.24-alpine</code> and <code>stable-alpine</code>) share one digest.
</details>

<details>
<summary>Solution</summary>
Make the kubelet check the registry on every start (<code>Always</code>). Changing the pod template also triggers a new rollout. Even better in real life: deploy by immutable digest (<code>nginx@sha256:...</code>) so there is no tag to go stale.
<pre><code>kubectl patch deployment checkout-cached -n checkout --type=json \
  -p='[{"op":"replace","path":"/spec/template/spec/containers/0/imagePullPolicy","value":"Always"}]'
kubectl rollout status deployment/checkout-cached -n checkout
curl -sI http://localhost:30083 | grep -i '^server'</code></pre>
</details>
