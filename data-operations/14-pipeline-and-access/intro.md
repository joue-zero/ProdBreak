# Lab 14: Missing Data and Denied Access

### The Interview Prompt
> *"The morning report is empty. How do you find out where the data got lost?"*
>
> *"A user can't read a table. How do you find out why?"*

### Concept primer (3 minutes)
**Data travels in stages.** When a report is wrong, find the last stage that still has the right data. The problem sits between that stage and the next one.

![Find the last good stage](https://raw.githubusercontent.com/joue-zero/ProdBreak/main/data-operations/14-pipeline-and-access/assets/stages.png)

**"Access denied" is two questions:**

| Question | Name | On a Cloudera platform | Typical error |
|:--|:--|:--|:--|
| Who are you? | Authentication | Kerberos (`kinit`, `klist`) | `Ticket expired`, `GSS initiate failed` |
| What may you do? | Authorization | Ranger policies and groups | `Permission denied: user [x] does not have [SELECT]` |

If the error message knows the user's name and still says no, the first question is already answered.

### Your Mission
You support the data platform of Nile Bank (invented). Files and logs are in `/opt/prodbreak/`.

Wait for **Incident loaded** in each step, then click **Check** when you think it's fixed. Try before you open a hint: the hints go from "where to look" to the full solution.
