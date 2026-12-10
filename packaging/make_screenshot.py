#!/usr/bin/env python3
"""Retakes the pictures in docs/ from made-up sessions, at the current version.

    python3 packaging/make_screenshot.py        (macOS, with Google Chrome installed)

    docs/screenshot.png   the page: three computers, each in its own column
    docs/settings.png     the same page with the settings open
    docs/stopping.png     one column, with the box for stopping a program that may be stuck
    docs/search.png       the search list, for a word typed with a typo ("survy")

A copy of the program runs in a temporary folder with a pretend home folder, so
neither this computer's sessions nor its state folder take part. Every session,
workspace and computer name in the pictures is invented here.
"""
import http.server
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT = 2266
WAIT_PORT = 2267       # answers after a few seconds: real time for the made-up computers to answer a search
SEARCH = "survy"       # typed with a typo on purpose: "survey" is found, as a close spelling
MIN = 60000
SIZE = "1400,900"
STOP_CROP = (1880, 135, 920, 885)    # x, y, width, height in the picture (twice the window's size)
SEARCH_CROP = (2, 2, 1460, 1300)     # the search box and its list (sips ignores an offset of 0)
WORK = None            # the made-up work folders, created in the temporary folder
# Version numbers are made up too: one computer up to date, one a little behind, one far behind,
# so that the version labels show all three colors.
CLAUDE = {"studio-mac": "2.1.310", "office-pc": "2.1.299", "travel-laptop": "2.0.79"}
CODEX = {"studio-mac": "0.170.0", "office-pc": "0.168.0", "travel-laptop": "0.160.0"}


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(obj if isinstance(obj, str) else json.dumps(obj), encoding="utf-8")


def iso(mins_ago):
    return time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(time.time() - mins_ago * 60))


def lines(*records):
    return "\n".join(json.dumps(x, separators=(",", ":")) for x in records) + "\n"


def lstart(pid):
    return subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True,
                          env=dict(os.environ, LC_ALL="C", TZ="UTC")).stdout.strip()


def folder(name):
    path = WORK / name
    path.mkdir(parents=True, exist_ok=True)
    return str(path)


def claude_sessions(home, sleepers):
    now = int(time.time() * 1000)
    store = home / "Library/Application Support/Claude/claude-code-sessions/a/o"
    count = [0]

    def session(title, where, mins_ago, ending="done", live=None, archived=False, said=None):
        count[0] += 1
        sid, cli = "local_demo%d" % count[0], "cli-demo%d" % count[0]
        record = {"sessionId": sid, "cliSessionId": cli, "title": title, "originCwd": folder(where),
                  "lastActivityAt": now - mins_ago * MIN, "lastTurnEdgeAt": now - mins_ago * MIN}
        if archived:
            record["isArchived"] = True
        write(store / (sid + ".json"), record)
        if live:
            proc = subprocess.Popen(["sleep", "600"], start_new_session=True)
            sleepers.append(proc)
            time.sleep(0.2)
            entry = {"pid": proc.pid, "sessionId": cli, "hostSessionId": sid, "procStart": lstart(proc.pid),
                     "version": CLAUDE["studio-mac"], "name": title, "cwd": folder(where),
                     "statusUpdatedAt": now - mins_ago * MIN, "status": "waiting" if live[0] == "waiting" else "busy"}
            if live[0] == "waiting":
                entry["waitingFor"] = live[1]
            write(home / ".claude/sessions" / ("%d.json" % proc.pid), entry)
            return
        start = {"type": "user", "timestamp": iso(mins_ago + 3), "message": {"content": said[0] if said else "go"}}
        done = {"type": "assistant", "timestamp": iso(mins_ago), "message": {
            "stop_reason": "end_turn", "content": [{"type": "text", "text": said[1] if said else "done"}]}}
        records = [start, done]
        if ending == "dropped":
            records = [start, {"type": "assistant", "timestamp": iso(mins_ago), "isApiErrorMessage": True, "message": {
                "content": [{"type": "text", "text": "API Error: The socket connection was closed unexpectedly"}]}}]
        elif ending.startswith("card:"):
            # The Claude app's closing card: a recap, and a question with answer buttons.
            card = {"recap": "The fix is ready and tested on two phones.", "ask": ending[5:],
                    "actions": [{"label": "Publish now"}, {"label": "Wait"}]}
            records = [start,
                       {"type": "assistant", "timestamp": iso(mins_ago), "message": {"stop_reason": "tool_use", "content": [
                           {"type": "tool_use", "id": "tu1", "name": "mcp__ccd_turn__wrap_up", "input": card}]}},
                       {"type": "user", "timestamp": iso(mins_ago), "message": {"content": [
                           {"type": "tool_result", "tool_use_id": "tu1",
                            "content": [{"type": "text", "text": "Shown in the next-step box."}]}]}},
                       done]
        write(home / ".claude/projects/demo" / (cli + ".jsonl"), lines(*records))

    write(home / ".claude/nodename", "studio-mac\n")
    session("Draft the new pricing page", "website-redesign", 6, live=("waiting", "permission prompt"))
    session("Fix image loading on phones", "website-redesign", 25, ending="card:Publish the fix to the live site?")
    session("Rewrite the About page", "website-redesign", 190, said=(
        "Use the numbers from the customer survey in the second paragraph, and keep it short.", "Done."))
    session("Set up the contact form", "website-redesign", 2900)
    session("Try a dark color scheme", "website-redesign", 4000, archived=True)
    session("Summarize the Q3 survey answers", "quarterly-report", 4, live=("busy",))
    session("Proofread the October issue", "newsletter", 14, ending="dropped")
    session("Collect links for the reading list", "newsletter", 300, said=(
        "Find a few good articles for the reading list.",
        "Here are six links. Two of them are about writing a short survey that people actually finish."))


def codex_sessions(home):
    cx = home / ".codex"
    day = cx / "sessions" / time.strftime("%Y/%m/%d")
    day.mkdir(parents=True)
    plain = 'text(await tools.exec_command({cmd:"ls"}))'
    threads = [
        ("Chart the survey results", "quarterly-report", [
            {"type": "event_msg", "timestamp": iso(9), "payload": {"type": "task_started"}},
            {"type": "response_item", "timestamp": iso(8), "payload": {
                "type": "custom_tool_call", "name": "exec", "call_id": "a",
                "input": 'text(await tools.exec_command({cmd:"pip install","sandbox_permissions":"require_escalated"}))'}}]),
        ("Sort the photo scans by year", "photo-archive", [
            {"type": "event_msg", "timestamp": iso(42), "payload": {"type": "task_started"}},
            {"type": "response_item", "timestamp": iso(41), "payload": {"type": "custom_tool_call", "name": "exec", "call_id": "a", "input": plain}},
            {"type": "response_item", "timestamp": iso(41), "payload": {"type": "custom_tool_call_output", "call_id": "a"}},
            {"type": "event_msg", "timestamp": iso(40), "payload": {"type": "task_complete"}}]),
    ]
    db = sqlite3.connect(str(cx / "state_5.sqlite"))
    db.execute("create table threads (id text, name text, title text, cwd text, rollout_path text, archived integer, "
               "updated_at_ms integer, thread_source text)")
    for i, (name, where, records) in enumerate(threads):
        tid = "0000000%d-aaaa-7bbb-8ccc-00000000000%d" % (i, i)
        path = day / ("rollout-demo-%s.jsonl" % tid)
        meta = {"type": "session_meta", "timestamp": iso(60),
                "payload": {"id": tid, "cwd": folder(where), "cli_version": CODEX["studio-mac"]}}
        write(path, lines(meta, *records))
        db.execute("insert into threads values (?,?,?,?,?,0,?,'user')",
                   (tid, name, name, folder(where), str(path), int(time.time() * 1000) - 40 * MIN))
    db.commit()
    db.close()


def other_computers(state, version):
    now = int(time.time() * 1000)
    handled = {}

    def s(node, i, title, ws, st, detail, mins, attn, app=None, archived=False, mark=False, programs=None):
        d = {"id": "%s-%d" % (node, i), "title": title, "ws": ws, "state": st, "detail": detail,
             "since": now - mins * MIN, "attention": attn, "live": not archived, "link": None}
        if app:
            d["app"] = app
        if programs:
            d["programs"] = programs
        if archived:
            d["archived"] = True
        if mark:          # ticked "handled" by the user: grey, no longer counted
            handled["%s/%s" % (node, d["id"])] = d["since"]
        return d

    def computer(node, host, system, ago, sessions, stop_from_others=False):
        write(state / ("%s.json" % node), {
            "schema": 1, "node": node, "host": host, "os": system, "version": version,
            "apps": {"claude": CLAUDE[node], "codex": CODEX[node]}, "generatedAt": now - ago, "sessions": sessions,
            "stopFromOthers": stop_from_others})

    computer("office-pc", "OFFICE-PC", "Windows", 25000, [
        s("office-pc", 1, "Add the export button", "client-portal", "input", "input needed", 11, True),
        s("office-pc", 2, "Render the product demo video", "client-portal", "working", "in background (blender)", 35, False),
        s("office-pc", 3, "Tidy up the login screen", "client-portal", "completed", "", 130, False),
        s("office-pc", 4, "Merge the duplicate contacts", "data-cleanup", "working", "", 9, False, "codex"),
        s("office-pc", 5, "Fix the invoice numbering", "data-cleanup", "interrupted", "connection interrupted", 95, True,
          mark=True),
        s("office-pc", 6, "Convert all dates to one format", "data-cleanup", "completed", "", 1450, False),
        s("office-pc", 7, "Add a survey link to the footer", "client-portal", "completed", "", 2600, False)])
    # A program a session left running, busy on the processor and doing nothing else for 90 minutes.
    thumbs = {"pid": 48211, "since": now - 130 * MIN, "name": "make_thumbs.py", "cpu": 99, "stuck": True, "quietSec": 5400,
              "cmd": "python3 make_thumbs.py --size 400 ~/Pictures/archive"}
    computer("travel-laptop", "travel-laptop", "Linux", 40000, [
        s("travel-laptop", 4, "Make thumbnails for the scans", "photo-archive", "stuck", "make_thumbs.py", 130, True,
          programs=[thumbs]),
        s("travel-laptop", 1, "Back up the photo library", "photo-archive", "working", "in background (rclone)", 20, False),
        s("travel-laptop", 2, "Plan the conference trip", "travel", "completed", "", 600, False),
        s("travel-laptop", 3, "Notes from the client call", "travel", "completed", "archived", 9000, False, archived=True)],
             stop_from_others=True)
    write(state / "teamcamel.handled", handled)


# What the made-up computers find in their chats for the search in docs/search.png.
FOUND = {
    "office-pc": [{"id": "office-pc-3", "who": "you", "places": 2, "at": 0,
                   "snippet": "\u2026ask in the next survey whether the new login screen is easier to use.",
                   "exact": False, "score": 11, "words": ["survey"]}],
    "travel-laptop": [{"id": "travel-laptop-2", "who": "Claude", "places": 1, "at": 0,
                       "snippet": "The organizers\u2019 survey says most talks are on the second day, so arrive the evening before\u2026",
                       "exact": False, "score": 11, "words": ["survey"]}],
}


def answer_searches(state, stop):
    """Stands in for TeamCamel on the made-up computers: answers each chat search asked of them."""
    while not stop.is_set():
        for node, results in FOUND.items():
            ask = state / ("teamcamel.search.studio-mac.to.%s" % node)
            try:
                rid = json.loads(ask.read_text(encoding="utf-8"))["id"]
            except (OSError, ValueError, KeyError):
                continue
            write(state / ("teamcamel.found.%s.to.studio-mac" % node),
                  {"from": node, "to": "studio-mac", "id": rid, "state": "done", "results": results,
                   "total": len(results), "at": int(time.time() * 1000)})
        stop.wait(0.05)


class Wait(http.server.BaseHTTPRequestHandler):
    """Answers after three seconds. Headless Chrome stops its clock while a request is out, so
    the page waits for real while the made-up computers answer."""
    def do_GET(self):
        time.sleep(3)
        self.send_response(204)
        self.end_headers()

    def log_message(self, *args):
        pass


def shoot(tmp, out, url):
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                    "--user-data-dir=%s" % (tmp / "chrome"), "--window-size=" + SIZE, "--force-device-scale-factor=2",
                    "--virtual-time-budget=6000", "--screenshot=%s" % out, url],
                   capture_output=True, timeout=120)


def main():
    if not os.path.exists(CHROME):
        sys.exit("make_screenshot: Google Chrome is needed at %s" % CHROME)
    global WORK
    tmp = Path(tempfile.mkdtemp(prefix="teamcamel-shot-"))
    WORK = tmp / "work"
    sleepers, server = [], None
    try:
        app, home = tmp / "app", tmp / "home"
        (app / "web").mkdir(parents=True)
        shutil.copy2(str(ROOT / "teamcamel.py"), str(app / "teamcamel.py"))
        page = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
        (app / "web" / "index.html").write_text(page, encoding="utf-8")
        version = subprocess.run([sys.executable, str(app / "teamcamel.py"), "--version"],
                                 capture_output=True, text=True).stdout.split()[-1]
        claude_sessions(home, sleepers)
        codex_sessions(home)
        other_computers(app / "state", version)
        # No claude or codex command of this computer's own: the versions shown are the made-up ones.
        env = dict(os.environ, HOME=str(home), PATH="/usr/bin:/bin")
        env.pop("CODEX_HOME", None)
        env.pop("CLAUDE_CONFIG_DIR", None)
        server = subprocess.Popen([sys.executable, str(app / "teamcamel.py"), "--port", str(PORT)], env=env,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(60):
            try:
                with urllib.request.urlopen("http://127.0.0.1:%d/api/state" % PORT, timeout=1) as resp:
                    names = [s["title"] for n in json.load(resp)["nodes"] for s in n["sessions"]]
                if len(names) >= 20:
                    break
            except OSError:
                pass
            time.sleep(0.25)
        else:
            sys.exit("make_screenshot: the temporary copy did not start")
        url = "http://127.0.0.1:%d/" % PORT
        shoot(tmp, ROOT / "docs" / "screenshot.png", url)
        # The settings: in the temporary copy only, the page opens them by itself once drawn.
        opener = "<script>setTimeout(() => document.querySelector('.gear').click(), 1500)</script></body>"
        (app / "web" / "index.html").write_text(page.replace("</body>", opener, 1), encoding="utf-8")
        shutil.rmtree(str(tmp / "chrome"), ignore_errors=True)
        shoot(tmp, ROOT / "docs" / "settings.png", url)
        # The stop box, opened the same way, cut down to the column it is in.
        opener = "<script>setTimeout(() => document.querySelector('.stop').click(), 1500)</script></body>"
        (app / "web" / "index.html").write_text(page.replace("</body>", opener, 1), encoding="utf-8")
        shutil.rmtree(str(tmp / "chrome"), ignore_errors=True)
        whole = tmp / "stopping-whole.png"
        shoot(tmp, whole, url)
        out = ROOT / "docs" / "stopping.png"
        subprocess.run(["sips", "--cropToHeightWidth", str(STOP_CROP[3]), str(STOP_CROP[2]),
                        "--cropOffset", str(STOP_CROP[1]), str(STOP_CROP[0]), str(whole), "--out", str(out)],
                       capture_output=True, check=True)
        # The search list: the page types the word itself, then waits for the other computers' answers.
        typer = ("<script>setTimeout(async () => { const box = document.getElementById('find'); box.focus();"
                 " box.value = %s; box.dispatchEvent(new Event('input'));"
                 " await new Promise(r => setTimeout(r, 1000));"
                 " await fetch('http://127.0.0.1:%d/', { mode: 'no-cors' }).catch(() => {}); }, 1500)</script></body>"
                 % (json.dumps(SEARCH), WAIT_PORT))
        (app / "web" / "index.html").write_text(page.replace("</body>", typer, 1), encoding="utf-8")
        shutil.rmtree(str(tmp / "chrome"), ignore_errors=True)
        stop = threading.Event()
        threading.Thread(target=answer_searches, args=(app / "state", stop), daemon=True).start()
        waiter = http.server.HTTPServer(("127.0.0.1", WAIT_PORT), Wait)
        threading.Thread(target=waiter.serve_forever, daemon=True).start()
        whole = tmp / "search-whole.png"
        try:
            shoot(tmp, whole, url)
        finally:
            stop.set()
            waiter.shutdown()
        subprocess.run(["sips", "--cropToHeightWidth", str(SEARCH_CROP[3]), str(SEARCH_CROP[2]),
                        "--cropOffset", str(SEARCH_CROP[1]), str(SEARCH_CROP[0]), str(whole),
                        "--out", str(ROOT / "docs" / "search.png")], capture_output=True, check=True)
        print("docs/screenshot.png, settings.png, stopping.png and search.png retaken at version %s with %d made-up sessions"
              % (version, len(names)))
    finally:
        if server:
            server.terminate()
        for proc in sleepers:
            proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
