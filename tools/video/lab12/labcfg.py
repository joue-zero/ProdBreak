"""Lab 12 visuals."""
import os
from common import title_card, image_card, recap_card
NUM = "12"; TICKET_BASE = 1200
IMG = "/home/claude/prodbreak/fundamentals/12-find-the-5xx-spike/assets/slicing.png"
CASES = [
    dict(n=1, title="Which route is failing?", goal="answer.txt holds the route with the most 5xx and its status, like  GET /api/things/:id 500",
         bullets=["Alerting says 5xx climbed 10 minutes ago", "Dashboards can't name the endpoint", "All you have is 30 minutes of access.log"]),
    dict(n=2, title="When did it start, and which change did it?", goal="answer.txt holds the minute the 5xx rate jumped and stayed high, and the deploy just before it",
         bullets=["3 hours of access logs, plus a change log", "One event caused a blip that recovered", "Another one slows requests but adds no errors"]),
    dict(n=3, title="Errors everywhere, and no deploy", goal="the failing instance is marked  down  in pool.conf, the healthy ones stay active",
         bullets=["The 5xx rate is around 7% overall", "Every route is a little affected", "The service runs on four instances"]),
    dict(n=4, title="Did we breach the 99.9% SLO?", goal="answer.txt holds the user-facing 5xx rate with 2 decimals, and OK or BREACH",
         bullets=["A colleague says the rate is fine", "Health checks and static files are in the logs", "The SLO counts only /api/ requests"]),
]
HEAD = {"intro": "", "concept": "Before the commands", "case1": "Case 1 · which route", "case2": "Case 2 · when",
        "case3": "Case 3 · which instance", "case4": "Case 4 · how much", "recap": "Recap"}
def card_title(d, p, R):
    title_card(d, p, R, NUM, ["Find the", "5xx spike"],
               "Alerting says the 5xx rate is up. Walk me through how you find the cause from the logs.",
               ["1  Which route", "2  When", "3  Which instance", "4  How much"])
def card_diagram(d, p, R): image_card(d, p, R, IMG)
RECAP = [("Route", "normalise ids, then group", "Case 1: GET /api/orders/:id"),
         ("Time", "per-minute rate vs the change log", "Case 2: the jump that never recovers"),
         ("Instance", "compare rates per upstream", "Case 3: mark the bad node down"),
         ("Rate", "divide by the right traffic", "Case 4: /api only, then the SLO")]
def card_recap(d, p, R): recap_card(d, p, R, "Lab 12 in one page", RECAP, "That's the end of the fundamentals series")
CARDS = {"title": card_title, "anatomy": card_diagram, "recap": card_recap}
