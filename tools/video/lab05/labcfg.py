"""Lab 05 visuals."""
import os
from common import title_card, image_card, recap_card
NUM = "05"; TICKET_BASE = 500
IMG = "/home/claude/prodbreak/fundamentals/05-bad-request-by-hand/assets/http-anatomy.png"
CASES = [
    dict(n=1, title="400 from a legacy client", goal="bash legacy-client.sh prints  orders-api: 200 OK",
         bullets=["Raw-HTTP client script, moved behind nginx", "Gets 400 Bad Request every time", "curl from the same machine works"]),
    dict(n=2, title="400 on the HTTPS port", goal="bash client.sh prints  orders-api: 200 OK",
         bullets=["Orders service now on https, port 8443", "Billing job prints a 400 page", "curl -k to the https address works"]),
    dict(n=3, title="400 for long-lived sessions", goal="a request with a ~3000 byte cookie returns  orders-api: 200 OK",
         bullets=["Only users logged in for a while", "The app logs never show the requests", "Clearing cookies fixes it"]),
    dict(n=4, title="POST hangs, then an empty reply", goal="bash post-client.sh returns  201 Created  quickly",
         bullets=["Every create call hangs about 5 seconds", "nginx logs a 408", "curl -X POST from the same machine is instant"]),
]
HEAD = {"intro": "", "concept": "Before the commands", "case1": "Case 1 · no Host", "case2": "Case 2 · http to https",
        "case3": "Case 3 · big cookie", "case4": "Case 4 · Content-Length", "recap": "Recap"}
def card_title(d, p, R):
    title_card(d, p, R, NUM, ["Bad request,", "by hand"],
               "A client gets 400 Bad Request, or a request just hangs, even though the server is healthy and curl from your laptop works. How do you debug it?",
               ["1  No Host", "2  http to https", "3  Big cookie", "4  Content-Length"])
def card_anatomy(d, p, R): image_card(d, p, R, IMG)
RECAP = [("No Host header", "curl -v vs the script", "Case 1: HTTP/1.1 requires Host"),
         ("Wrong protocol", "http:// on a TLS port", "Case 2: use https"),
         ("Header too big", "large_client_header_buffers", "Case 3: a 3 KB cookie vs 1k"),
         ("Lying length", "Content-Length vs the body", "Case 4: server waits, then 408")]
def card_recap(d, p, R): recap_card(d, p, R, "Lab 05 in one page", RECAP, "Next:  Lab 06 — the bad gateway, 502")
CARDS = {"title": card_title, "anatomy": card_anatomy, "recap": card_recap}
