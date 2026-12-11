"""Beat list for the lab 04 video."""
BEATS = []
def B(scene, say, kind, **kw):
    BEATS.append(dict(scene=scene, say=say, kind=kind, **kw))

B("intro",
  "A client can't connect to a service. How do you tell connection refused from connection timed out from connection reset, and what does each one tell you? "
  "That's the interview question behind lab four. In this video we solve all four incidents in the lab, with the real commands and the real output.",
  "title")
B("concept",
  "Every error so far started after a connection was made. This lab is about the moment before: the TCP handshake. "
  "The client sends a SYN. If something is listening, it answers, and you're connected. When that fails, how it fails is the clue. "
  "Refused: the host answers at once with a reset. Timeout: silence. Reset: you connected, and then something killed the connection.",
  "handshake")
B("concept",
  "So speed is the first clue. Refused is instant, and it proves the host is up but nothing is listening at that address. "
  "A timeout makes you wait, because packets are vanishing. A reset comes after you've connected, so something said no. "
  "And one golden rule: test from where the client is, then from the server itself.",
  "symptoms")
# ---- case 1
c = 0
B("case1",
  "Incident one. The orders service was moved to this host. Clients get connection refused the instant they call it. "
  "The owner says: I'm looking at it right now, it's running and answering.",
  "ticket", case=c)
B("case1", "First, from the server itself. Localhost works: two hundred.",
  "term", case=c, cmd=0, callouts=[("localhost: 200", "works locally")])
B("case1",
  "Now from the machine's real address. It fails instantly: failed to connect after zero milliseconds. Instant means the host answered, and nothing is listening at that address.",
  "term", case=c, cmd=1, callouts=[("after 0 ms", "instant = refused")])
B("case1",
  "ss with l, t, n, p shows the listener. Look at the address: one twenty-seven dot zero dot zero dot one. The app listens on loopback only, so connections to the real address are refused.",
  "term", case=c, cmd=2, callouts=[("127.0.0.1:8080", "loopback only")])
B("case1", "The config says why: BIND equals one twenty-seven dot zero dot zero dot one.",
  "term", case=c, cmd=3, callouts=[("BIND=127.0.0.1", "the cause")])
B("case1",
  "Bind to all interfaces and restart, and it answers. In production, prefer the specific private address, because zero dot zero dot zero dot zero exposes the port on every interface.",
  "term", case=c, cmd=4, callouts=[("200 OK", "fixed")])
# ---- case 2
c = 1
B("case2",
  "Incident two. After a security hardening change last night, clients just hang, and then give up with connection timed out. "
  "The owner is sure the app is fine: it works on localhost, and the process is up.",
  "ticket", case=c)
B("case2", "Localhost works. The app really is healthy.",
  "term", case=c, cmd=0, callouts=[("localhost: 200", "the app is fine")])
B("case2",
  "From the real address: nothing for five seconds, then timed out. No reply at all. A refusal would have been instant. This silence means packets are being dropped on the way.",
  "term", case=c, cmd=1, callouts=[("timed out", "silence = dropped")])
B("case2", "On the host, check the firewall. There it is: a DROP rule for port eight thousand eighty, added by the hardening change.",
  "term", case=c, cmd=2, callouts=[("DROP", "silent drop")])
B("case2",
  "Delete exactly that rule, and the reply comes back in under a millisecond. In the cloud this would be a security group or a network ACL, but it behaves the same: silent drop, long timeout.",
  "term", case=c, cmd=3, callouts=[("200 OK", "fixed")])
# ---- case 3
c = 2
B("case3",
  "Incident three. A client gets connection reset by peer. It's not instant like a refusal, and not slow like a timeout: the connection succeeds, and then it's killed. "
  "From the server itself it works, the firewall is empty, and the app listens on all addresses.",
  "ticket", case=c)
B("case3", "Localhost works again.",
  "term", case=c, cmd=0, callouts=[("localhost: 200", "works locally")])
B("case3", "From the real address: connection reset by peer. Something accepted us, and then slammed the door.",
  "term", case=c, cmd=1, callouts=[("reset by peer", "accepted, then killed")])
B("case3",
  "A reset means something reached us and said no, so read the server's log. Rejecting connection from that address: not in ALLOW.",
  "term", case=c, cmd=2, callouts=[("not in ALLOW", "the app rejects it")])
B("case3", "The allowlist only has loopback.",
  "term", case=c, cmd=3, callouts=[("ALLOW=127.0.0.1/32", "too narrow")])
B("case3",
  "Add only the legitimate client range, not zero dot zero dot zero dot zero slash zero. Restart, and it answers.",
  "term", case=c, cmd=4, callouts=[("200 OK", "fixed")])
# ---- case 4
c = 3
B("case4",
  "Incident four. The client library calls orders dot internal and reports connection refused. "
  "But the service is healthy, and nothing changed in the app. Another team says: DNS must be broken.",
  "ticket", case=c)
B("case4",
  "Refused, instantly. By case one, we'd check what's listening. But first, resolve the name.",
  "term", case=c, cmd=0, callouts=[("Failed to connect", "refused, but where to?")])
B("case4",
  "getent shows that orders dot internal resolves to one twenty-seven dot zero dot zero dot two, not one twenty-seven dot zero dot zero dot one.",
  "term", case=c, cmd=1, callouts=[("127.0.0.2", "the wrong address")])
B("case4", "It comes from a hosts file entry added during an old migration and never removed.",
  "term", case=c, cmd=2, callouts=[("never removed", "stale override")])
B("case4",
  "Correct the entry, resolve again, and it answers. The service never changed. Always resolve the name before you debug the connection.",
  "term", case=c, cmd=3, callouts=[("200 OK", "fixed")])
# ---- recap
B("recap",
  "So, the decision tree. Refused: the host is up and nothing is listening, so check ss, the port, and the bind address. "
  "Timeout: silence, so check the firewall, the security group, routing, and whether the IP is even right. "
  "Reset: something accepted and then said no, so read the server's logs for an allowlist, a crash, or a TLS rule. "
  "And always check what the name resolves to before blaming the connection. Next lab: a bad request, by hand.",
  "recap")
