#!/bin/bash
dba() { psql -At -h /tmp -p 5433 -U postgres -d bank -c "$1" 2>&1; }
su - sara -c "klist -s" 2>/dev/null || { echo "Sara has no valid Kerberos ticket (su - sara, then klist)."; exit 1; }
OUT=$(su - sara -c "bank-db -At -c 'SELECT count(*) FROM cards.transactions'" 2>&1)
[ "$OUT" = "500" ] || { echo "Sara still cannot read the table: $OUT"; exit 1; }
[ "$(dba "SELECT rolsuper FROM pg_roles WHERE rolname='sara'")" = "f" ] || { echo "Sara is a superuser now. That opens every table in the bank."; exit 1; }
[ "$(dba "SELECT count(*) FROM pg_auth_members WHERE member='sara'::regrole AND roleid='cards_analysts'::regrole")" = "1" ] || { echo "She can read it, but not through the group cards_analysts. The approval says how."; exit 1; }
[ "$(dba "SELECT count(*) FROM information_schema.role_table_grants WHERE grantee IN ('sara','PUBLIC') AND table_schema IN ('cards','loans')")" = "0" ] || { echo "Remove the personal or PUBLIC grant on the table. Access should come from the group only."; exit 1; }
[ "$(dba "SELECT has_table_privilege('sara','loans.contracts','SELECT')")" = "f" ] || { echo "Sara can still read loans data. The approval asks for that to end."; exit 1; }
grep -qE '^host.*gss' /opt/prodbreak/pg/pg_hba.conf || { echo "Kerberos login was switched off. Put the gss line back in pg_hba.conf."; exit 1; }
