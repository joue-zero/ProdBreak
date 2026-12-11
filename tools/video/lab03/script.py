"""Beat list for the lab 03 video. Each beat = one spoken passage + one visual state."""

# term beats: ("term", case_index(0-based), command_index, callouts)  callouts = [(substring_in_output_line, label)]
BEATS = []
def B(scene, say, kind, **kw):
    BEATS.append(dict(scene=scene, say=say, kind=kind, **kw))

# ------------------------------------------------------------------ intro
B("intro",
  "A service on a Linux box keeps crashing, or won't start at all. Walk me through how you investigate. "
  "That's the interview question behind lab three. In this video we solve all four incidents in the lab, "
  "with the real commands and the real output.",
  "title")

# ------------------------------------------------------------------ concept
B("concept",
  "First, one idea. The exit code is a free diagnosis. Zero is success. One or two is the program's own error, so read its log. "
  "One twenty-six means it was found but can't be executed. One twenty-seven means not found. "
  "And one twenty-eight plus N means it was killed by signal N. So one thirty-seven is SIGKILL, often the out-of-memory killer.",
  "codes")
B("concept",
  "Then ask four questions, in order. Is it running? How did it die? What are its limits? And what does it hold open? "
  "Each incident in this lab lives on a different rung of that ladder.",
  "ladder")

# ------------------------------------------------------------------ case 1
c = 0
B("case1",
  "Incident one. Someone edited the start script on a Windows laptop and copied it to the server. "
  "The supervisor restarts the service every two seconds, and it never comes up. The app code didn't change.",
  "ticket", case=c)
B("case1",
  "First question: how is it dying? The supervisor log says exit code one twenty-seven, over and over. Command not found.",
  "term", case=c, cmd=0, callouts=[("code 127", "127 = not found")])
B("case1",
  "The service's own log says: cannot execute, required file not found. But the file clearly exists. "
  "So what is missing? The interpreter named on the first line.",
  "term", case=c, cmd=1, callouts=[("required file not found", "the file exists. Something it needs doesn't")])
B("case1",
  "Show invisible characters with cat dash capital A. Every line ends in caret M dollar. That's a Windows carriage return. "
  "The kernel reads the first line as slash bin slash bash, plus a carriage return, and looks for an interpreter with that exact name. There isn't one.",
  "term", case=c, cmd=2, callouts=[("^M$", "^M = Windows line ending (CRLF)")])
B("case1",
  "The file command agrees: with CRLF line terminators.",
  "term", case=c, cmd=3, callouts=[("CRLF", "confirmed")])
B("case1",
  "Strip the carriage returns with sed, wait for the supervisor's next restart, and the service answers. "
  "To stop it happening again, add a gitattributes rule that forces LF endings on shell scripts.",
  "term", case=c, cmd=4, callouts=[("200 OK", "fixed")])

# ------------------------------------------------------------------ case 2
c = 1
B("case2",
  "Incident two. Release v2 went out an hour ago. The supervisor shows it crashing, yet curl still returns something, and it isn't v2.",
  "ticket", case=c)
B("case2",
  "Exit code one this time. That's the program's own error, so we read its log.",
  "term", case=c, cmd=0, callouts=[("code 1", "1 = the program's own error")])
B("case2",
  "The traceback ends with: Address already in use. The new version is fine. It just can't bind its port.",
  "term", case=c, cmd=1, callouts=[("Address already in use", "port conflict")])
B("case2",
  "And look who is answering on port eight thousand eighty: the old v1 release.",
  "term", case=c, cmd=2, callouts=[("v1", "the OLD release is serving")])
B("case2",
  "Who owns the port? ss with l, t, n, p. A python process holds it.",
  "term", case=c, cmd=3, callouts=[("users:", "who owns :8080")])
B("case2",
  "ps shows it is the old orders v1 script, started by the previous deploy and never stopped.",
  "term", case=c, cmd=4, callouts=[("orders-v1.py", "the stale release")])
B("case2",
  "Stop it by its process ID with a plain kill, which sends SIGTERM. Never pkill python. "
  "The supervisor starts v2 on its next try, and curl now says v2.",
  "term", case=c, cmd=5, callouts=[("200 OK", "fixed")])

# ------------------------------------------------------------------ case 3
c = 2
B("case3",
  "Incident three. Under normal traffic everything is fine. During the morning rush clients time out, but the process is up, "
  "CPU is low, and nothing restarts. Around a hundred clients connect at once.",
  "ticket", case=c)
B("case3",
  "Reproduce it with a hundred parallel requests. Seventy-two succeed. Twenty-eight come back with status zero zero zero, which means no response at all.",
  "term", case=c, cmd=0, callouts=[("000", "no response = client timeout")])
B("case3",
  "The log says: accept failed, too many open files. Every client connection is a file descriptor.",
  "term", case=c, cmd=1, callouts=[("Too many open files", "out of file descriptors")])
B("case3",
  "Ask the process about its limits, in slash proc, slash PID, slash limits. Max open files: forty.",
  "term", case=c, cmd=2, callouts=[("Max open files", "limit = 40")])
B("case3",
  "And it is already holding thirty-two descriptors, with a hundred clients trying to connect.",
  "term", case=c, cmd=3, callouts=[("32", "32 of 40 in use")])
B("case3",
  "The cap comes from the launcher script: ulimit dash n forty.",
  "term", case=c, cmd=4, callouts=[("ulimit -n 40", "set by the launcher")])
B("case3",
  "Raise it, then restart the process, because limits are inherited when a process starts. Editing the file alone isn't enough. The new process shows four thousand ninety-six.",
  "term", case=c, cmd=5, callouts=[("4096", "new limit")])
B("case3",
  "Same load again: a hundred out of a hundred.",
  "term", case=c, cmd=6, callouts=[("100 200", "all 100 served")])

# ------------------------------------------------------------------ case 4
c = 3
B("case4",
  "Incident four. Orders fail with: no space left on device. A colleague already deleted the big trace file, "
  "but df still says full while du says empty. They think df is lying.",
  "ticket", case=c)
B("case4",
  "Here is the failure. Order recording gets a five hundred: no space left on device.",
  "term", case=c, cmd=0, callouts=[("No space left", "ENOSPC")])
B("case4",
  "df says one hundred percent used.",
  "term", case=c, cmd=1, callouts=[("100%", "disk full")])
B("case4",
  "du says zero. Both are telling the truth. du adds up files it can find in directories. df asks the filesystem how many blocks are in use.",
  "term", case=c, cmd=2, callouts=[("data", "du: nothing visible")])
B("case4",
  "A deleted file keeps its blocks until the last process closes it. lsof with plus L one lists open files with zero links. "
  "There it is: trace dot log, deleted, eight megabytes, held open by a python process.",
  "term", case=c, cmd=3, callouts=[("(deleted)", "deleted, but still held open")])
B("case4",
  "Stop that leftover tracer, and the space comes back instantly.",
  "term", case=c, cmd=4, callouts=[("0%", "space freed")])
B("case4",
  "Orders work again. If you must keep the process running, truncate the file through slash proc, slash PID, slash fd instead. "
  "And for logs, truncate rather than rm while a writer is running.",
  "term", case=c, cmd=5, callouts=[("200 OK", "fixed")])

# ------------------------------------------------------------------ recap
B("recap",
  "So, the ladder. Is it running? How did it die: the exit code and the log. What are its limits? What does it hold open? "
  "In an interview: I start with whether it's running and how it died. One twenty-six is a permission problem, one twenty-seven a missing interpreter or binary, "
  "one twenty-eight plus N is a signal. If it runs but misbehaves, I look at limits and open files in slash proc. "
  "Next lab: refused, timed out, or reset.",
  "recap")
