"""Beat list for the lab 09 video."""
BEATS = []
def B(scene, say, kind, **kw):
    BEATS.append(dict(scene=scene, say=say, kind=kind, **kw))

B("intro",
  "Users get five hundred Internal Server Error, but the proxy, the network and the process all look fine. How do you find the cause? "
  "That's the interview question behind lab nine. In this video we solve all four incidents in the lab, with the real commands and the real output.",
  "title")
B("concept",
  "Every other five xx in this series was about the path to the app. A five hundred is different. The proxy did its job perfectly: it forwarded the request and relayed a valid reply. "
  "So the proxy's logs won't help much. The app itself said no.",
  "anatomy")
B("concept",
  "The status code carries no detail, by design. The detail is in the app's log, usually as a stack trace. So the investigation is: find the traceback, read its last line, then ask what changed. "
  "Almost every five hundred is one of five things: configuration, a dependency, permissions, the data or schema, or the code itself.",
  "anatomy")
# ---- case 1
c = 0
B("case1",
  "Incident one. Right after today's release, the pay endpoint returns five hundred. The home page is fine, and so is every other endpoint. The release notes say only: refactored payment client, no config changes needed.",
  "ticket", case=c)
B("case1", "First, the golden rule: same five hundred through the proxy and straight to the app, so it's the app itself. And only slash pay fails; the home page is a two hundred.",
  "term", case=c, cmd=0, callouts=[("via proxy: 500", "through the proxy"), ("direct:    500", "same 500, direct"), ("home page:  200", "the rest is fine")])
B("case1", "Now the app's log, from the bottom. The last line of the traceback names the problem: KeyError, PAYMENTS API KEY. A variable the code asked for and didn't find.",
  "term", case=c, cmd=1, callouts=[("KeyError", "the last line names it")])
B("case1", "Compare the name in the code with the names in the env file. The code asks for PAYMENTS, plural. The env file only defines PAYMENT, singular: the old name. No config changes needed was wrong. "
  "It only fails on slash pay, because that's the only path that reads it, at request time.",
  "term", case=c, cmd=2, callouts=[("PAYMENTS_API_KEY", "the code wants plural"), ("PAYMENT_API_KEY=sk", "the file has singular")])
B("case1", "Fix the name in the env file and restart the app, because environment variables are read at process start. Pay answers payment ok.",
  "term", case=c, cmd=3, callouts=[("payment-ok", "fixed")])
# ---- case 2
c = 1
B("case2",
  "Incident two. The orders endpoint returns five hundred; the home page works. The nginx logs are spotless. The DBA says: we upgraded the database last night, it's healthy, I can see it running. Don't touch the database.",
  "ticket", case=c)
B("case2", "Five hundred on orders, two hundred on the home page.",
  "term", case=c, cmd=0, callouts=[("via proxy: 500", "orders fails"), ("home page:  200", "home is fine")])
B("case2", "And nginx's access log looks clean. It got a valid reply from the app, a five hundred, and relayed it. That's why the proxy logs say nothing.",
  "term", case=c, cmd=1, callouts=[("GET /orders", "relayed as is")])
B("case2", "The app's log ends with a URLError: connection refused. The app tried to reach something that wasn't listening. The same refused idea as the five oh two lab, one hop deeper, and this time the app caught the error and answered five hundred.",
  "term", case=c, cmd=2, callouts=[("Connection refused", "the dependency hop")])
B("case2", "What is the app trying to reach? Its config says DB port fifty four thirty two. But the database is really listening on fifty four thirty three. The upgrade moved it.",
  "term", case=c, cmd=3, callouts=[("DB_PORT=5432", "config says 5432"), ("127.0.0.1:5433", "actually listening here")])
B("case2", "Fix the config, not the database. Restart the app, and orders returns three rows.",
  "term", case=c, cmd=4, callouts=[("3 rows", "fixed")])
# ---- case 3
c = 2
B("case3",
  "Incident three. Customers can browse, but checkout fails with a five hundred. Every GET is fine. The developer says: it works perfectly on my machine. They run the app as root. In production it runs as the unprivileged user pbapp. Running it as root is not a fix.",
  "ticket", case=c)
B("case3", "The GET works, the POST to checkout fails. Only the request that writes breaks.",
  "term", case=c, cmd=0, callouts=[("GET  /          -> 200", "reads work"), ("POST /checkout  -> 500", "writes fail")])
B("case3", "The traceback ends in PermissionError: permission denied, on the receipts log file in the data directory.",
  "term", case=c, cmd=1, callouts=[("PermissionError", "the last line")])
B("case3", "Who is the process running as, and who owns the directory it writes into? The app runs as pbapp. The data directory is owned by root, mode seven five five, so only root may create files there. "
  "As root, permissions are never checked, which is why it works on the developer's machine.",
  "term", case=c, cmd=2, callouts=[("pbapp", "unprivileged user"), ("root root", "owned by root")])
B("case3", "Give the service user ownership of the one directory it needs, least privilege. No restart, because permissions are checked at every write. Checkout returns receipt saved.",
  "term", case=c, cmd=3, callouts=[("receipt-saved", "fixed")])
# ---- case 4
c = 3
B("case4",
  "Incident four. After the deploy, the order detail page returns five hundred, while the order list still works. The new release adds a discount to each order. The team confirms: the migration is in the repo. Keep the new code; the fix is on the data side.",
  "ticket", case=c)
B("case4", "The list works, the detail page fails.",
  "term", case=c, cmd=0, callouts=[("/orders    -> 200", "list works"), ("/orders/1  -> 500", "detail fails")])
B("case4", "The traceback ends in sqlite OperationalError: no such column, discount.",
  "term", case=c, cmd=1, callouts=[("no such column: discount", "the last line")])
B("case4", "Compare code and database. The new code selects the discount column. The table has no such column. And there is a migration file for it, number zero zero two. Nobody applied it. "
  "The list endpoint doesn't select that column, so it kept working.",
  "term", case=c, cmd=2, callouts=[("total, discount", "the code wants it"), ("002_add_discount.sql", "never applied")])
B("case4", "Apply the pending migration, and the detail page returns the order with its discount. The process fix: migrations run before the new code gets traffic, and they're backward compatible.",
  "term", case=c, cmd=3, callouts=[("discount=5", "fixed")])
# ---- recap
B("recap",
  "So, five hundred. The app was reached and failed internally, so find the traceback and read its last line. Then ask what changed. "
  "Config: a renamed variable. A dependency: the database moved. Permissions: works as root, fails as the service. And schema: code shipped before the migration. Next lab: containers are just processes.",
  "recap")
