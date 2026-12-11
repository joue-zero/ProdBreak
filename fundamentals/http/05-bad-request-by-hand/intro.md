# Lab 05: Bad Request - Speaking HTTP by Hand

### The Interview Prompt
> *"A client gets `400 Bad Request` (or a request just hangs) even though the server is healthy and `curl` from your laptop works. How do you debug it?"*

### Concept primer (3 minutes, read once)
HTTP isn't magic: it's **plain text over a TCP connection**, parsed by a strict server. Everything a browser or `curl` hides is visible if you type it yourself:

```
GET /orders HTTP/1.1\r\n          ← request line: method, path, version
Host: orders.example.com\r\n      ← headers, one per line  (HTTP/1.1 REQUIRES Host)
User-Agent: demo/1.0\r\n
Connection: close\r\n
\r\n                              ← a BLANK LINE ends the headers. Without it, the server keeps waiting.

HTTP/1.1 200 OK\r\n               ← status line
Content-Type: text/plain\r\n
Content-Length: 19\r\n            ← how many body bytes follow (the server trusts this number)
\r\n
orders-api: 200 OK\n              ← body
```

Three facts explain almost every "weird" HTTP failure:

1. **Servers are strict parsers.** Missing `Host`, a malformed line, or a header that's too big gets a `400` before your application ever sees the request.
2. **Framing is by length.** `Content-Length` says how many body bytes to wait for. Send fewer and the server waits for the rest (a hang, then the connection is dropped and logged as `408`).
3. **Every port speaks one protocol.** Plain HTTP to a TLS port (or the reverse) is gibberish to the server, and it will say so.

You can type a request yourself with `nc` or bash's built-in `/dev/tcp`, and see the raw reply with `curl -v`:
```bash
printf 'GET / HTTP/1.1\r\nHost: example\r\nConnection: close\r\n\r\n' | nc 127.0.0.1 8080
curl -sv http://127.0.0.1:8080/ 2>&1 | head -n 20      # > lines are what curl sent, < lines are the reply
```

### Your Mission
You are on call for the `orders` service. Four tickets, four different ways a request can be malformed. Everything lives in `/opt/prodbreak/` (configs, client scripts, `logs/`).

**Golden rule:** look at the *exact bytes* the client sends and compare them with what the server expects. `curl -v` shows you the good version; the broken client's script shows you the bad one.

Wait for **Incident loaded** in each step, then click **Check** when you think it's fixed.
