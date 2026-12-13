"""Lab 08 visuals."""
import os
from common import title_card, image_card, recap_card
NUM = "08"; TICKET_BASE = 800
IMG = "/home/claude/prodbreak/fundamentals/08-gateway-timeout-504/assets/stopwatch.png"
CASES = [
    dict(n=1, title="504 after exactly two seconds", goal="curl -s http://localhost:8080/report returns  report-generated: 200 OK",
         bullets=["The app is running, no errors", "The app's own log says 200", "The report is legitimately slow"]),
    dict(n=2, title="504s on the fast endpoint", goal="the fast endpoint answers in under 1.5 seconds, while the batch job keeps running",
         bullets=["Intermittent 504s on an instant endpoint", "A nightly job hits the slow report", "Raising the timeout is not the fix"]),
    dict(n=3, title="504, and the edge timeout is 60 seconds", goal="curl -s http://localhost:8080/export returns 200",
         bullets=["The export takes about 5 seconds", "The edge proxy allows 60 seconds", "Two nginx layers in front of the app"]),
    dict(n=4, title="504, and the app just hangs", goal="curl -s http://localhost:8080/orders returns  orders: 3 rows, no restarts",
         bullets=["Calling the app directly hangs too", "The database health check passes", "Worked fine until an hour ago"]),
]
HEAD = {"intro": "", "concept": "Before the commands", "case1": "Case 1 · mismatch", "case2": "Case 2 · saturated",
        "case3": "Case 3 · stack", "case4": "Case 4 · hung dependency", "recap": "Recap"}
def card_title(d, p, R):
    title_card(d, p, R, NUM, ["Gateway", "timeout, 504"],
               "Users get 504 Gateway Timeout, but the app looks healthy. Walk me through your troubleshooting flow.",
               ["1  Mismatch", "2  Saturated", "3  Stack", "4  Hung dependency"])
def card_diagram(d, p, R): image_card(d, p, R, IMG)
RECAP = [("Mismatch", "proxy timer shorter than the work", "Case 1: 2s vs 4s"),
         ("Saturated", "one worker, a queue", "Case 2: WORKERS=1"),
         ("Stack", "app work < gateway < edge", "Case 3: gateway 3s vs app 5s"),
         ("Hung dependency", "who holds the lock", "Case 4: a stuck migration")]
def card_recap(d, p, R): recap_card(d, p, R, "Lab 08 in one page", RECAP, "Next:  Lab 09 — internal server error, 500")
CARDS = {"title": card_title, "anatomy": card_diagram, "recap": card_recap}
