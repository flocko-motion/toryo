#!/usr/bin/env python3
"""Lokaler Server fuer das Dashboard: liefert das Repo statisch aus und nimmt
Zeilenaenderungen entgegen (POST /api/edit), schreibt sie in die Datei und
committet genau diese eine Aenderung. Bearbeitbar sind als Text nur
lichen.txt und die Figurenblaetter (notes/characters/); Zeitmarken aus der
Timeline duerfen in allen Notizen geaendert werden, aber nur innerhalb der
Markierung {...}.

    python3 dashboard/serve.py [port]

Nur fuer 127.0.0.1. Reine Standardbibliothek.

Commit-Regeln:
  - Committet wird ueber einen temporaeren Index: nur die geaenderte Zeile,
    angewendet auf den HEAD-Stand der Datei. Andere unkommittierte Aenderungen
    in derselben Datei und alles, was gestaged ist, bleiben unberuehrt.
  - Steht die Datei noch nicht in HEAD oder kommt die alte Zeile im HEAD-Stand
    nicht genau einmal vor (z.B. weil sie selbst noch unkommittiert ist), wird
    nur gespeichert und nicht committet; die Antwort sagt das.
"""
import json
import re
import socket
import os
import subprocess
import sys
import tempfile
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = threading.Lock()
TTYD_PORT = int(os.environ.get("TTYD_PORT", "7681"))   # zum Testen umstellbar
TMUX_SESSION = os.environ.get("TMUX_SESSION", "toryo")


def editable(rel, kind):
    """Text: nur klartext.txt, lichen.txt und Figurenblaetter. Zeitmarken (Timeline): alle Notizen."""
    p = (ROOT / rel).resolve()
    try:
        r = p.relative_to(ROOT)
    except ValueError:
        return None
    parts = r.parts
    if kind == "text":
        if r.as_posix() in ("klartext.txt", "lichen.txt") or (parts[:2] == ("notes", "characters") and r.suffix == ".md"):
            return p
    elif kind == "marker":
        if parts and parts[0] == "notes" and r.suffix == ".md":
            return p
    return None


MARK_RE = re.compile(r"\{[^{}\n]+\}")


def git(*args, input=None, env=None):
    res = subprocess.run(["git", *args], cwd=ROOT, input=input, capture_output=True,
                         env={**os.environ, **(env or {})})
    if res.returncode != 0:
        raise RuntimeError(res.stderr.decode(errors="replace").strip())
    return res.stdout


def replace_once(text, old, new_lines, hint=None):
    """Ersetzt den Zeilenblock `old` (eine oder mehrere Zeilen). Kommt er mehrfach vor
    (z. B. Leerzeilen), entscheidet die Zeilennummer `hint`: das naechstgelegene
    Vorkommen. Ohne hint muss er eindeutig sein. new_lines=None loescht."""
    lines = text.split("\n")
    block = old.split("\n")
    n = len(block)
    idx = [i for i in range(len(lines) - n + 1) if lines[i:i + n] == block]
    if not idx or (len(idx) > 1 and hint is None):
        return None
    i = min(idx, key=lambda k: abs(k + 1 - hint)) if len(idx) > 1 else idx[0]
    lines[i:i + n] = [] if new_lines is None else new_lines
    return "\n".join(lines)


def commit_line(rel, old, new_lines, message, hint=None):
    """Committet die Aenderung isoliert. Gibt (True, hash) oder (False, Grund) zurueck."""
    try:
        head = git("rev-parse", "HEAD").decode().strip()
        entry = git("ls-tree", "HEAD", "--", rel).decode().split()
    except RuntimeError as e:
        return False, str(e)
    if not entry:
        return False, "Datei ist noch nicht im Git; nur gespeichert"
    mode, _, old_blob = entry[0], entry[1], entry[2]
    head_text = git("cat-file", "blob", old_blob).decode()
    new_text = replace_once(head_text, old, new_lines, hint)
    if new_text is None:
        return False, "Zeile ist im letzten Commit nicht eindeutig vorhanden (unkommittierte Änderung?); nur gespeichert"
    blob = git("hash-object", "-w", "--stdin", input=new_text.encode()).decode().strip()
    with tempfile.TemporaryDirectory() as tmp:
        env = {"GIT_INDEX_FILE": os.path.join(tmp, "index")}
        git("read-tree", "HEAD", env=env)
        git("update-index", "--cacheinfo", f"{mode},{blob},{rel}", env=env)
        tree = git("write-tree", env=env).decode().strip()
    commit = git("commit-tree", tree, "-p", head, "-m", message).decode().strip()
    git("update-ref", "HEAD", commit, head)
    # Echten Index nachziehen, damit die Aenderung nicht als gestagter Rueckschritt erscheint.
    staged = git("ls-files", "-s", "--", rel).decode().split()
    if staged and staged[1] == old_blob:
        git("update-index", "--cacheinfo", f"{mode},{blob},{rel}")
    elif staged:
        st_text = git("cat-file", "blob", staged[1]).decode()
        st_new = replace_once(st_text, old, new_lines, hint)
        if st_new is not None:
            b2 = git("hash-object", "-w", "--stdin", input=st_new.encode()).decode().strip()
            git("update-index", "--cacheinfo", f"{mode},{b2},{rel}")
    return True, commit[:8]


# ---------------------------------------------------------------- Verlauf
LOG_PATHS = ["klartext.txt", "lichen.txt", "toryo.txt", "notes"]


def path_ok_for_revert(rel):
    r = Path(rel)
    return (len(r.parts) == 1 and r.suffix == ".txt") or (r.parts[:1] == ("notes",) and r.suffix == ".md")


def git_log(n):
    """Commits, die Manuskripte oder Notizen beruehren, mit kompaktem Diff."""
    sep = "\x1e"
    out = git("log", f"-n{n}", "--no-color", "--unified=0", "-p",
              f"--format={sep}%H%x1f%h%x1f%aI%x1f%an%x1f%s%x1f%b", "--", *LOG_PATHS).decode(errors="replace")
    commits = []
    for chunk in out.split(sep)[1:]:
        head, _, patch = chunk.partition("\n")
        # Kopf kann wegen %b mehrzeilig sein: bis zur ersten "diff --git"-Zeile
        body_end = patch.find("diff --git")
        extra = patch[:body_end] if body_end >= 0 else patch
        patch = patch[body_end:] if body_end >= 0 else ""
        h, short, date, author, subject, body = (head + "\n" + extra).split("\x1f", 5)
        files, hunks, cur = [], [], None
        for line in patch.split("\n"):
            if line.startswith("diff --git"):
                cur = {"file": line.split(" b/", 1)[-1], "lines": []}
                files.append(cur)
            elif cur is not None and (line.startswith("+") or line.startswith("-")) and not line.startswith(("+++", "---")):
                if len(cur["lines"]) < 40:
                    cur["lines"].append(line[:400])
                else:
                    cur["more"] = cur.get("more", 0) + 1
            elif cur is not None and line.startswith("@@"):
                m = re.match(r"@@ -(\d+)", line)
                if m and "line" not in cur:
                    cur["line"] = int(m.group(1))
        revert_of = re.search(r"Revert-of: ([0-9a-f]{7,40})", body)
        commits.append({"hash": h, "short": short, "date": date, "author": author, "subject": subject,
                        "revertOf": revert_of.group(1) if revert_of else None,
                        "files": files, "revertable": all(path_ok_for_revert(f["file"]) for f in files) and bool(files)})
    return commits


def revert_commit(h):
    """Macht einen Commit rueckgaengig, isoliert wie beim Bearbeiten."""
    info = git("show", "-s", "--format=%s", h).decode().strip()
    names = [x for x in git("show", "--name-only", "--format=", h).decode().split("\n") if x]
    if not names or not all(path_ok_for_revert(x) for x in names):
        return False, "Der Commit betrifft auch andere Dateien als Manuskripte und Notizen; bitte von Hand zurücknehmen."
    patch = git("show", "--no-color", "--format=", "-U0", h, "--", *names)   # ohne Kontext: Nachbarzeilen duerfen sich geaendert haben
    try:
        git("apply", "-R", "--unidiff-zero", "--check", input=patch)
    except RuntimeError as e:
        return False, "Lässt sich nicht sauber zurücknehmen (die Stellen wurden inzwischen geändert): " + str(e)[:200]
    head = git("rev-parse", "HEAD").decode().strip()
    with tempfile.TemporaryDirectory() as tmp:
        env = {"GIT_INDEX_FILE": os.path.join(tmp, "index")}
        git("read-tree", "HEAD", env=env)
        try:
            git("apply", "-R", "--unidiff-zero", "--cached", input=patch, env=env)
        except RuntimeError as e:
            return False, "Lässt sich im letzten Commit nicht zurücknehmen: " + str(e)[:200]
        tree = git("write-tree", env=env).decode().strip()
    old_blobs = {n: (git("ls-tree", "HEAD", "--", n).decode().split() or [None, None, None])[2] for n in names}
    msg = f"dashboard: Rückgängig: {info}\n\nRevert-of: {h}"
    commit = git("commit-tree", tree, "-p", head, "-m", msg).decode().strip()
    git("update-ref", "HEAD", commit, head)
    git("apply", "-R", "--unidiff-zero", input=patch)   # Arbeitskopie nachziehen (oben geprueft)
    for n in names:   # echten Index nachziehen, wo er dem alten HEAD entsprach
        staged = git("ls-files", "-s", "--", n).decode().split()
        new = git("ls-tree", "HEAD", "--", n).decode().split()
        if staged and new and staged[1] == old_blobs.get(n):
            git("update-index", "--cacheinfo", f"{new[0]},{new[2]},{n}")
    return True, commit[:8]


# ---------------------------------------------------------------- Diff (unkommittierte Aenderungen)
DIFF_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def diff_hunks(rel):
    """Hunks Arbeitskopie gegen HEAD, ohne Kontext. Neue (unversionierte) Dateien: keine."""
    try:
        out = git("diff", "--no-color", "-U0", "HEAD", "--", rel).decode(errors="replace")
    except RuntimeError:
        return []
    hunks, cur, last = [], None, None
    for line in out.split("\n"):
        m = DIFF_RE.match(line)
        if m:
            os_, oc, ns, nc = m.groups()
            cur = {"oldStart": int(os_), "oldCount": int(oc) if oc is not None else 1,
                   "newStart": int(ns), "newCount": int(nc) if nc is not None else 1, "old": [], "new": []}
            hunks.append(cur)
        elif cur is not None and line.startswith("-") and not line.startswith("---"):
            cur["old"].append(line[1:]); last = "old"
        elif cur is not None and line.startswith("+") and not line.startswith("+++"):
            cur["new"].append(line[1:]); last = "new"
        elif cur is not None and line.startswith("\\"):
            cur[last + "NoEol"] = True    # "\ No newline at end of file"
    return hunks


def hunk_patch(rel, h, base):
    """Einzelner Hunk als Patch. git apply nimmt bei Hunks ohne Kontext die Startzeile der
    *Zielseite* als Fundstelle: Eine reine Einfuegung landet genau dort, eine Loeschung beim
    naechsten gleichen Block. Die Zeilennummern aus `git diff HEAD` gelten aber je Seite fuer
    die ganze Datei; andere offene Aenderungen weiter oben verschieben sie. Deshalb beide
    Seiten in die Koordinaten der Datei rechnen, auf die der Patch angewendet wird:
    base="head": approve, Patch auf HEAD; base="work": reject, Patch rueckwaerts auf die Arbeitskopie."""
    oc, nc = len(h["old"]), len(h["new"])
    if base == "head":
        os_ = h["oldStart"]
        ns = (os_ if oc else os_ + 1) if nc else (os_ - 1 if oc else os_)
    else:
        ns = h["newStart"]
        os_ = (ns if nc else ns + 1) if oc else (ns - 1 if nc else ns)
    head = f"@@ -{os_}{'' if oc == 1 else ',' + str(oc)} +{ns}{'' if nc == 1 else ',' + str(nc)} @@"
    noeol = "\\ No newline at end of file\n"
    body = "".join("-" + l + "\n" for l in h["old"]) + (noeol if h.get("oldNoEol") and h["old"] else "")
    body += "".join("+" + l + "\n" for l in h["new"]) + (noeol if h.get("newNoEol") and h["new"] else "")
    return (f"diff --git a/{rel} b/{rel}\n--- a/{rel}\n+++ b/{rel}\n{head}\n{body}").encode()


def apply_hunk(rel, h, action):
    """approve: genau diesen Hunk committen (Arbeitskopie hat ihn schon).
    reject: diesen Hunk in der Arbeitskopie zuruecknehmen (kein Commit).
    Neue Dateien: approve committet die ganze Datei; verwerfen geht nur von Hand."""
    if h.get("newFile"):
        if action != "approve":
            return False, "Neue Datei: Verwerfen bitte von Hand (Datei löschen)."
        head = git("rev-parse", "HEAD").decode().strip()
        blob = git("hash-object", "-w", "--", rel).decode().strip()
        with tempfile.TemporaryDirectory() as tmp:
            env = {"GIT_INDEX_FILE": os.path.join(tmp, "index")}
            git("read-tree", "HEAD", env=env)
            git("update-index", "--add", "--cacheinfo", f"100644,{blob},{rel}", env=env)
            tree = git("write-tree", env=env).decode().strip()
        commit = git("commit-tree", tree, "-p", head, "-m", f"dashboard: {rel} neu übernommen").decode().strip()
        git("update-ref", "HEAD", commit, head)
        if not git("ls-files", "-s", "--", rel).decode().strip():   # echten Index nachziehen, sonst erscheint sie als gelöscht
            git("update-index", "--add", "--cacheinfo", f"100644,{blob},{rel}")
        return True, commit[:8]
    current = {(x["oldStart"], x["newStart"], tuple(x["old"]), tuple(x["new"])) for x in diff_hunks(rel)}
    if (h["oldStart"], h["newStart"], tuple(h["old"]), tuple(h["new"])) not in current:
        return False, "Die Änderung hat sich inzwischen verändert; bitte neu laden."
    if action == "reject":
        git("apply", "-R", "--unidiff-zero", input=hunk_patch(rel, h, "work"))
        return True, "verworfen"
    head = git("rev-parse", "HEAD").decode().strip()
    entry = git("ls-tree", "HEAD", "--", rel).decode().split()
    with tempfile.TemporaryDirectory() as tmp:
        env = {"GIT_INDEX_FILE": os.path.join(tmp, "index")}
        git("read-tree", "HEAD", env=env)
        git("apply", "--unidiff-zero", "--cached", input=hunk_patch(rel, h, "head"), env=env)
        tree = git("write-tree", env=env).decode().strip()
    first = (h["new"] or h["old"] or [""])[0][:50]
    msg = f"dashboard: {rel}:{h['newStart']} übernommen ({'+' + str(len(h['new'])) if h['new'] else ''}{' −' + str(len(h['old'])) if h['old'] else ''}): {first}"
    commit = git("commit-tree", tree, "-p", head, "-m", msg).decode().strip()
    git("update-ref", "HEAD", commit, head)
    staged = git("ls-files", "-s", "--", rel).decode().split()
    new = git("ls-tree", "HEAD", "--", rel).decode().split()
    if staged and entry and new and staged[1] == entry[2]:
        git("update-index", "--cacheinfo", f"{new[0]},{new[2]},{rel}")
    return True, commit[:8]


# ---------------------------------------------------------------- Kontext und Befehle (fuer Claude)
CONTEXT = {"state": None}
LOCKHOLDER = {"id": None, "seen": 0}
COMMANDS = []          # [{id, ...}] vom Agenten an das Dashboard
CONTEXT_FILE = ROOT / ".dashboard-context.json"


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(ROOT), **kw)

    def log_message(self, format, *args):
        pass

    def end_headers(self):
        # Kein Browser-Cache: sonst laeuft nach einem Update noch die alte Seite.
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def send_header(self, key, value):
        # Keine Validatoren: der Browser soll nie mit 304 eine alte Kopie weiterverwenden.
        if key.lower() in ("last-modified", "etag"):
            return
        super().send_header(key, value)

    def send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def proxy_terminal(self):
        """/term/... an ttyd (127.0.0.1:7681) durchreichen, auch den WebSocket. So liegt das
        Terminal auf derselben Herkunft wie das Dashboard, und dessen Tastenkürzel greifen auch dort.
        Fremde Seiten dürfen keinen WebSocket öffnen (Origin-Prüfung)."""
        host = self.headers.get("Host", "")
        if self.headers.get("Upgrade", "").lower() == "websocket" and self.headers.get("Origin", "") != f"http://{host}":
            self.send_error(403, "fremde Herkunft")
            return
        try:
            up = socket.create_connection(("127.0.0.1", TTYD_PORT), timeout=5)
        except OSError:
            self.send_error(502, "Terminal (ttyd) läuft nicht - make dashboard startet es")
            return
        up.settimeout(None)
        path = self.path[len("/term"):] or "/"
        upgrade = self.headers.get("Upgrade", "").lower() == "websocket"
        head = [f"{self.command} {path} {self.request_version}"]
        for k, v in self.headers.items():
            if k.lower() == "host":
                v = f"localhost:{TTYD_PORT}"
            elif k.lower() == "origin":
                v = f"http://localhost:{TTYD_PORT}"
            elif k.lower() in ("connection", "keep-alive") and not upgrade:
                continue
            head.append(f"{k}: {v}")
        if not upgrade:
            # Wichtig: sonst haelt der Browser die Verbindung offen und schickt spaetere
            # Dashboard-Anfragen ueber sie - die landen dann bei ttyd (404).
            head.append("Connection: close")
        up.sendall(("\r\n".join(head) + "\r\n\r\n").encode())
        client = self.connection

        def pipe(a, b):
            try:
                while True:
                    d = a.recv(65536)
                    if not d:
                        break
                    b.sendall(d)
            except OSError:
                pass
            finally:
                for x in (a, b):
                    try:
                        x.shutdown(socket.SHUT_RDWR)
                    except OSError:
                        pass

        t = threading.Thread(target=pipe, args=(up, client), daemon=True)
        t.start()
        pipe(client, up)
        t.join(timeout=2)
        self.close_connection = True

    def do_GET(self):
        if self.path.startswith("/term/") or self.path == "/term":
            return self.proxy_terminal()
        for h in ("If-Modified-Since", "If-None-Match"):
            if h in self.headers:
                del self.headers[h]
        if self.path == "/api/ping":
            return self.send_json(200, {"edit": True})
        if self.path == "/api/context":
            return self.send_json(200, CONTEXT["state"] or {"error": "noch kein Zustand gemeldet"})
        if self.path.startswith("/api/commands"):
            m = re.search(r"since=(\d+)", self.path)
            since = int(m.group(1)) if m else 0
            inst = re.search(r"inst=([\w-]+)", self.path)
            inst = inst.group(1) if inst else None
            now = time.time()
            # Nur eine offene Instanz: wer zuletzt die Sperre hat und sich meldet, besitzt sie.
            if inst and (LOCKHOLDER["id"] is None or now - LOCKHOLDER["seen"] > 6):
                LOCKHOLDER.update(id=inst, seen=now)
            if inst and LOCKHOLDER["id"] == inst:
                LOCKHOLDER["seen"] = now
            owner = LOCKHOLDER["id"] == inst
            return self.send_json(200, {"commands": [c for c in COMMANDS if c["id"] > since] if owner else [], "owner": owner})
        if self.path == "/api/diffs":
            try:
                out = git("diff", "--no-color", "-U0", "--name-only", "HEAD", "--", *LOG_PATHS).decode()
            except RuntimeError:
                out = ""
            files = [f for f in out.split("\n") if f]
            diffs = {f: diff_hunks(f) for f in files}
            try:
                new = git("ls-files", "--others", "--exclude-standard", "--", *LOG_PATHS).decode().split("\n")
            except RuntimeError:
                new = []
            for f in [x for x in new if x and path_ok_for_revert(x)]:
                lines = (ROOT / f).read_text(encoding="utf-8").split("\n")
                diffs[f] = [{"oldStart": 0, "oldCount": 0, "newStart": 1, "newCount": len(lines), "old": [], "new": lines, "newFile": True}]
            return self.send_json(200, {"diffs": diffs})
        if self.path.startswith("/api/diff"):
            m = re.search(r"file=([^&]+)", self.path)
            from urllib.parse import unquote
            rel = unquote(m.group(1)) if m else ""
            if not editable(rel, "marker") and not editable(rel, "text") and not (len(Path(rel).parts) == 1 and rel.endswith(".txt")):
                return self.send_json(403, {"error": "nicht erlaubt"})
            return self.send_json(200, {"file": rel, "hunks": diff_hunks(rel)})
        if self.path.startswith("/api/log"):
            m = re.search(r"n=(\d+)", self.path)
            try:
                return self.send_json(200, {"commits": git_log(min(int(m.group(1)) if m else 200, 1000))})
            except RuntimeError as e:
                return self.send_json(500, {"error": str(e)})
        return super().do_GET()

    def read_json(self):
        return json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")

    def do_POST(self):
        # Schutz gegen fremde Seiten im selben Browser: POST nur von der eigenen Herkunft
        origin = self.headers.get("Origin")
        if origin and origin != f"http://{self.headers.get('Host', '')}":
            return self.send_json(403, {"error": "fremde Herkunft"})
        if self.path == "/api/terminal":
            # Text in die tmux-Sitzung des Terminals tippen und abschicken (Knöpfe Review/Fix)
            try:
                text = self.read_json()["text"]
                assert isinstance(text, str) and text.strip() and "\n" not in text and len(text) < 4000
            except Exception as e:
                return self.send_json(400, {"error": f"Anfrage unlesbar: {e}"})
            try:
                subprocess.run(["tmux", "send-keys", "-t", TMUX_SESSION, "-l", "--", text], check=True, capture_output=True)
                subprocess.run(["tmux", "send-keys", "-t", TMUX_SESSION, "Enter"], check=True, capture_output=True)
            except subprocess.CalledProcessError as e:
                return self.send_json(409, {"error": "tmux-Sitzung nicht erreichbar: " + e.stderr.decode(errors="replace")[:200]})
            return self.send_json(200, {"ok": True})
        if self.path == "/api/takeover":
            try:
                LOCKHOLDER.update(id=self.read_json()["inst"], seen=time.time())
            except Exception as e:
                return self.send_json(400, {"error": str(e)})
            return self.send_json(200, {"ok": True})
        if self.path == "/api/context":
            try:
                st = self.read_json()
                if st.get("instance") and LOCKHOLDER["id"] and st["instance"] != LOCKHOLDER["id"]:
                    return self.send_json(409, {"error": "nicht die aktive Instanz"})
            except Exception as e:
                return self.send_json(400, {"error": str(e)})
            CONTEXT["state"] = st
            try:
                CONTEXT_FILE.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
            except OSError:
                pass
            return self.send_json(200, {"ok": True})
        if self.path == "/api/command":
            try:
                cmd = self.read_json()
            except Exception as e:
                return self.send_json(400, {"error": str(e)})
            cmd["id"] = (COMMANDS[-1]["id"] + 1) if COMMANDS else 1
            COMMANDS.append(cmd)
            del COMMANDS[:-50]
            return self.send_json(200, {"ok": True, "id": cmd["id"]})
        if self.path == "/api/hunk":
            try:
                req = self.read_json()
                rel, h, action = req["file"], req["hunk"], req["action"]
                assert action in ("approve", "reject")
            except Exception as e:
                return self.send_json(400, {"error": f"Anfrage unlesbar: {e}"})
            if not editable(rel, "marker") and not (len(Path(rel).parts) == 1 and rel.endswith(".txt")):
                return self.send_json(403, {"error": f"nicht erlaubt: {rel}"})
            with LOCK:
                try:
                    ok, info = apply_hunk(rel, h, action)
                except RuntimeError as e:
                    ok, info = False, str(e)[:300]
            return self.send_json(200 if ok else 409, {"ok": ok, "info": info} if ok else {"error": info})
        if self.path == "/api/revert":
            try:
                req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                h = req["hash"]
                assert re.fullmatch(r"[0-9a-f]{7,40}", h)
            except Exception as e:
                return self.send_json(400, {"error": f"Anfrage unlesbar: {e}"})
            with LOCK:
                try:
                    ok, info = revert_commit(h)
                except RuntimeError as e:
                    ok, info = False, str(e)[:300]
            return self.send_json(200 if ok else 409, {"ok": ok, "info": info} if ok else {"error": info})
        if self.path != "/api/edit":
            return self.send_json(404, {"error": "unbekannt"})
        try:
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            rel, line, old, new = req["file"], int(req["line"]), req["old"], req.get("new")
            label = req.get("label") or ""
            kind = req.get("kind", "text")
        except Exception as e:
            return self.send_json(400, {"error": f"Anfrage unlesbar: {e}"})
        path = editable(rel, kind)
        if not path or not path.exists():
            return self.send_json(403, {"error": f"nicht bearbeitbar: {rel}"})
        if kind == "marker" and (new is None or MARK_RE.sub("", old) != MARK_RE.sub("", new)):
            return self.send_json(403, {"error": "Zeitmarken-Änderung darf nur die Markierung ändern"})
        with LOCK:
            text = path.read_text(encoding="utf-8")
            lines = text.split("\n")
            block = old.split("\n")
            n = len(block)
            if not (1 <= line <= len(lines) - n + 1) or lines[line - 1:line - 1 + n] != block:
                cur = lines[line - 1] if 1 <= line <= len(lines) else None
                return self.send_json(409, {"error": "Die Zeile hat sich inzwischen geändert.", "current": cur})
            new_lines = None if new is None else new.split("\n")
            lines[line - 1:line - 1 + n] = [] if new_lines is None else new_lines
            path.write_text("\n".join(lines), encoding="utf-8")
            what = (f"{n} Zeilen gelöscht" if n > 1 else "gelöscht") if new is None else (label or "bearbeitet")
            ok, info = commit_line(str(path.relative_to(ROOT)), old, new_lines, f"dashboard: {rel}:{line} {what}", hint=line)
        return self.send_json(200, {"saved": True, "committed": ok, "info": info})


def watch_self():
    """Startet den Server neu, wenn sich serve.py aendert (kein manueller Neustart noetig)."""
    me = Path(__file__).resolve()
    start = me.stat().st_mtime
    while True:
        time.sleep(1)
        try:
            if me.stat().st_mtime != start:
                print("serve.py geändert, starte neu …", flush=True)
                os.execv(sys.executable, [sys.executable, str(me), *sys.argv[1:]])
        except OSError:
            pass


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    ThreadingHTTPServer.allow_reuse_address = True
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=watch_self, daemon=True).start()
    print(f"Dashboard: http://localhost:{port}/dashboard/  (Ctrl-C beendet)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
