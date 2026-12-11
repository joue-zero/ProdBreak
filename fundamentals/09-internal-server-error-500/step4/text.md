### Incident Ticket #904
After the deploy, the order detail page `http://localhost:8080/orders/1` returns `500 Internal Server Error`, while the order *list* `http://localhost:8080/orders` still works. The new release adds a "discount" to each order. The team confirms: *"The migration is in the repo."* The database is a local file, `/opt/prodbreak/orders.db`.

**Goal:** make `curl -s http://localhost:8080/orders/1` return the order with its discount (`discount=5`). Keep the new code: the fix is on the data side, not reverting the release.

<details>
<summary>Hint 1: Read the error, then compare code and database</summary>
<pre><code>tail -n 6 /opt/prodbreak/logs/app.log
grep -n -i discount /opt/prodbreak/app.py
sqlite3 /opt/prodbreak/orders.db ".schema orders"
ls /opt/prodbreak/migrations/</code></pre>
What column does the traceback complain about? Does the table have it? Is there a migration file for it, and has anyone applied it?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The traceback ends in <code>sqlite3.OperationalError: no such column: discount</code>. The new code runs <code>SELECT ..., discount FROM orders</code>, but the table was never altered: <code>migrations/002_add_discount.sql</code> exists in the repo and was <b>never applied</b> to this database. The list endpoint doesn't select that column, so it still works. This is a deploy-ordering failure: code shipped before the schema it depends on.
</details>

<details>
<summary>Solution</summary>
Apply the pending migration, then re-check:
<pre><code>sqlite3 /opt/prodbreak/orders.db &lt; /opt/prodbreak/migrations/002_add_discount.sql
curl -s http://localhost:8080/orders/1</code></pre>
Process fix: migrations run <b>before</b> the new code receives traffic, as a gated deploy step, and the change is backward compatible (adding a nullable column with a default) so old and new code can both run during a rolling deploy.
</details>
