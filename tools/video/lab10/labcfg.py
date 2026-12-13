"""Lab 10 visuals."""
import os
from common import title_card, image_card, recap_card
NUM = "10"; TICKET_BASE = 1000
IMG = "/home/claude/prodbreak/fundamentals/10-containers-are-just-processes/assets/container-anatomy.png"
CASES = [
    dict(n=1, title="The container that takes 5 seconds to stop", goal="stop-c1.sh stops gracefully within 3 seconds, and the worker logs  clean exit",
         bullets=["docker stop always waits the full timeout", "Orders are lost after every deploy", "\"It's a normal bash script, kill works\""]),
    dict(n=2, title="No such file or directory, but the file exists", goal="run-c2.sh prints  orders-api: 200 OK",
         bullets=["/app/server is in the image and executable", "Someone wants to rebuild the image", "Someone blames the volume mount"]),
    dict(n=3, title="Works inside the container, refused outside", goal="curl http://10.200.0.2:8080/ from the host returns 200",
         bullets=["The health check passes from inside", "Everything else gets Connection refused", "The platform team suspects the firewall"]),
    dict(n=4, title="The data is gone after every restart", goal="an order written to /data/orders.txt survives  c4.sh restart",
         bullets=["The app writes the file correctly", "Every restart: the file is empty again", "The runtime supports volumes"]),
]
HEAD = {"intro": "", "concept": "Before the commands", "case1": "Case 1 · PID 1", "case2": "Case 2 · filesystem",
        "case3": "Case 3 · network", "case4": "Case 4 · storage", "recap": "Recap"}
def card_title(d, p, R):
    title_card(d, p, R, NUM, ["Containers are", "just processes"],
               "What is a container, really? And why is it slow to stop, works inside but not outside, or loses its data on restart?",
               ["1  PID 1", "2  Filesystem", "3  Network", "4  Storage"])
def card_diagram(d, p, R): image_card(d, p, R, IMG)
RECAP = [("PID 1", "signals need a handler", "Case 1: add a SIGTERM trap"),
         ("Filesystem", "the image is the whole world", "Case 2: the loader was missing"),
         ("Network", "the container has its own loopback", "Case 3: bind 0.0.0.0"),
         ("Storage", "the writable layer is thrown away", "Case 4: mount a volume")]
def card_recap(d, p, R): recap_card(d, p, R, "Lab 10 in one page", RECAP, "Next:  Lab 11 — zero-downtime deploys")
CARDS = {"title": card_title, "anatomy": card_diagram, "recap": card_recap}
