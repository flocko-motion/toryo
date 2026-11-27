# Dashboard

{Besitzer: Claude}

Spezifikation der Markierungen und des Dashboards, Stand 27.11.2026. Von Claude gepflegt.

Werkzeug für den Überblick über das Mosaik (Tōryō + Lichen). Änderungen in den Quelldateien zeigt das Dashboard nach spätestens 2 s (fragt die Dateien selbst ab). Entscheidungen dazu: `notes/decisions.md`.

**Technik.** `dashboard/index.html`, eine Datei (HTML/CSS/JS, ohne Abhängigkeiten), parst die Quellen im Browser. `make dashboard` startet `dashboard/serve.py` (nur 127.0.0.1, Port 8000) und öffnet `http://localhost:8000/dashboard/` (nötig, weil eine Seite unter `file://` keine lokalen Dateien laden darf). Tabs sind per Adresse verlinkbar (`#timeline`, `#c:Hogarth`). Darf öffentlich werden; wie, ist offen. Die Dateiliste steht oben im Skript (`FILES`) und muss bei Umbenennungen nachgezogen werden.

**Dateien.** Manuskripte `lichen.txt`, `toryo.txt` (Florian); `notes/world.md` (Welt: Überindividuelles), `notes/plot-lichen.md`, `notes/plot-toryo.md` (Plot: was Figuren in der Welt tun), `notes/decisions.md` (Claude); `notes/characters/*.md` (eine Datei pro Figur plus `ensemble.md`, Florian + Claude). Die Figurendateien werden über das Verzeichnislisting gefunden; für einen Server ohne Listing listet `notes/characters/index.txt` die Dateinamen.

**Tabs und Spalten.** Tabs in drei Zeilen (Manuskripte und Ansichten · Ensemble und Figuren · Claudes Dokumente). Das Dashboard hat immer zwei Spalten mit verschiebbarem Trenner: Ein Tab wird in eine Spalte gezogen oder angeklickt (öffnet in der aktiven Spalte, umrandet). Links öffnen in derselben Spalte, mit Shift-Klick in der anderen. Jede Spalte hat eigene Zurück/Vor-Knöpfe (◀ ▶) mit Scrollposition je Eintrag. Figuren zeigen Unterseiten (Blatt, Timeline, Erwähnungen). ⤢ gibt einer Spalte vorübergehend die volle Breite. Adresse: `#ansichtLinks|ansichtRechts[|!spalte]`, z. B. `#c:Merian/events|c:Merian`, `#timeline|d:lichen:12`.

**Querverlinkung.** Jeder Figurenalias wird überall zum Link, Ereignis- und Epochennamen überall ausser in den Manuskripten (dort zu viele Fehltreffer wie „Krieg“), auch innerhalb der Markierungen. Ein Ereignislink öffnet die Timeline, zentriert und hervorgehoben auf dieses Ereignis; in der Timeline führt ein Klick auf ein Ereignis zur Fundstelle. Nur an Wortgrenzen („Cairns-Smith“ ≠ Cairns). Klein geschriebene Aliase („die Biologin“) nur in Dateien der eigenen Geschichte. Zeilen `[name]` im Manuskript werden zum Figurenlink.

**Besitzer-Kopf.** Jede Notizdatei trägt oben `{Besitzer: Claude}`, `{Besitzer: Florian}` oder `{Besitzer: Florian + Claude}`, dazu ein Satz, was das heisst. Zweck: Eine spätere Sitzung soll Claudes Notizen und Lesarten nicht für Florians Aussagen halten.

**Zeit = Tōryō-Zeit (T).** T+0 = Moment, in dem der Leser liest. Nur relative Angaben, keine Jahreszahlen.

**Konvention Ereignis** (irgendwo in einer Notizzeile, Rest der Zeile = Beschreibung):
- `{Name = Zeit | Figur, Figur | Flag} Beschreibung`. Name Pflicht und eindeutig (Punkte erlaubt: `Lien.geburt`).
- Zeit absolut `T+8`, `T-14`, `~T+65`, Spanne `T+8..T+10`, oder relativ zu jedem anderen Ereignis/jeder Epoche: `Krieg+2`, `Krieg.ende-0.5`, `Krieg..Abschaltung`. Ohne Zusatz meint ein Anker den Anfang. `~` vererbt sich.
- Flag `*` = Geburt, `†` = Tod. Figur `Welt` für Weltereignisse.
- Status aus der Zeile: „(open)/(offen)“ = offen, „(proposed)/(vorgeschlagen)/Kandidat“ = vorgeschlagen, Zeile beginnt mit `~~` = verworfen (standardmässig ausgeblendet), sonst gesetzt.
- Marker in Inline-Code oder Codeblöcken zählen nicht (so stehen Beispiele wie dieses gefahrlos in den Notizen).

**Konvention Epoche.** `{Epoche Krieg = T+8..T+10}`, optional `| rot` (oder Hex-Farbe). Farbige Zone über die ganze Timeline, Grenzen auch relativ. Zugleich Anker. Überlappungen halbtransparent.

**Konvention Figur.** Erste Zeile der Figurendatei: `# Lien Franck {Figur: Lien, Franck, Lien Franck | Lichen | 👩🏻}` (Aliase | Geschichten | Symbol). Erster Alias = Tab-Name. Figuren in Ereignissen ohne Datei bekommen trotzdem Spur und Tab (Warnung). Figurendateien enthalten nur Geburt/Tod als Ereignisse.

**Ebenen.** Ereignisse mit Figuren gehören in Plot-Dateien, Ereignisse mit `Welt` und Epochen nach `world.md`; Verstösse stehen in der Prüfung.

**Konvention Quelle.** `{Quelle | verifiziert 16.09.2026 | Z. 47} Titel … URL`, URL optional. „Gesetzt“ wird nicht eingetragen, sondern abgeleitet: URL steht als `[https://…]` in einem Manuskript.

**Konvention Entscheidung** (`notes/decisions.md`): `{Entscheidung name | TT.MM.JJJJ | Thema, Thema} Text`; Ersetzen mit `| ersetzt: alter-name`, das alte Bullet bleibt.

**Warnliste.** Zirkelbezug (mit Kette), unbekannter Anker, unlesbarer Zeitausdruck, doppelter Name, Spanne rückwärts, Figur ohne Karte, Ereignis nach Tod oder vor Geburt, Fußnote im Manuskript, deren URL nirgends in den Notizen steht, doppelt markierte Quelle, Entscheidung ersetzt Unbekanntes.

**Markierungen im Manuskript** (Arbeitsmaterial, `build.py` entfernt sie beim Bauen): `[name]` allein auf einer Zeile (Figur des Absatzes); `wort[Figur]` direkt am Wort, z. B. `die Biologin[Merian]`, `sie[Merian]` (verlinkt freie Umschreibungen, nur bekannte Aliase); Zeitmarken `{Name = Zeit | Figur}` an einer Szenenüberschrift oder mitten im Text (Szene bzw. Moment in einer Szene auf der Timeline, in der Spur der Figur).

**Notizen** (erscheinen nie im Buch): Zeile mit `%%` am Anfang = Notiz, `%% TODO: …` = offene Aufgabe, `%%…%%` mitten im Satz = kurze Notiz. Im Dashboard gelb bzw. orange hervorgehoben, in der Sprung-Auswahl unter ihrer Szene, offene TODOs oben im Prüfung-Tab (und im Zähler am Tab). `build.py` entfernt sie und warnt bei offenen TODOs.

**Orte und Karte.** `notes/locations.md` ist das Notizbuch der Orte: je Ort ein Abschnitt, Überschrift mit `{Ort: Breite, Länge | Alias, Alias}`. Der Tab „🗺️ Karte“ zeigt alle Orte auf OpenStreetMap (Leaflet von cdnjs, Kacheln von tile.openstreetmap.org, ohne Konto); ein Klick auf eine Marke zeigt die Notiz mit Sprung in die Datei. Ortsnamen und Aliase sind überall verlinkt (türkis, auch im Manuskript) und öffnen die Karte an diesem Ort (Shift: andere Spalte). Ausschnitt je Spalte.

**Szenen.** Überschriften im Manuskript (`# Teil`, `## Szene`, `### …`) erscheinen in der Kopfzeile einer Prosa-Spalte als Auswahlfeld zum Springen; beim Scrollen zeigt es die aktuelle Szene.

**Bearbeiten** (nur mit `serve.py`; öffentlich gehostet ist die Seite rein lesend). Als Text bearbeitbar sind nur `lichen.txt` und `notes/characters/*.md`: Klick wählt eine Zeile (= Absatz), Shift-Klick einen Bereich (− löscht ihn ganz), Doppelklick bearbeitet, Enter oder Wegklicken speichert, Shift+Enter macht einen Zeilenumbruch, Esc bricht ab; bei Auswahl erscheint 🗑 (zweimal klicken). Die Timeline ist der visuelle Editor: Was-wäre-wenn an, Ereignisse ziehen, dann „In die Notizen schreiben“; geändert wird nur die Zahl in der Markierung, der Anker bleibt (`Krieg+2` → `Krieg+3.5`). Der Server schreibt nur, wenn die alte Zeile noch stimmt (sonst Konflikt-Meldung), und committet jede Änderung isoliert über einen temporären Index: nur diese Zeile, auf den HEAD-Stand angewendet; andere unkommittierte oder gestagte Änderungen bleiben unberührt. Steht die Datei noch nicht im Git oder ist die Zeile selbst unkommittiert, wird nur gespeichert. Kein automatischer Push. Für grössere Änderungen: vi.

**Rückgängig und Verlauf** (nur mit `serve.py`). „↶ Rückgängig“ oben nimmt die letzte noch nicht zurückgenommene Dashboard-Änderung zurück, nach Bestätigung in einem Dialog, der den Diff zeigt. Der Tab „🕓 Verlauf“ listet die Commits, die Manuskripte oder Notizen betreffen, je mit kompaktem Diff; „Zurückrollen“ kehrt einen einzelnen Commit um. Beides erzeugt einen neuen Commit („dashboard: Rückgängig: …“, im Text `Revert-of: <hash>`), isoliert wie beim Bearbeiten und ohne Kontextzeilen, damit Nachbaränderungen nicht stören. Commits, die auch andere Dateien betreffen (z. B. Code), lassen sich so nicht zurückrollen.

**Unkommittierte Änderungen** werden im Text als Diff gezeigt (Arbeitskopie gegen den letzten Commit): gelöschte Zeilen rot und durchgestrichen, neue grün, bei geänderten Zeilen Wort für Wort. Pro Änderung (Hunk) übernimmt ✓ sie als eigenen Commit (isoliert, nur dieser Hunk), ✗ verwirft sie in der Arbeitskopie. So lassen sich Änderungen von Claude direkt im Editor prüfen.

**Zusammenarbeit mit Claude (API von `serve.py`).** Das Dashboard meldet laufend seinen Zustand; nur eine offene Instanz ist erlaubt (weitere Tabs zeigen „Hier übernehmen“).
- `curl -s localhost:8000/api/context` (auch `.dashboard-context.json`, gitignored): Spalten mit Ansicht, aktive Spalte, sichtbarer Zeilenbereich und Szene je Spalte, Figur und Unterseite, Timeline-Ausschnitt, die Absatz-Auswahl mit Text, eine Maus-Markierung mit Text, Zeitstempel.
- `curl -s -X POST localhost:8000/api/command -d '{...}'` steuert das Dashboard: `{"action":"open","view":"c:Merian/events","pane":1}`, `{"action":"jump","file":"lichen.txt","line":12}`, `{"action":"focus","event":"Krieg"}`, `{"action":"select","file":"lichen.txt","fromLine":3,"toLine":7}`, `{"action":"message","text":"…"}`, `{"action":"reload"}`. Ohne `pane` gilt die aktive Spalte.
- `curl -s localhost:8000/api/diffs`: unkommittierte Hunks je Datei.

**Ansicht.** Mausrad-Zoom, Ziehen verschiebt, „Alles zeigen“, Spuren/Epochen/Status ein-/ausblenden, Filter nach Geschichte, Hover zeigt aufgelöste Anker-Kette. **Was-wäre-wenn:** Schalter an, Ereignis ziehen (Viertelschritte), Abhängige wandern mit; nur im Browser, weg beim Neuladen; Liste zeigt die Verschiebungen als Vorlage für die Änderung in den Quellen.
