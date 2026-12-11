# Lab 09: Internal Server Error - When the App Itself Says No

> **Interview prompt:** *"Users are getting 500 Internal Server Error, but the proxy, the network, and the process all look fine. How do you find the cause?"*

**Run it:** open the scenario on Killercoda (single Ubuntu VM, no cluster needed). Four cases, each with hints and a solution.

## 60-second answer
"A 500 means the request reached the application and the application failed while handling it, so the proxy and network are fine and the detail is in the app's log. I find the stack trace for the failing request (correlating by request ID or timestamp), read the last lines to get the exception, and ask what changed: configuration or secrets, a dependency, the runtime environment and permissions, the data or schema, or the code. I reproduce with the exact request, fix the cause, and add a smoke test and a 5xx-rate alert so the next one is caught before users report it."

## Investigation order
| # | Step | Command | Decisive signal |
|---|------|---------|-----------------|
| 1 | Who produced it? | `curl -i` via proxy and directly | Same 500 both ways = the app |
| 2 | Scope | Which endpoints / inputs fail? | One endpoint or method = a specific code path |
| 3 | The exception | `tail` the app log; read the *bottom* of the traceback | `KeyError`, `PermissionError`, `no such column`, connection errors |
| 4 | What changed? | Deploy diff: code, config, secrets, schema, dependencies | The change that matches the exception |
| 5 | Reproduce | Replay the exact request (method, path, body) | Same traceback = confirmed |
| 6 | Verify under the real identity | Run as the service user, with the service's environment | Works as root but fails as the service user = permissions/env |

## What each case teaches
| Case | Root cause | The clue that gives it away |
|------|-----------|------------------------------|
| 1 | Env var renamed in code, not in the env file | `KeyError: 'PAYMENTS_API_KEY'`; only `/pay` fails |
| 2 | DB moved to 5433, app config says 5432 | `Connection refused` in the app log; the proxy log is clean |
| 3 | Service user can't write to a root-owned directory | `PermissionError: [Errno 13]`; `GET` works, `POST` fails |
| 4 | Code expects a column the DB doesn't have yet | `no such column: discount`; the migration file exists but never ran |

## Follow-up traps
- **500 vs 502?** With a 500 the proxy got a *valid* HTTP reply. With a 502 it didn't. A crash that kills the connection is a 502, an exception the framework catches is a 500.
- **Why not show the stack trace to users?** It leaks internals. Return a generic message plus a **request/correlation ID**, and log the trace server-side keyed by that ID.
- **Intermittent 500s?** Look for data-dependent code paths, a flaky dependency, connection pool exhaustion, or one bad instance behind the load balancer (`curl` each backend separately).
- **Deploys:** schema changes should be backward compatible (expand, deploy code, contract) so old and new code can both run during a rolling deploy. Run migrations *before* the code that needs them.
- **Prevent it:** post-deploy smoke test that exercises the real endpoints (including writes), config validation at startup (fail fast on a missing variable), and alert on 5xx rate with auto-rollback.
