#!/usr/bin/env python3
"""Erzeugt toryo.html aus toryo.txt und template.html.

Single Source of Truth ist toryo.txt; das HTML ist ein Build-Artefakt.
Reine Standardbibliothek, keine Dependencies.

    python3 build/build.py [quelle.txt] [build/template.html] [ausgabe.html]

Konventionen im .txt (kein zusaetzliches Markup noetig):
  - Kopf = "schluessel: wert"-Zeilen bis zur ersten Leerzeile. Erkannte
    Schluessel (alle optional, Reihenfolge egal):
      title      Titel; ein Klammerteil "(投了)" wird als Schriftzeichen gesetzt
      subtitle   Untertitel
      author     Credits ("von ...")
      epigraph   Motto unter dem Titel
      license    Lizenzangabe (z.B. "CC BY-SA 4.0")
      link       Autoren-Website (z.B. "fmnoel.de"); wird verlinkt
    Unbekannte Schluessel brechen den Build ab (Tippfehler sollen auffallen).
    Fehlt der Kopf (erste Zeile keine Kopfzeile, z.B. lichen.txt), kommt der
    Titel aus dem Dateinamen.
  - Leerzeile trennt Absaetze (im Fliesstext).
  - "# Titel" am Anfang eines Absatzes = Kapitelueberschrift.
  - [https://...]      = wird zur nummerierten Endnote.
  - Zeile "Ende" allein = Schlussmarke.
  - [name] allein auf einer Zeile = Navigations-Tag, wird beim Build entfernt
    (z.B. [kessler] ueber dem Absatz, in dem Kessler spricht/handelt).
  - wort[Figur] direkt am Wort (z.B. "die Biologin[Merian]", "sie[Merian]") =
    Figuren-Tag fuer das Dashboard, wird beim Build entfernt. Erkannt werden nur
    Aliase aus notes/characters/*.md ({Figur: ...}), damit andere Klammern
    unberuehrt bleiben.
  - Zeile, die mit %% beginnt = Notiz (%% TODO: ... = offene Aufgabe), und
    %%...%% mitten im Satz = kurze Notiz: werden beim Build entfernt; offene
    TODOs erzeugen einen Hinweis.
  - {@Ort} = Ortsmarke (Referenz auf notes/locations.md), wird entfernt.
  - {Setup Name} / {Payoff Name} = Setup und Payoff fuer die Pruefung im
    Dashboard, werden beim Build entfernt.
  - {Name = Zeit | Figur} irgendwo im Text = Zeitmarke fuer die Timeline des
    Dashboards (Szene oder Moment in einer Szene), wird beim Build entfernt.
"""
import hashlib
import html
import re
import sys
from datetime import datetime
from pathlib import Path

# Optional ein einzelnes Leerzeichen vor der Klammer schlucken, damit die
# hochgestellte Ziffer eng am Wort sitzt.
FN_RE = re.compile(r"[ \t]?\[(https?://[^\]\s]+)\]")

# Navigations-Tags: eine Zeile, die nur aus [wort] besteht (z.B. [kessler]).
# Greift NICHT bei Fussnoten [https://...] (nicht die ganze Zeile, enthaelt :/.)
# und nicht bei Ultraglot-Saetzen (ganzer Satz, nicht bloss ein Klammerwort).
TAG_LINE_RE = re.compile(r"(?m)^[ \t]*\[[A-Za-zÀ-ÿ_-]+\][ \t]*\n?")

# Kopfzeile "schluessel: wert". Der Wert darf weitere Doppelpunkte enthalten.
HEAD_RE = re.compile(r"^([a-z_]+):[ \t]+(.*)$")
# Kommentare unter dem Text (giscus, gestuetzt auf GitHub Discussions).
# repo_id und category_id stehen im Konfigurator auf https://giscus.app,
# sobald das Repository oeffentlich ist, Discussions aktiv sind und die
# giscus-App Zugriff hat. Solange beide leer sind, bleibt der Block weg.
GISCUS = {
    # Eigenes Thema; die Datei muss mit "Access-Control-Allow-Origin: *"
    # ausgeliefert werden, weil giscus sie als crossorigin-Stylesheet laedt.
    # Ohne den Kopf faellt die Darstellung auf GitHub-Blau zurueck.
    "theme": "https://www.fmnoel.de/toryo/giscus.css",
    "repo": "flocko-motion/toryo",
    "repo_id": "R_kgDOUZWngw",
    "category": "Announcements",
    "category_id": "DIC_kwDOUZWng84DFvi3",
}

LABEL_COMMENTS = {"de": "Kommentare", "en": "Comments"}


def render_comments(lang: str, label: str = "", term: str = "") -> str:
    """giscus-Einbettung; leer, solange die Kennungen fehlen.

    Ohne `term` haengt der Faden am Pfad der Seite. Die Startseite ist unter
    zwei Pfaden erreichbar (/toryo und /toryo/index.html) und bekommt darum
    einen festen Begriff, damit beide denselben Faden oeffnen.
    """
    if not (GISCUS["repo_id"] and GISCUS["category_id"]):
        return ""
    label = label or LABEL_COMMENTS.get(lang, LABEL_COMMENTS["de"])
    mapping = (
        f'              data-mapping="specific"\n'
        f'              data-term="{term}"\n'
        if term else
        '              data-mapping="pathname"\n'
        '              data-strict="1"\n'
    )
    return (
        '<section class="comments">\n'
        f'      <h2 class="comments-label">{label}</h2>\n'
        '      <script src="https://giscus.app/client.js"\n'
        f'              data-repo="{GISCUS["repo"]}"\n'
        f'              data-repo-id="{GISCUS["repo_id"]}"\n'
        f'              data-category="{GISCUS["category"]}"\n'
        f'              data-category-id="{GISCUS["category_id"]}"\n'
        f'{mapping}'
        '              data-reactions-enabled="1"\n'
        '              data-emit-metadata="0"\n'
        '              data-input-position="bottom"\n'
        f'              data-theme="{GISCUS["theme"]}"\n'
        f'              data-lang="{lang}"\n'
        '              data-loading="lazy"\n'
        '              crossorigin="anonymous"\n'
        '              async>\n'
        '      </script>\n'
        '    </section>'
    )


HEAD_KEYS = ("title", "subtitle", "author", "contact", "epigraph", "license",
             "link", "lang")

# Ein Absatz, der nur aus einem dieser Woerter besteht, wird als Schlussmarke
# gesetzt (zentriert, gesperrt) statt als Fliesstext.
END_WORDS = ("Ende", "End", "Tōryō")

# Sprachabhaengige Beschriftungen. Die Sprache kommt aus dem Kopf ("lang: en"),
# Vorgabe ist Deutsch.
LABELS = {
    "de": {"notes": "Anmerkungen", "end": "Ende", "back": "zurueck", "stand": "Stand"},
    "en": {"notes": "Notes",       "end": "End",  "back": "back",    "stand": "Updated"},
}


def labels(head: dict) -> dict:
    return LABELS.get(head.get("lang", "de"), LABELS["de"])


def version_line(src: Path, lang: str = "de") -> str:
    """Versionsmarke einer Quelldatei: "Stand JJJJ-MM-TT · <kuerzel>".

    Das Datum ist die letzte Aenderung der Quelle, das Kuerzel die ersten
    sechs Stellen ihres SHA-256. Das Datum ist lesbar, das Kuerzel entscheidet:
    gleiches Kuerzel = identischer Text, egal wie die Kopie entstanden ist.
    """
    if not src.exists():
        return ""
    raw = src.read_bytes()
    stamp = datetime.fromtimestamp(src.stat().st_mtime).strftime("%Y-%m-%d")
    digest = hashlib.sha256(raw).hexdigest()[:6]
    label = LABELS.get(lang, LABELS["de"])["stand"]
    return f"{label} {stamp} \u00b7 {digest}"


def head_en() -> dict:
    """Kopfdaten der Uebersetzung, fuer die zweisprachige Startseite."""
    src = Path("toryo-en.txt")
    if not src.exists():
        return {}
    try:
        return parse_head(src.read_text(encoding="utf-8").split("\n"))[0]
    except SystemExit:
        return {}


def edition_en(current_lang: str) -> str:
    """Zeile der englischen Fassung auf der Startseite.

    Solange toryo-en.txt fehlt, steht dort ein Hinweis statt toter Links.
    """
    pending = ('<div class="edition"><div class="edition-name pending">'
               "English &mdash; in Vorbereitung</div></div>")
    src_en = Path("toryo-en.txt")
    if not src_en.exists():
        return pending
    return (
        '<div class="edition">\n'
        '        <div class="edition-name"><a href="toryo-en.html">English &mdash; read</a></div>\n'
        '        <div class="formats">\n'
        '          <a href="toryo-en-a5.pdf">PDF&nbsp;A5</a>\n'
        '          <a href="toryo-en-a4.pdf">PDF&nbsp;A4</a>\n'
        '          <a href="toryo-en.epub">EPUB</a>\n'
        '          <a href="toryo-en.txt">TXT</a>\n'
        "        </div>\n"
        f'        <div class="stamp">{esc(version_line(src_en, "en"))}</div>\n'
        "      </div>"
    )


def esc(s: str) -> str:
    return html.escape(s, quote=False)


# --- Typst ---------------------------------------------------------------
# In Typst leiten diese Zeichen Markup ein und muessen maskiert werden.
TYP_SPECIAL = "\\#$*_`<>@[]"


def esc_typ(s: str) -> str:
    return "".join("\\" + c if c in TYP_SPECIAL else c for c in s)


def render_para_typ(s: str, fns: list) -> str:
    """Absatztext fuer Typst; [url] wird zur hochgestellten Endnoten-Ziffer."""
    out = []
    last = 0
    for m in FN_RE.finditer(s):
        out.append(esc_typ(s[last:m.start()]))
        n = len(fns) + 1
        fns.append(m.group(1))
        out.append(f"#super[{n}]")
        last = m.end()
    out.append(esc_typ(s[last:]))
    return "".join(out)


def parse_head(lines: list):
    """Kopf lesen: 'schluessel: wert'-Zeilen bis zur ersten Leerzeile.

    Gibt (kopf-dict, index der ersten Fliesstextzeile) zurueck.
    """
    head = {}
    idx = 0
    first = next((ln for ln in lines if ln.strip()), "")
    if not HEAD_RE.match(first.strip()):
        return head, 0            # kein Kopf (z.B. lichen.txt): Text ab Zeile 1
    for idx, ln in enumerate(lines):
        if not ln.strip():
            idx += 1
            break
        m = HEAD_RE.match(ln.strip())
        if not m:
            raise SystemExit(
                f"build: Zeile {idx + 1} ist keine Kopfzeile 'schluessel: wert':\n  {ln}"
            )
        key, val = m.group(1), m.group(2).strip()
        if key not in HEAD_KEYS:
            raise SystemExit(
                f"build: unbekannter Kopf-Schluessel '{key}' in Zeile {idx + 1}. "
                f"Erlaubt: {', '.join(HEAD_KEYS)}"
            )
        head[key] = val
    else:
        idx = len(lines)
    return head, idx


def link_label(link: str) -> str:
    """Anzeigetext fuer einen Link: ohne Schema, ohne 'www.', ohne Schraegstrich."""
    return re.sub(r"^https?://(www\.)?", "", link).rstrip("/")


def render_license(license_text: str, link: str) -> str:
    """Lizenzzeile unter den Credits; der Link wird klickbar."""
    parts = []
    if license_text:
        parts.append(esc(license_text))
    if link:
        href = link if link.startswith(("http://", "https://")) else f"https://{link}"
        parts.append(
            f'<a class="site-link" href="{esc(href)}" '
            f'rel="noopener noreferrer">{esc(link_label(link))}</a>'
        )
    if not parts:
        return ""
    return '<div class="license">' + ' <span class="sep">&middot;</span> '.join(parts) + "</div>"


HEADING_RE = re.compile(r"^#{1,6}\s+(.*?)\s*$")


def heading_split(b: list):
    """(Ueberschrift oder None, restliche Zeilen) eines Blocks."""
    m = HEADING_RE.match(b[0])
    return (m.group(1), b[1:]) if m else (None, b)


def split_blocks(text: str):
    """Text in Bloecke zerlegen (durch Leerzeilen getrennt)."""
    blocks = []
    for raw in re.split(r"\n[ \t]*\n", text.strip("\n")):
        lines = [ln.rstrip() for ln in raw.split("\n") if ln.strip()]
        if lines:
            blocks.append(lines)
    return blocks


def render_para(s: str, fns: list) -> str:
    """Absatztext escapen und [url] durch Fussnoten-Anker ersetzen."""
    out = []
    last = 0
    for m in FN_RE.finditer(s):
        out.append(esc(s[last:m.start()]))
        n = len(fns) + 1
        fns.append(m.group(1))
        out.append(
            f'<sup class="fn-ref"><a id="fnref{n}" href="#fn{n}">{n}</a></sup>'
        )
        last = m.end()
    out.append(esc(s[last:]))
    return "".join(out)


def render_title(title: str):
    """Titel in Romaji-Teil und Schriftzeichen-Teil (in Klammern) trennen."""
    m = re.match(r"^(.*?)\s*\(([^)]*)\)\s*$", title)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return title.strip(), ""


TXT_WIDTH = 72


def build_text(tpl, out, head, title, title_main, title_seal,
               subtitle, credits, epigraph_text, body_blocks, version="") -> int:
    """Lesbare Plaintext-Fassung; Quellen werden zu [1] plus Liste am Schluss."""
    import textwrap
    import unicodedata

    def cols(s: str) -> int:
        """Darstellungsbreite: CJK-Zeichen belegen zwei Spalten."""
        return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)

    def centre(s: str) -> str:
        out_ = []
        for ln in s.split("\n"):
            pad = max(0, (TXT_WIDTH - cols(ln)) // 2)
            out_.append((" " * pad + ln).rstrip())
        return "\n".join(out_)

    def wrap(s: str, indent: str = "") -> str:
        return textwrap.fill(
            s, width=TXT_WIDTH, initial_indent=indent, subsequent_indent=indent,
            break_long_words=False, break_on_hyphens=False,
        )

    lab = labels(head)
    fns: list = []
    parts = []
    for b in body_blocks:
        h, b = heading_split(b)
        if h is not None:
            parts.append(centre("* * *") + "\n\n" + centre(h.upper()))
            if not b:
                continue
        joined = " ".join(b).strip()
        if joined in END_WORDS:
            parts.append(centre(joined))
            break
        # [url] durch [n] ersetzen und die Quelle merken
        def _sub(m):
            fns.append(m.group(1))
            return f"[{len(fns)}]"
        parts.append(wrap(FN_RE.sub(_sub, joined)))
    body_txt = "\n\n".join(parts)

    notes_txt = ""
    if fns:
        lines_ = [centre(lab["notes"]), ""]
        # URLs nicht umbrechen: sie sollen kopierbar auf einer Zeile stehen.
        for i, url in enumerate(fns, 1):
            lines_.append(f"  [{i}] {url}")
        notes_txt = "\n".join(lines_)

    tagline = "\n".join(
        centre(x) for x in (subtitle, credits, head.get("contact", "")) if x
    )
    lic = " · ".join(x for x in (
        head.get("license", ""),
        link_label(head["link"]) if head.get("link") else "",
    ) if x)

    page = tpl.read_text(encoding="utf-8")
    for k, v in {
        "{{TITLE_SEAL}}": centre(title_seal),
        "{{TITLE_MAIN}}": centre(title_main.upper()),
        "{{TAGLINE}}": tagline,
        "{{LICENSE}}": centre(lic),
        "{{EPIGRAPH}}": wrap(epigraph_text, indent="  "),
        "{{VERSION}}": centre(version),
        "{{BODY}}": body_txt,
        "{{FOOTNOTES}}": notes_txt,
    }.items():
        page = page.replace(k, v)

    out.write_text(page, encoding="utf-8")
    print(f"build: {out} geschrieben ({len(fns)} Anmerkungen, {len(body_blocks)} Bloecke)")
    return 0


def build_typst(tpl, out, head, title, title_main, title_seal,
                subtitle, credits, epigraph_text, body_blocks, version="") -> int:
    """Typst-Quelle schreiben; typst compile macht daraus das PDF."""
    lab = labels(head)
    fns: list = []
    body_parts = []
    for b in body_blocks:
        h, b = heading_split(b)
        if h is not None:
            body_parts.append('#v(1.6em)\n#align(center)[#text(size: 8pt, tracking: 2.5pt)'
                              f'[{esc_typ(h.upper())}]]\n#v(0.6em)')
            if not b:
                continue
        joined = " ".join(b).strip()
        if joined in END_WORDS:
            body_parts.append('#v(2em)\n#align(center)[#text(size: 7pt, '
                              'tracking: 3pt, fill: luma(110))'
                              f'[{esc_typ(joined.upper())}]]')
            break
        body_parts.append(render_para_typ(joined, fns))
    body_typ = "\n\n".join(body_parts)

    if fns:
        items = "\n".join(
            f'  [{i}], [#link("{u}")[{esc_typ(u)}]],' for i, u in enumerate(fns, 1)
        )
        notes_typ = (
            "#pagebreak()\n"
            f'#text(size: 7pt, tracking: 2.5pt, fill: luma(110))[{lab["notes"].upper()}]\n'

            "#v(0.8em)\n"
            "#set text(size: 7.5pt)\n"
            "#table(columns: (1.2em, 1fr), stroke: none, inset: 3pt,\n"
            f"{items}\n)"
        )
    else:
        notes_typ = ""

    tagline = []
    if subtitle:
        tagline.append(f"#emph[{esc_typ(subtitle)}]")
    if credits:
        tagline.append(f"#v(0.3em)\n#text(size: 9pt)[{esc_typ(credits)}]")
    if head.get("contact"):
        c = head["contact"]
        tagline.append(
            f'#v(0.2em)\n#text(size: 8pt)[#link("mailto:{c}")[#text(fill: mute)[{esc_typ(c)}]]]'
        )

    lic_parts = []
    if head.get("license"):
        lic_parts.append(esc_typ(head["license"]))
    if head.get("link"):
        ln = head["link"]
        href = ln if ln.startswith(("http://", "https://")) else f"https://{ln}"
        lic_parts.append(f'#link("{href}")[{esc_typ(link_label(ln))}]')
    license_typ = " · ".join(lic_parts)

    page = tpl.read_text(encoding="utf-8")
    for k, v in {
        "{{LANG}}": head.get("lang", "de"),
        "{{DOC_TITLE}}": title.replace('"', "'"),
        "{{DOC_AUTHOR}}": credits.replace("von ", "").split(",")[0].replace('"', "'"),
        "{{TITLE_SEAL}}": esc_typ(title_seal),
        "{{TITLE_MAIN}}": esc_typ(title_main),
        "{{TAGLINE}}": "\n".join(tagline),
        "{{LICENSE}}": license_typ,
        "{{EPIGRAPH}}": esc_typ(epigraph_text),
        "{{COVER_SUBTITLE}}": esc_typ(subtitle),
        "{{COVER_AUTHOR}}": esc_typ(re.sub(r",.*$", "", credits).strip()),
        "{{VERSION}}": esc_typ(version),
        "{{BODY}}": body_typ,
        "{{FOOTNOTES}}": notes_typ,
    }.items():
        page = page.replace(k, v)

    out.write_text(page, encoding="utf-8")
    print(f"build: {out} geschrieben ({len(fns)} Anmerkungen, {len(body_blocks)} Bloecke)")
    return 0


def figure_aliases(root: Path) -> set:
    """Aliase aus den Figurenblaettern ({Figur: a, b | ...} in notes/characters/*.md)."""
    out = set()
    for f in sorted((root / "notes" / "characters").glob("*.md")):
        m = re.search(r"\{Figur:\s*([^}|]+)", f.read_text(encoding="utf-8"))
        if m:
            out.update(a.strip().lower() for a in m.group(1).split(",") if a.strip())
    return out


def strip_inline_tags(raw: str, aliases: set) -> str:
    """Entfernt wort[Figur]-Tags (nur bekannte Aliase, direkt am Wort)."""
    return re.sub(r"(?<=[^\s\[\]])\[([^\[\]\n]{1,40})\]",
                  lambda m: "" if m.group(1).strip().lower() in aliases else m.group(0), raw)


def main() -> int:
    here = Path(__file__).resolve().parent
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "toryo.txt")
    tpl = Path(sys.argv[2] if len(sys.argv) > 2 else here / "template.html")
    out = Path(sys.argv[3] if len(sys.argv) > 3 else "toryo.html")

    raw = src.read_text(encoding="utf-8")
    todos = re.findall(r"(?mi)^[ \t]*%%\s?TODO\b.*$|%%\s*TODO\b[^%\n]*%%", raw)
    if todos:
        print(f"build: Hinweis: {len(todos)} offene TODOs in {src} (werden nicht gedruckt)", file=sys.stderr)
    raw = re.sub(r"(?m)^[ \t]*%%.*(\n|$)", "", raw)          # Notizzeilen entfernen
    raw = re.sub(r"[ \t]?%%[^%\n]+%%", "", raw)               # Notizen im Satz entfernen
    raw = TAG_LINE_RE.sub("", raw)   # Navigations-Tags entfernen
    raw = strip_inline_tags(raw, figure_aliases(here.parent))   # wort[Figur]-Tags entfernen
    raw = re.sub(r"[ \t]?\{[^{}\n]*=[^{}\n]*\}", "", raw)    # Zeitmarken entfernen
    raw = re.sub(r"[ \t]?\{(?:Setup|Payoff)\s+[^{}\n]+\}", "", raw)   # Setup/Payoff entfernen
    raw = re.sub(r"[ \t]?\{@[^{}\n]+\}", "", raw)   # Ortsmarken entfernen

    lines = raw.split("\n")
    head, body_start = parse_head(lines)
    if not head:
        head = {"title": src.stem.capitalize()}
        print(f"build: Hinweis: {src} hat keinen Kopf, Titel aus dem Dateinamen: {head['title']}", file=sys.stderr)

    title = head.get("title", "")
    subtitle = head.get("subtitle", "")
    credits = head.get("author", "")
    epigraph_text = head.get("epigraph", "")

    title_main, title_seal = render_title(title)
    body_blocks = split_blocks("\n".join(lines[body_start:]))
    version = version_line(src, head.get("lang", "de"))
    is_typ = out.suffix == ".typ"

    if out.suffix == ".txt":
        return build_text(
            tpl, out, head, title, title_main, title_seal,
            subtitle, credits, epigraph_text, body_blocks, version,
        )

    if is_typ:
        return build_typst(
            tpl, out, head, title, title_main, title_seal,
            subtitle, credits, epigraph_text, body_blocks, version,
        )

    # Untertitel / Credits.
    tagline_html = "\n      ".join(
        f'<div class="{cls}">{esc(ln)}</div>'
        for cls, ln in (("subtitle", subtitle), ("author", credits)) if ln
    )

    if head.get("contact"):
        c = head["contact"]
        tagline_html += (
            f'\n      <div class="contact">'
            f'<a href="mailto:{esc(c)}">{esc(c)}</a></div>'
        )

    license_html = render_license(head.get("license", ""), head.get("link", ""))

    # Epigraph.
    epigraph_html = (
        f'<aside class="epigraph">{esc(epigraph_text)}</aside>' if epigraph_text else ""
    )

    # Fliesstext.
    lab = labels(head)
    fns: list = []
    body_html = []
    for b in body_blocks:
        h, b = heading_split(b)
        if h is not None:
            body_html.append(f'<h2 class="chapter">{esc(h)}</h2>')
            if not b:
                continue
        joined = " ".join(b).strip()
        if joined in END_WORDS:
            body_html.append(
                f'<div class="end" aria-label="{lab["end"]}">'
                f'<span>{esc(joined)}</span></div>')
            break
        body_html.append(f"<p>{render_para(joined, fns)}</p>")
    body_html = "\n      ".join(body_html)

    # Endnoten.
    if fns:
        items = []
        for i, url in enumerate(fns, 1):
            items.append(
                f'<li id="fn{i}"><a class="fn-link" href="{esc(url)}" '
                f'target="_blank" rel="noopener noreferrer">{esc(url)}</a> '
                f'<a class="fn-back" href="#fnref{i}" aria-label="{lab["back"]}">&#8617;</a></li>'
            )
        notes_html = (
            '<footer class="notes">\n'
            f'      <h2 class="notes-label">{lab["notes"]}</h2>\n'
            '      <ol class="notes-list">\n        '
            + "\n        ".join(items)
            + "\n      </ol>\n    </footer>"
        )
    else:
        notes_html = ""

    page = tpl.read_text(encoding="utf-8")
    repl = {
        "{{HEAD_TITLE}}": esc(title),
        "{{STEM}}": out.stem,
        "{{TITLE_SEAL}}": esc(title_seal),
        "{{TITLE_MAIN}}": esc(title_main),
        "{{TAGLINE}}": tagline_html,
        "{{LICENSE}}": license_html,
        "{{LANG}}": head.get("lang", "de"),
        "{{EDITION_EN}}": edition_en(head.get("lang", "de")),
        "{{SUBTITLE}}": esc(subtitle),
        "{{AUTHOR}}": esc(credits),
        "{{COMMENTS_INDEX}}": render_comments(
            head.get("lang", "de"), label="Kommentare · Comments", term="Tōryō"
        ),
        "{{CONTACT}}": (
            f'<div class="contact"><a href="mailto:{esc(head["contact"])}">'
            f'{esc(head["contact"])}</a></div>' if head.get("contact") else ""
        ),
        "{{EPIGRAPH_PLAIN}}": esc(epigraph_text),
        "{{SUBTITLE_EN}}": esc(head_en().get("subtitle", "")),
        "{{EPIGRAPH_EN}}": esc(head_en().get("epigraph", "")),
        "{{EPIGRAPH}}": epigraph_html,
        "{{VERSION}}": esc(version),
        "{{BODY}}": body_html,
        "{{FOOTNOTES}}": notes_html,
        "{{COMMENTS}}": render_comments(head.get("lang", "de")),
    }
    for k, v in repl.items():
        page = page.replace(k, v)

    out.write_text(page, encoding="utf-8")
    print(f"build: {out} geschrieben ({len(fns)} Anmerkungen, {len(body_blocks)} Bloecke)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
