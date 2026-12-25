# Incident Resolved: Lab 14 Complete

1. **The empty report:** the source had the data and the lake didn't, so only the extract job could be guilty. It had been refused because another app leaked connections. You stopped the leak and reran the day in **overwrite** mode, so nothing was counted twice.
2. **Access denied, twice:** first the ticket had expired (*who are you?*), then a group was missing (*what may you do?*). You changed the group, as approved, and took away the old access.

### What to take with you
- **Find the last good stage.** It saves you from reading the logs of jobs that never had a chance.
- **Compare counts and sums** with the source before you say "fixed".
- **A rerun must be safe to repeat.** The word for that is *idempotent*.
- **When the error message changes, you made progress.** Read it again from the start.
- **Access goes through groups and an owner's approval,** never through a favour.

### Interview soundbite
> *"For missing data I follow the pipeline from the source and look for the last stage where the numbers are right. The fault is between that and the next one, so I read that one job's log. After fixing the cause I rerun only the missing day, in overwrite mode, and compare row counts and totals with the source. For access problems I first separate authentication from authorization. A Kerberos error means the user couldn't prove who they are, so I check klist. If the system names the user and denies them, I look at the policy and their groups, and I change access only with the data owner's approval."*
