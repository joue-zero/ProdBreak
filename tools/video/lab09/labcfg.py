"""Lab 09 visuals."""
import os
from common import title_card, image_card, recap_card
NUM = "09"; TICKET_BASE = 900
IMG = "/home/claude/prodbreak/fundamentals/09-internal-server-error-500/assets/app-says-no.png"
CASES = [
    dict(n=1, title="500 on /pay after a release", goal="curl -s http://localhost:8080/pay returns  payment-ok",
         bullets=["Only /pay fails, the home page is fine", "Release notes: no config changes needed", "Same 500 through the proxy and direct"]),
    dict(n=2, title="500 on /orders, database is healthy", goal="curl -s http://localhost:8080/orders returns  orders: 3 rows",
         bullets=["nginx logs are spotless", "The DBA upgraded the database last night", "Do not touch the database"]),
    dict(n=3, title="Checkout fails, works on my machine", goal="curl -s -X POST http://localhost:8080/checkout returns  receipt-saved",
         bullets=["Only the POST fails, every GET works", "The developer runs the app as root", "Production runs as the user pbapp"]),
    dict(n=4, title="Order detail page returns 500", goal="curl -s http://localhost:8080/orders/1 returns the order with discount=5",
         bullets=["The order list still works", "The new release adds a discount", "The migration is in the repo"]),
]
HEAD = {"intro": "", "concept": "Before the commands", "case1": "Case 1 · config", "case2": "Case 2 · dependency",
        "case3": "Case 3 · permissions", "case4": "Case 4 · schema", "recap": "Recap"}
def card_title(d, p, R):
    title_card(d, p, R, NUM, ["Internal server", "error, 500"],
               "Users get 500 Internal Server Error, but the proxy, the network and the process look fine. How do you find the cause?",
               ["1  Config", "2  Dependency", "3  Permissions", "4  Schema"])
def card_diagram(d, p, R): image_card(d, p, R, IMG)
RECAP = [("Config", "a renamed variable", "Case 1: PAYMENTS_API_KEY"),
         ("Dependency", "the database moved", "Case 2: port 5432 vs 5433"),
         ("Permissions", "works as root, fails as the service", "Case 3: data owned by root"),
         ("Schema", "code ahead of the migration", "Case 4: no such column")]
def card_recap(d, p, R): recap_card(d, p, R, "Lab 09 in one page", RECAP, "Next:  Lab 10 — containers are just processes")
CARDS = {"title": card_title, "anatomy": card_diagram, "recap": card_recap}
