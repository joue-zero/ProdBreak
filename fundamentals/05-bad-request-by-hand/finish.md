# Incident Resolved: Lab 05 Complete

Four ways a request breaks before the app even sees it:

1. **Missing `Host` header:** HTTP/1.1 requires it. The hand-rolled legacy client skipped it and nginx rejected the request with `400`. (A blank line after the headers is just as mandatory.)
2. **HTTP to a TLS port:** the client used `http://` against an `https` listener. The server literally says so in the response body.
3. **Oversized header:** a session cookie grew past nginx's header buffer. `400`, and it only hit users who had accumulated enough state.
4. **Wrong `Content-Length`:** the client promised 100 body bytes and sent 17. The server waited for the rest, then dropped the connection (nginx logs it as `408`, but sends nothing back). Hangs mean *framing* is wrong.

### Interview soundbite
> *"HTTP is text over TCP and servers parse it strictly. For a 400 I look at the exact request bytes with `curl -v` or by crafting it with `nc`, and compare against what the server requires: a `Host` header, a terminating blank line, matching `Content-Length`, headers within the buffer limits, and the right protocol for the port. A 400 comes from the proxy or server before the app, so I read its error log, and for a request that hangs I check framing: `Content-Length` versus the bytes actually sent."*

Full interview breakdown and follow-up traps: see this lab's `README.md` in the repository.

🎬 Video walkthrough of this lab: [Watch on YouTube](https://youtu.be/dw7pHhJsbRU)
