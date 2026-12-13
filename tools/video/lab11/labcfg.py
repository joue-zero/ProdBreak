"""Lab 11 visuals."""
import os
from common import title_card, image_card, recap_card
NUM = "11"; TICKET_BASE = 1100
IMG = "/home/claude/prodbreak/fundamentals/11-zero-downtime-deploys/assets/safe-deploy.png"
CASES = [
    dict(n=1, title="Users see 502 only during deploys", goal="a slow request that is running during the deploy still returns  200",
         bullets=["Orders in flight get an error page", "Orders after the deploy work fine", "\"The app handles SIGTERM, I wrote it\""]),
    dict(n=2, title="The deploy aborts: never became healthy", goal="deploy.sh v4 succeeds, and  pgrep -fc app.py  prints  1",
         bullets=["Nobody changed the app between v3 and v4", "The stop step always reports success", "An old version answers on the port"]),
    dict(n=3, title="A few seconds of 502 after every deploy", goal="not one non-200 response while traffic flows during a deploy",
         bullets=["The new version needs about 3 seconds to warm up", "The script has a pause added \"to give it time\"", "Last month it started in 200ms"]),
    dict(n=4, title="The app is innocent, but long requests still break", goal="a request in flight during deploy.sh returns  200",
         bullets=["Old app drains and finishes the work", "But nobody is left to receive the answer", "The app logs show nothing wrong"]),
]
HEAD = {"intro": "", "concept": "Before the commands", "case1": "Case 1 · SIGKILL", "case2": "Case 2 · signals",
        "case3": "Case 3 · readiness", "case4": "Case 4 · proxy", "recap": "Recap"}
def card_title(d, p, R):
    title_card(d, p, R, NUM, ["The deploy that", "dropped users"],
               "Deploys succeed, but users see errors during the rollout. What is going wrong, and how do you fix it?",
               ["1  SIGKILL", "2  Signals", "3  Readiness", "4  Proxy reload"])
def card_diagram(d, p, R): image_card(d, p, R, IMG)
RECAP = [("Graceful stop", "SIGTERM, then wait", "Case 1: no more kill -9"),
         ("Signal delivery", "one PID gets the signal", "Case 2: exec in the wrapper"),
         ("Readiness", "switch when healthy", "Case 3: gate on /health"),
         ("Proxy", "reload, never restart", "Case 4: nginx -s reload")]
def card_recap(d, p, R): recap_card(d, p, R, "Lab 11 in one page", RECAP, "Next:  Lab 12 — find the 5xx spike")
CARDS = {"title": card_title, "anatomy": card_diagram, "recap": card_recap}
