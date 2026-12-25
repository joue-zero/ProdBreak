### Incident Ticket #1401
08:05. *"The cash report is empty for yesterday. The meeting is at 9."* Every night one job copies ATM withdrawals from the core database to the lake, and a second one loads them into the warehouse.

**Goal:** make `/opt/prodbreak/bin/cash-report` show the right numbers for all five days, and make sure tonight works too.

| Stage | Where | How to look |
|:--|:--|:--|
| Core database | table `atm_txn` | `core-db -c "SELECT ..."` |
| Extract job | `bin/extract_atm.sh` | `logs/extract_atm.log` |
| Lake | `lake/atm/dt=<day>/` | `ls`, `wc -l` |
| Load job | `bin/load_atm.sh` | `logs/load_atm.log` |
| Warehouse | table `atm_withdrawals` | `dw-db -c "SELECT ..."` |

PostgreSQL stands in for Oracle here, because Oracle is too big for this VM. The thinking is the same, and the notes list the Oracle names.

<details>
<summary>Hint 1: Where to look</summary>
<pre><code>cd /opt/prodbreak
bin/cash-report
core-db -c "SELECT txn_time::date AS day, count(*), sum(amount) FROM atm_txn GROUP BY 1 ORDER BY 1"
ls -l lake/atm/</code></pre>
Walk from the source to the report. Where is the last place that still has yesterday?
</details>

<details>
<summary>Hint 2: How to read what you see</summary>
The source has yesterday, and the lake does not. Only one thing sits between those two:
<pre><code>cat logs/extract_atm.log
cat logs/load_atm.log</code></pre>
The load job's error is only a consequence. The extract job was refused by the database: every connection slot was taken. Who has them?
<pre><code>core-db -c "SHOW max_connections"
core-db -c "SELECT usename, state, count(*) FROM pg_stat_activity WHERE usename IS NOT NULL GROUP BY 1, 2 ORDER BY 3 DESC"</code></pre>
</details>

<details>
<summary>Hint 3: Root cause</summary>
The loans app holds 27 connections and all of them are <code>idle</code>. It opens one per request and never gives it back: a <b>connection leak</b>. Restarting the app frees them, but watch the number for ten seconds afterwards.
<pre><code>cat loans.conf
tail -n 3 logs/loans_app.log</code></pre>
</details>

<details>
<summary>Solution</summary>
First stop the leak, then rerun yesterday. Look at the scripts before you run them: the default mode is <code>append</code>, so running one twice counts every withdrawal twice. <code>overwrite</code> replaces the day, so you can repeat it safely.
<pre><code>cd /opt/prodbreak
sed -i 's/^CLOSE_CONNECTIONS=.*/CLOSE_CONNECTIONS=true/' loans.conf
loans-ctl restart
DAY=$(date -d yesterday +%F)
bin/extract_atm.sh --date $DAY --mode overwrite
bin/load_atm.sh --date $DAY --mode overwrite
bin/cash-report</code></pre>
Compare the count and the sum with the source before you tell anyone it is fixed. "The job succeeded" and "the data is right" are two different statements.
</details>
