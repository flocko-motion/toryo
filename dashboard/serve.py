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
import os
import subprocess
import sys
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = threading.Lock()


def editable(rel, kind):
    """Text: nur lichen.txt und Figurenblaetter. Zeitmarken (Timeline): alle Notizen."""
    p = (ROOT / rel).resolve()
    try:
        r = p.relative_to(ROOT)
    except ValueError:
        return None
    parts = r.parts
    if kind == "text":
        if r.as_posix() == "lichen.txt" or (parts[:2] == ("notes", "characters") and r.suffix == ".md"):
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


def replace_once(text, old, new_lines):
    """Ersetzt die Zeile `old` (muss genau einmal vorkommen). new_lines=None loescht."""
    lines = text.split("\n")
    idx = [i for i, l in enumerate(lines) if l == old]
    if len(idx) != 1:
        return None
    i = idx[0]
    lines[i:i + 1] = [] if new_lines is None else new_lines
    return "\n".join(lines)


def commit_line(rel, old, new_lines, message):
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
    new_text = replace_once(head_text, old, new_lines)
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
        st_new = replace_once(st_text, old, new_lines)
        if st_new is not None:
            b2 = git("hash-object", "-w", "--stdin", input=st_new.encode()).decode().strip()
            git("update-index", "--cacheinfo", f"{mode},{b2},{rel}")
    return True, commit[:8]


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

    def do_GET(self):
        for h in ("If-Modified-Since", "If-None-Match"):
            if h in self.headers:
                del self.headers[h]
        if self.path == "/api/ping":
            return self.send_json(200, {"edit": True})
        return super().do_GET()

    def do_POST(self):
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
            if not (1 <= line <= len(lines)) or lines[line - 1] != old:
                cur = lines[line - 1] if 1 <= line <= len(lines) else None
                return self.send_json(409, {"error": "Die Zeile hat sich inzwischen geändert.", "current": cur})
            new_lines = None if new is None else new.split("\n")
            lines[line - 1:line] = [] if new_lines is None else new_lines
            path.write_text("\n".join(lines), encoding="utf-8")
            what = "gelöscht" if new is None else (label or "bearbeitet")
            ok, info = commit_line(str(path.relative_to(ROOT)), old, new_lines, f"dashboard: {rel}:{line} {what}")
        return self.send_json(200, {"saved": True, "committed": ok, "info": info})


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Dashboard: http://localhost:{port}/dashboard/  (Ctrl-C beendet)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
