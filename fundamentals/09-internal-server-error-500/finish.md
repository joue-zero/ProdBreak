# Incident Resolved: Lab 09 Complete

Four things that changed underneath working code:

1. **Config:** a release renamed an environment variable (`PAYMENTS_API_KEY`), but the env file still held the old name. `KeyError` at request time, only on the endpoint that used it.
2. **Dependency:** the database moved to port `5433`, the app's config said `5432`. Same "refused" idea as the 502 lab, one hop deeper, and now it surfaces as a `500` because the *app* caught the error and answered.
3. **Environment/permissions:** the app runs as an unprivileged user and the data directory was owned by root. Reads worked, writes failed. It "worked on my machine" because the developer was root.
4. **Schema:** the new code selects a column that the database doesn't have yet, because the migration never ran. Deploy order matters: schema first, then code.

### Interview soundbite
> *"A 500 means the app was reached and failed internally, so the proxy and network are exonerated and the detail lives in the app log. I find the stack trace for the failing request, ideally via a request ID, read the last lines to name the exception, then ask what changed: config or secrets, a dependency, the runtime environment and permissions, the data or schema, or the code. I reproduce with the exact request, fix the cause, and then make sure the failure is caught earlier next time with a post-deploy smoke test and an alert on 5xx rate, so we find out before the users do."*

Full interview breakdown and follow-up traps: see this lab's `README.md` in the repository.

🎬 Video walkthrough of this lab: [Watch on YouTube](https://youtu.be/GlY4z5iQ7C8)
