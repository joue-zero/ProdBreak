"""Lab 06 visuals."""
import os
from common import title_card, image_card, recap_card
NUM = "06"; TICKET_BASE = 600
IMG = "/home/claude/prodbreak/fundamentals/06-bad-gateway-502/assets/two-connections.png"
CASES = [
    dict(n=1, title="502 and everyone blames the app", goal="curl -s http://localhost:8080/ returns  orders-api: 200 OK",
         bullets=["nginx is running, users see 502", "A teammate says: restart everything", "Prove the cause before touching anything"]),
    dict(n=2, title="502 after moving to internal TLS", goal="curl -s http://localhost:8080/ returns  orders-api (tls): 200 OK",
         bullets=["The app now speaks HTTPS on port 3443", "Users must keep using plain http", "curl -k straight to the app works"]),
    dict(n=3, title="Some orders return 502", goal="orders 1 to 4 return 200, and order 99 returns 404",
         bullets=["Orders 1 and 3 load, 2 and 4 are broken", "Support says: random, maybe the network", "The app never restarts"]),
    dict(n=4, title="First request after a pause fails", goal="requests 3 seconds apart all return 200",
         bullets=["A retry always works", "Busy periods are fine", "The front door is a gateway you do not control"]),
]
HEAD = {"intro": "", "concept": "Before the commands", "case1": "Case 1 · refused", "case2": "Case 2 · invalid",
        "case3": "Case 3 · dropped", "case4": "Case 4 · stale connection", "recap": "Recap"}
def card_title(d, p, R):
    title_card(d, p, R, NUM, ["Bad gateway,", "502"],
               "Users see 502 Bad Gateway. nginx is up. A teammate says restart everything. How do you find out what is really wrong?",
               ["1  Refused", "2  Invalid", "3  Dropped", "4  Stale connection"])
def card_diagram(d, p, R): image_card(d, p, R, IMG)
RECAP = [("Refused", "wrong address or app down", "Case 1: port 3001 vs 3000"),
         ("Invalid", "protocol mismatch", "Case 2: http to a TLS port"),
         ("Dropped", "app closed or crashed", "Case 3: a crash on a null field"),
         ("Stale connection", "idle timeouts", "Case 4: app 2s vs gateway 60s")]
def card_recap(d, p, R): recap_card(d, p, R, "Lab 06 in one page", RECAP, "Next:  Lab 07 — service unavailable, 503")
CARDS = {"title": card_title, "anatomy": card_diagram, "recap": card_recap}
