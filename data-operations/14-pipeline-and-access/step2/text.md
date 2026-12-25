### Incident Ticket #1402
10:20. Sara joined the cards team on Sunday. *"I can't open the card transactions table."* That is all she wrote.

**Goal:** as Sara, `bank-db -c 'SELECT count(*) FROM cards.transactions'` returns 500, with exactly the access that was approved.

- `su - sara` makes you Sara. Her Kerberos password in this lab is `sara-lab-pass`.
- `bank-dba` opens the database as the administrator.
- The data owner's approval is in `/opt/prodbreak/approval.txt`.

There are **two** walls here, one after the other. Kerberos is real. PostgreSQL groups stand in for Ranger, which is too big for this VM.

<details>
<summary>Hint 1: Where to look</summary>
<pre><code>su - sara
bank-db -c 'SELECT count(*) FROM cards.transactions'   # read the exact error
klist                                                  # what does her ticket say?
date</code></pre>
Ask first: is the system saying "I don't know who you are", or "I know you, and no"?
</details>

<details>
<summary>Hint 2: How to read what you see</summary>
The first error is about identity: <code>Ticket expired</code>. A Kerberos ticket is like a wristband at an event. It proves who you are, and it stops working after a while. Get a new one, still as Sara:
<pre><code>kinit
klist
bank-db -c 'SELECT count(*) FROM cards.transactions'</code></pre>
Now the message is different: <code>permission denied</code>. That is progress. The database knows exactly who she is, and the answer is no. Go back to root (<code>exit</code>) and see how the server recorded both attempts:
<pre><code>grep sara /opt/prodbreak/logs/postgres.log | tail -n 6</code></pre>
</details>

<details>
<summary>Hint 3: Root cause</summary>
Who may read the table, and which groups is Sara in?
<pre><code>bank-dba -c '\dp cards.*'      # r = read
bank-dba -c '\drg'            # who is a member of what
cat /opt/prodbreak/approval.txt</code></pre>
The table is open to the group <code>cards_analysts</code>. Sara is still in <code>loans_analysts</code> from her old job. The rule is fine, her membership is out of date.
</details>

<details>
<summary>Solution</summary>
Change the group membership, exactly as approved, including the access she should lose:
<pre><code>bank-dba -c "GRANT cards_analysts TO sara" -c "REVOKE loans_analysts FROM sara"
su - sara -c "bank-db -c 'SELECT count(*) FROM cards.transactions'"</code></pre>
Tempting and wrong: making her a superuser, or granting her the table personally. Both work today, and nobody remembers them in a year. Test as the user, never with your own admin account.
</details>
