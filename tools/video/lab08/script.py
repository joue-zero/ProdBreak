"""Beat list for the lab 08 video."""
BEATS = []
def B(scene, say, kind, **kw):
    BEATS.append(dict(scene=scene, say=say, kind=kind, **kw))

B("intro",
  "Users get five oh four Gateway Timeout, but the app looks healthy. Walk me through your troubleshooting flow. "
  "That's the interview question behind lab eight. In this video we solve all four incidents in the lab, with the real commands and the real output.",
  "title")
B("concept",
  "A five oh four is the third member of the family, and the most misunderstood. A five oh two means a broken answer. A five oh three means nowhere to send the request. "
  "A five oh four means a stopwatch fired: somebody ran out of patience.",
  "anatomy")
B("concept",
  "So the questions are: which timer fired, how long did it wait, and what was the other side doing during that time? "
  "Compare the time through the proxy with the time straight to the app. The timeout is often a symptom, and the cause sits one step further.",
  "anatomy")
# ---- case 1
c = 0
B("case1",
  "Incident one. Users calling the report endpoint get five oh four after about two seconds. The app is running, shows no errors, and its own log says the requests returned two hundred. "
  "The report is legitimately slow, so you can't make it faster.",
  "ticket", case=c)
B("case1", "Time it both ways. Through the proxy: five oh four, in two seconds. Directly to the app: two hundred, in four seconds. The app really takes four seconds, and the proxy gives up at exactly two.",
  "term", case=c, cmd=0, callouts=[("via proxy: 504", "dies at 2 seconds"), ("direct:    200", "really takes 4")])
B("case1", "nginx's error log: upstream timed out, while reading response header. It waited for the app's answer, and its timer ran out.",
  "term", case=c, cmd=1, callouts=[("upstream timed out", "the timer fired")])
B("case1", "And the app's own log happily says two hundred. It finished the work, for a client that had already left.",
  "term", case=c, cmd=2, callouts=[("200", "nobody received this")])
B("case1", "The config: proxy read timeout, two seconds. Shorter than the endpoint's real latency.",
  "term", case=c, cmd=3, callouts=[("proxy_read_timeout 2s", "shorter than 4s")])
B("case1", "Raise it to ten seconds, above the real latency, reload, and the report comes back with a two hundred.",
  "term", case=c, cmd=4, callouts=[("200", "fixed")])
# ---- case 2
c = 1
B("case2",
  "Incident two. Intermittent five oh fours on the fast endpoint, which normally answers instantly. The report endpoint is slow by design, and an internal nightly job hits it constantly, straight at the app. "
  "Last time someone raised the proxy timeout to thirty seconds: the five oh fours stopped, but the whole site felt sluggish. The fast endpoint must answer quickly while the batch job keeps running.",
  "ticket", case=c)
B("case2", "Through the proxy, the fast endpoint mostly answers instantly, but sometimes it takes a second, and one request gets a five oh four after two seconds.",
  "term", case=c, cmd=0, callouts=[("504", "timed out"), ("in 0.998", "waited in a queue")])
B("case2", "nginx logged the same timeout. Notice the request is for slash, the instant endpoint.",
  "term", case=c, cmd=1, callouts=[("upstream timed out", "the same timer")])
B("case2", "Now straight to the app. An endpoint that should take a millisecond sometimes takes three seconds. The app isn't broken. It's busy with the slow job, and these requests wait in line.",
  "term", case=c, cmd=2, callouts=[("-> 2.9", "waiting behind the batch job")])
B("case2", "The settings file says WORKERS equals one. The app handles one request at a time: a one-lane road with a slow truck in front. Raising the proxy timeout would just make people wait longer in the queue.",
  "term", case=c, cmd=3, callouts=[("WORKERS=1", "one lane")])
B("case2", "Give the app concurrency: eight workers, restart, and the fast endpoint answers in about a millisecond, even with the batch job running.",
  "term", case=c, cmd=4, callouts=[("in 0.001", "fast again")])
# ---- case 3
c = 2
B("case3",
  "Incident three. The export endpoint returns five oh four after about three seconds. The platform team swears: the edge proxy's timeout is a generous sixty seconds, so it can't be us. "
  "There are two nginx layers in front of the app: an edge and a gateway. The export legitimately takes about five seconds.",
  "ticket", case=c)
B("case3", "Time every layer. The edge and the gateway both return five oh four after three seconds. The app, directly, returns two hundred after five.",
  "term", case=c, cmd=0, callouts=[("port 8080: 504", "edge"), ("port 8081: 504", "gateway"), ("port 3000: 200", "5 seconds of real work")])
B("case3", "The edge's access log: upstream status five oh four. The edge got a five oh four from the gateway and just relayed it. It's the messenger, not the culprit.",
  "term", case=c, cmd=1, callouts=[("upstream_status=504", "relayed from the gateway")])
B("case3", "The timeouts side by side: edge sixty seconds, gateway three. The gateway's timer fired, because the app needs five. The edge's generous sixty never mattered.",
  "term", case=c, cmd=2, callouts=[("gateway.conf:12", "3s < 5s of work")])
B("case3", "Raise the gateway above the app's work time, and keep it below the edge: thirty seconds. Now the export succeeds. The rule: app work, then gateway, then edge, in increasing order.",
  "term", case=c, cmd=3, callouts=[("edge: 200", "fixed")])
# ---- case 4
c = 3
B("case4",
  "Incident four. The orders endpoint returns five oh four after five seconds, and so does calling the app directly: it just hangs. The app is healthy and the CPU is idle. "
  "The database process is up, and the app log shows it started a query but never finished. Fix it without restarting the app or the database.",
  "ticket", case=c)
B("case4", "Five oh four after five seconds, as reported.",
  "term", case=c, cmd=0, callouts=[("504", "5 seconds")])
B("case4", "The app log: querying db, and then nothing. It's waiting for the database, with no timeout of its own.",
  "term", case=c, cmd=1, callouts=[("querying db", "started, never finished")])
B("case4", "The database log tells you who is responsible: a session holds the lock. Take the source port from that line.",
  "term", case=c, cmd=2, callouts=[("holds the lock", "the culprit session")])
B("case4", "Find which process owns the other end of that connection, with ss dash tnp. A python process, with a process ID.",
  "term", case=c, cmd=3, callouts=[("pid=", "who owns this port")])
B("case4", "Look at that process. It's a migration script. It opened a transaction, took a lock, and never finished.",
  "term", case=c, cmd=4, callouts=[("migration.py", "a stuck migration")])
B("case4", "Kill the stuck migration. The database releases its lock when the session disconnects, the queued queries run, and the orders come back. No restart of the app or the database.",
  "term", case=c, cmd=5, callouts=[("3 rows", "fixed")])
# ---- recap
B("recap",
  "So, five oh four. A stopwatch fired, so ask which one. A proxy timer shorter than the real work: raise it, above the work. A saturated app with one worker: add concurrency. "
  "A stack of timeouts: order them app, then gateway, then edge. And a hung dependency: find who holds the lock. Next lab: internal server error, five hundred.",
  "recap")
