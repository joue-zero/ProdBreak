"""Lab 07 visuals."""
import os
from common import title_card, image_card, recap_card
NUM = "07"; TICKET_BASE = 700
IMG = "/home/claude/prodbreak/fundamentals/07-service-unavailable-503/assets/decision.png"
CASES = [
    dict(n=1, title="503 and the app is fine", goal="curl -s http://localhost:8080/ returns  orders-api: 200 OK",
         bullets=["Every request gets 503 from HAProxy", "The app answers directly on port 3000", "HAProxy is the front door"]),
    dict(n=2, title="503 right after a deploy", goal="curl -s http://localhost:8080/ returns  orders-api: 200 OK",
         bullets=["The pipeline failed halfway", "Tests are green, /health says ok", "HAProxy config is unchanged"]),
    dict(n=3, title="503 with a clean error log", goal="curl -s http://localhost:8080/ returns  orders-api: 200 OK",
         bullets=["The text says: Down for maintenance", "Nobody scheduled maintenance", "nginx error log is completely clean"]),
    dict(n=4, title="503 after a marketing email", goal="20 simultaneous requests, at least 18 return 200",
         bullets=["About half the requests return 503", "App CPU is idle, no errors", "Keep some rate limiting in place"]),
]
HEAD = {"intro": "", "concept": "Before the commands", "case1": "Case 1 · health check", "case2": "Case 2 · drained",
        "case3": "Case 3 · flag", "case4": "Case 4 · rate limit", "recap": "Recap"}
def card_title(d, p, R):
    title_card(d, p, R, NUM, ["Service", "unavailable, 503"],
               "Users see 503 Service Unavailable, but the app is healthy and its logs are quiet. Who decided to say no?",
               ["1  Health check", "2  Drained", "3  Flag", "4  Rate limit"])
def card_diagram(d, p, R): image_card(d, p, R, IMG)
RECAP = [("Health check", "defined by the check, not the app", "Case 1: /healthz vs /health"),
         ("Drained", "runtime state in memory", "Case 2: left in maint by a deploy"),
         ("Flag", "a deliberate 503", "Case 3: maintenance.flag left behind"),
         ("Rate limit", "honest status is 429", "Case 4: no burst, 503 under load")]
def card_recap(d, p, R): recap_card(d, p, R, "Lab 07 in one page", RECAP, "Next:  Lab 08 — gateway timeout, 504")
CARDS = {"title": card_title, "anatomy": card_diagram, "recap": card_recap}
