# Lab 14: Missing Data and Denied Access

> **Interview prompts:** *"The morning report is empty. Where did the data get lost?"* and *"A user can't read a table. Why?"*

**Run it:** open the scenario on Killercoda (single Ubuntu VM). Two cases, each with three hints and a solution.

## 60-second answer
"For missing data I follow the pipeline from the source and look for the last stage where the numbers are right. The fault is between that and the next one. After fixing the cause I rerun only the missing day, in overwrite mode so it's safe to repeat, and compare counts and totals with the source. For access problems I separate authentication from authorization. A Kerberos error means the user couldn't prove who they are. If the system names the user and denies them, I look at the policy and their groups, and I change access only with the data owner's approval."

## What each case teaches
| Case | Failure | Root cause | The quick fix that comes back |
|------|---------|-----------|-------------------------------|
| 1 | Yesterday missing in the report | Connection leak in another app, so the extract was refused | Restarting the leaking app only; rerunning in append mode |
| 2 | "I can't open the table" | Expired ticket, then an outdated group | Superuser, or a personal grant |

## The same thing on Oracle and Cloudera
| In this lab | In a bank |
|:--|:--|
| `pg_stat_activity` | Oracle `v$session` |
| `max_connections`, "remaining connection slots are reserved" | Oracle `processes`, `ORA-00020: maximum number of processes exceeded` |
| Folder `lake/atm/dt=...` | HDFS path `/lake/atm/dt=...`, `hdfs dfs -ls` |
| `extract_atm.sh`, `load_atm.sh` | Informatica, Spark or Sqoop jobs with a scheduler |
| PostgreSQL role membership | Directory groups plus a Ranger policy |
| `logs/postgres.log` | Ranger audit log |
| `kinit`, `klist` | The same commands |

## Follow-up traps
- **Why not run the report on the source database?** Heavy queries compete with customers' transactions, and the source lacks history and data from other systems.
- **The counts match. Is the data right?** Not proven. Compare sums too, and a few sample rows.
- **Many idle connections: always a leak?** No. Apps keep a pool on purpose. A number that only grows is a leak.
- **A service account, not a person, has the expired ticket?** Services use a keytab instead of a password. Check that the keytab is valid (`klist -kt`) and that something renews the ticket.
- **Kerberos fails although the password is right?** Check the clock. By default, more than 5 minutes of difference is refused.

## Lab honesty
PostgreSQL stands in for Oracle, and for Ranger's rules, because the real ones don't fit on this VM. The Kerberos server, tickets and errors are real.
