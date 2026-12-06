# Dashboard

{Besitzer: Claude}

Spezifikation der Markierungen und des Dashboards, Stand 27.11.2026. Von Claude gepflegt.

Werkzeug für den Überblick über das Mosaik (Tōryō + Lichen). Änderungen in den Quelldateien zeigt das Dashboard nach spätestens 2 s (fragt die Dateien selbst ab). Entscheidungen dazu: `notes/decisions.md`.

**Technik.** `dashboard/index.html`, eine Datei (HTML/CSS/JS, ohne Abhängigkeiten), parst die Quellen im Browser. `make dashboard` startet `dashboard/serve.py` (nur 127.0.0.1, Port 8000) und öffnet `http://localhost:8000/dashboard/` (nötig, weil eine Seite unter `file://` keine lokalen Dateien laden darf). Tabs sind per Adresse verlinkbar (`#timeline`, `#c:Hogarth`). Darf öffentlich werden; wie, ist offen. Die Dateiliste steht oben im Skript (`FILES`) und muss bei Umbenennungen nachgezogen werden.

**Dateien.** Manuskripte `lichen.txt`, `toryo.txt` (Florian); `notes/world.md` (Welt: Überindividuelles), `notes/plot-lichen.md`, `notes/plot-toryo.md` (Plot: was Figuren in der Welt tun), `notes/decisions.md` (Claude); `notes/characters/*.md` (eine Datei pro Figur plus `ensemble.md`, Florian + Claude). Die Figurendateien werden über das Verzeichnislisting gefunden; für einen Server ohne Listing listet `notes/characters/index.txt` die Dateinamen.

**Tabs und Spalten (zwei Browser nebeneinander).** Jede Spalte hat eine eigene Tab-Leiste (× schliesst, + öffnet einen Tab mit derselben Ansicht), jeder Tab hat seine eigene ◀/▶-Historie. Die obere Leiste sind Lesezeichen: Klick öffnet im aktiven Tab der aktiven Spalte, Ziehen auf eine Tab-Leiste öffnet einen neuen Tab. Links: Klick im selben Tab, Shift-Klick in einem neuen Tab der anderen Spalte, Cmd-Klick in einem neuen Tab derselben Spalte. Das Terminal gibt es nur einmal; es wird nie durch einen Link ersetzt, und das Lesezeichen springt zu seinem Tab. Offene Tabs bleiben über das Neuladen erhalten.

**Ältere Beschreibung:** Tabs in drei Zeilen (Manuskripte und Ansichten · Ensemble und Figuren · Claudes Dokumente). Das Dashboard hat immer zwei Spalten mit verschiebbarem Trenner: Ein Tab wird in eine Spalte gezogen oder angeklickt (öffnet in der aktiven Spalte, umrandet). Links öffnen in derselben Spalte, mit Shift-Klick in der anderen. Jede Spalte hat eigene Zurück/Vor-Knöpfe (◀ ▶) mit Scrollposition je Eintrag. Figuren zeigen Unterseiten (Blatt, Timeline, Erwähnungen). ⤢ gibt einer Spalte vorübergehend die volle Breite. Spalten-Tabs lassen sich ziehen: innerhalb der Leiste ändert das die Reihenfolge, auf die andere Spalte (Leiste oder Inhalt) verschiebt es den Tab dorthin. Adresse: `#ansichtLinks|ansichtRechts[|!spalte]`, z. B. `#c:Merian/events|c:Merian`, `#timeline|d:lichen:12`.

**Querverlinkung.** Jeder Figurenalias wird überall zum Link, Ereignis- und Epochennamen überall ausser in den Manuskripten (dort zu viele Fehltreffer wie „Krieg“), auch innerhalb der Markierungen. Ein Ereignislink öffnet die Timeline, zentriert und hervorgehoben auf dieses Ereignis; in der Timeline führt ein Klick auf ein Ereignis zur Fundstelle. Nur an Wortgrenzen („Cairns-Smith“ ≠ Cairns). Klein geschriebene Aliase („die Biologin“) nur in Dateien der eigenen Geschichte. Zeilen `[name]` im Manuskript werden zum Figurenlink.

**Besitzer-Kopf.** Jede Notizdatei trägt oben `{Besitzer: Claude}`, `{Besitzer: Florian}` oder `{Besitzer: Florian + Claude}`, dazu ein Satz, was das heisst. Zweck: Eine spätere Sitzung soll Claudes Notizen und Lesarten nicht für Florians Aussagen halten.

**Zeit = Tōryō-Zeit (T).** T+0 = Moment, in dem der Leser liest. Alle Angaben relativ. Optional legt `{T0 = 2026}` (einmal, z. B. in `notes/world.md`) ein Bezugsjahr fest; dann zeigen Achse, Tooltips und Zeitmarken echte Daten (z. B. „Jul 2035“, in Tooltips mit T-Wert dahinter). Ohne Bezugsjahr bleibt alles relativ.

**Konvention Ereignis** (irgendwo in einer Notizzeile, Rest der Zeile = Beschreibung):
- `{Name = Zeit | Figur, Figur | Flag} Beschreibung`. Name Pflicht und eindeutig (Punkte erlaubt: `Lien.geburt`).
- Zeit absolut `T+8`, `T-14`, `~T+65`, Spanne `T+8..T+10`, oder relativ zu jedem anderen Ereignis/jeder Epoche: `Krieg+2`, `Krieg.ende-0.5`, `Krieg..Abschaltung`. Ohne Zusatz meint ein Anker den Anfang. Versatz auch mit Einheiten: `+2Y3M`, `+10D`, `-6h`, `+30m`, `+45s` (Y Jahr, M Monat, D Tag, h Stunde, m Minute, s Sekunde), kombinierbar (`+1D12h`); eine Zahl ohne Einheit sind Jahre. Anzeige: relativ als „T+9 J 3 M 10 T“, mit Bezugsjahr als Datum mit Tag und Uhrzeit. `~` vererbt sich.
- Flag `*` = Geburt, `†` = Tod. Figur `Welt` für Weltereignisse.
- Status aus der Zeile: „(open)/(offen)“ = offen, „(proposed)/(vorgeschlagen)/Kandidat“ = vorgeschlagen, Zeile beginnt mit `~~` = verworfen (standardmässig ausgeblendet), sonst gesetzt.
- Marker in Inline-Code oder Codeblöcken zählen nicht (so stehen Beispiele wie dieses gefahrlos in den Notizen).

**Konvention Epoche.** `{Epoche Krieg = T+8..T+10}`, optional `| rot` (oder Hex-Farbe). Farbige Zone über die ganze Timeline, Grenzen auch relativ. Zugleich Anker. Überlappungen halbtransparent.

**Timeline-Filter.** 🌍 Welt: je Epoche ein Chip (Band und Weltereignisse dieser Epoche), alle/keine. 🎭 Ensemble: je Figur ein Chip, nur Figuren mit Ereignissen im gewählten Buch, alle/keine; Alt-Klick zeigt nur diesen Chip. 📖 Kapitel: ein oder mehrere Kapitel (Überschriften # und ## der Manuskripte) wählen, dann zeigt das Ensemble genau die Figuren, die darin vorkommen (Namen, Aliase, Figuren-Tags, Zeitmarken), und die Welt genau die Epochen, in denen die Zeitmarken der Kapitel liegen (ohne Zeitmarken bleiben die Epochen unverändert). „zurücksetzen“ zeigt wieder alles.

**Konvention Figur.** Erste Zeile der Figurendatei: `# Lien Franck {Figur: Lien, Franck, Lien Franck | Lichen | 👩🏻}` (Aliase | Geschichten | Symbol). Erster Alias = Tab-Name. Figuren in Ereignissen ohne Datei bekommen trotzdem Spur und Tab (Warnung). Figurendateien enthalten nur Geburt/Tod als Ereignisse.

**Ebenen.** Ereignisse mit Figuren gehören in Plot-Dateien, Ereignisse mit `Welt` und Epochen nach `world.md`; Verstösse stehen in der Prüfung.

**Konvention Quelle.** `{Quelle | verifiziert 16.09.2026 | Z. 47} Titel … URL`, URL optional. „Gesetzt“ wird nicht eingetragen, sondern abgeleitet: URL steht als `[https://…]` in einem Manuskript.

**Konvention Entscheidung** (`notes/decisions.md`): `{Entscheidung name | TT.MM.JJJJ | Thema, Thema} Text`; Ersetzen mit `| ersetzt: alter-name`, das alte Bullet bleibt.

**Warnliste.** Kapitel im Manuskript (`#`, `##`) ohne Ortsmarke `{@…}` oder ohne Zeitmarke `{… = …}`; Zirkelbezug (mit Kette), unbekannter Anker, unlesbarer Zeitausdruck, doppelter Name, Spanne rückwärts, Figur ohne Karte, Ereignis nach Tod oder vor Geburt, Fußnote im Manuskript, deren URL nirgends in den Notizen steht, doppelt markierte Quelle, Entscheidung ersetzt Unbekanntes.

**Markierungen im Manuskript** (Arbeitsmaterial, `build.py` entfernt sie beim Bauen): `[name]` allein auf einer Zeile (Figur des Absatzes); `wort[Figur]` direkt am Wort, z. B. `die Biologin[Merian]`, `sie[Merian]` (verlinkt freie Umschreibungen, nur bekannte Aliase); Zeitmarken `{Name = Zeit | Figur}` an einer Szenenüberschrift oder mitten im Text (Szene bzw. Moment in einer Szene auf der Timeline, in der Spur der Figur).

**Notizen** (erscheinen nie im Buch): Zeile mit `%%` am Anfang = Notiz, `%% TODO: …` = offene Aufgabe, `%%…%%` mitten im Satz = kurze Notiz. Im Dashboard gelb bzw. orange hervorgehoben, in der Sprung-Auswahl unter ihrer Szene, alle TODOs im eigenen Tab „❗ TODOs“ (kein Prüfbefund). `build.py` entfernt sie und warnt bei offenen TODOs.

**Orte und Karte.** `notes/locations.md` ist das Notizbuch der Orte: je Ort ein Abschnitt, Überschrift mit `{Ort: Breite, Länge | Alias, Alias}`. Der Tab „🗺️ Karte“ zeigt alle Orte auf OpenStreetMap (Leaflet von cdnjs, Kacheln von tile.openstreetmap.org, ohne Konto); ein Klick auf eine Marke zeigt die Notiz mit Sprung in die Datei. Ortsnamen und Aliase sind überall verlinkt (türkis, auch im Manuskript) und öffnen die Karte an diesem Ort (Shift: andere Spalte). Ausschnitt je Spalte. Auf der Karte sind Orte, die in einem Manuskript vorkommen (Ortsmarke oder Name im Text), orange und gross, nur recherchierte grau und gestrichelt (Legende unten links). **Ortsmarken** `{@Valentia}` im Text (auch im Manuskript) verweisen auf einen Ort aus `notes/locations.md` per Name oder Alias, ohne Koordinaten; sie erscheinen als 📍-Chip mit Sprung zur Karte, im Popup des Orts stehen ihre Fundstellen, unbekannte Orte meldet die Prüfung, `build.py` entfernt sie.

**Glossar.** `notes/glossary.md` definiert erfundene Begriffe der Welt: je Begriff ein Abschnitt, Überschrift mit `{Begriff: Alias, Alias}` (Aliase optional, auch `{Begriff}`), der Abschnitt darunter ist die Definition. Tab „📖 Glossar“ in der dritten Zeile neben den Orten. Begriffe und Aliase sind überall verlinkt (violett, auch im Manuskript): Maus darüber zeigt die Definition, Klick springt zum Eintrag. Doppelte Begriffe meldet die Prüfung.

**Buchseiten.** In der Prosa-Ansicht steht neben den Zeilennummern, wo ungefähr eine neue Buchseite beginnt („S. 3“), oben die Summe („≈ 25 Buchseiten · 5.765 Wörter“) und in der Szenenauswahl die Seite jeder Szene. Schätzung: Taschenbuch, ≈ 1.900 Zeichen pro Seite, angefangene Zeilen und Überschriften kosten Platz; gezählt wird nur Text, der ins Buch kommt.

**Szenen.** Überschriften im Manuskript (`# Teil`, `## Szene`, `### …`) erscheinen in der Kopfzeile einer Prosa-Spalte als Auswahlfeld zum Springen; beim Scrollen zeigt es die aktuelle Szene.

**Bearbeiten** (nur mit `serve.py`; öffentlich gehostet ist die Seite rein lesend). Als Text bearbeitbar sind nur `lichen.txt` und `notes/characters/*.md`: Klick wählt eine Zeile (= Absatz), Shift-Klick einen Bereich (− löscht ihn ganz), Doppelklick bearbeitet, Enter oder Wegklicken speichert, Shift+Enter macht einen Zeilenumbruch, Esc bricht ab; bei Auswahl erscheint 🗑 (zweimal klicken). Die Timeline ist der visuelle Editor: Was-wäre-wenn an, Ereignisse ziehen, dann „In die Notizen schreiben“; geändert wird nur die Zahl in der Markierung, der Anker bleibt (`Krieg+2` → `Krieg+3.5`). Der Server schreibt nur, wenn die alte Zeile noch stimmt (sonst Konflikt-Meldung), und committet jede Änderung isoliert über einen temporären Index: nur diese Zeile, auf den HEAD-Stand angewendet; andere unkommittierte oder gestagte Änderungen bleiben unberührt. Steht die Datei noch nicht im Git oder ist die Zeile selbst unkommittiert, wird nur gespeichert. Kein automatischer Push. Für grössere Änderungen: vi.

**Rückgängig und Verlauf** (nur mit `serve.py`). „↶ Rückgängig“ oben nimmt die letzte noch nicht zurückgenommene Dashboard-Änderung zurück, nach Bestätigung in einem Dialog, der den Diff zeigt. Der Tab „🕓 Verlauf“ listet die Commits, die Manuskripte oder Notizen betreffen, je mit kompaktem Diff; „Zurückrollen“ kehrt einen einzelnen Commit um. Beides erzeugt einen neuen Commit („dashboard: Rückgängig: …“, im Text `Revert-of: <hash>`), isoliert wie beim Bearbeiten und ohne Kontextzeilen, damit Nachbaränderungen nicht stören. Commits, die auch andere Dateien betreffen (z. B. Code), lassen sich so nicht zurückrollen.

**Unkommittierte Änderungen** werden im Text als Diff gezeigt (Arbeitskopie gegen den letzten Commit): gelöschte Zeilen rot und durchgestrichen, neue grün, bei geänderten Zeilen Wort für Wort. In der Kopfzeile der Spalte springen ▲ ▼ reihum zur vorherigen bzw. nächsten offenen Änderung („3 offen“). Pro Änderung (Hunk) übernimmt ✓ sie als eigenen Commit (isoliert, nur dieser Hunk), ✗ verwirft sie in der Arbeitskopie. So lassen sich Änderungen von Claude direkt im Editor prüfen.

**Zusammenarbeit mit Claude (API von `serve.py`).** Das Dashboard meldet laufend seinen Zustand; nur eine offene Instanz ist erlaubt (weitere Tabs zeigen „Hier übernehmen“).
- `curl -s localhost:8000/api/context` (auch `.dashboard-context.json`, gitignored): Spalten mit Ansicht, aktive Spalte, sichtbarer Zeilenbereich und Szene je Spalte, Figur und Unterseite, Timeline-Ausschnitt, die Absatz-Auswahl mit Text, eine Maus-Markierung mit Text, Zeitstempel.
- `curl -s -X POST localhost:8000/api/command -d '{...}'` steuert das Dashboard: `{"action":"open","view":"c:Merian/events","pane":1}`, `{"action":"jump","file":"lichen.txt","line":12}`, `{"action":"focus","event":"Krieg"}`, `{"action":"select","file":"lichen.txt","fromLine":3,"toLine":7}`, `{"action":"message","text":"…"}`, `{"action":"reload"}`. Ohne `pane` gilt die aktive Spalte.
- `curl -s localhost:8000/api/diffs`: unkommittierte Hunks je Datei.

**Abhängigkeiten.** Schalter „Abhängigkeiten (Welt)“: Linien vom Anker zu allem, was relativ zu ihm definiert ist, für Welt-Ereignisse und Epochen; bei Figuren erscheint die Kette, wenn die Maus über einem Ereignis steht.

**Zoom.** Knöpfe 20Y, 10Y, Y, M, D, h stellen ein, wie viel Zeit in die Breite passt (um die Mitte bzw. das fokussierte Ereignis); hineinzoomen geht bis auf eine Stunde. Das Gitter folgt dem Kalender (Jahre, Monatsanfänge, Wochen, Tage, Stunden, Minuten).

**Tastatur.** ↑/↓ wählt Absätze in Textspalten (⇧ erweitert, ⌥ springt zur nächsten Überschrift), Enter bearbeitet den gewählten Absatz (vi: j/k, J/K, { }, g/G, i, o, dd, u); nach dem Löschen ist der Absatz darüber gewählt; gewählte Absätze lassen sich mit der Maus an eine andere Stelle ziehen (ein Commit „… verschoben“). ⌥1/⌥2 Spalte, ⌥←/⌥→ zurück/vor, ⌥,/⌥. Tab wechseln, ⌥T/⌥W Tab neu/schliessen, ⌥J/⌥K offene Änderungen, ⌥⌫ Auswahl löschen, ⌥C (Cmd+C, y) Auswahl kopieren, ⌥X ausschneiden, ⌥V (p) nach der Auswahl einfügen (auch als Knöpfe ✂ ⧉ 📋 im Spaltenkopf), Knopf ▾ Text / vi z faltet den Text ein (nur Überschriften, zunächst alle zugeklappt; einzelne Kapitel per Klick auf ▸ oder → / ← bzw. vi l / h auf- und zuklappen; ein gewähltes Kapitel nimmt seinen Text mit), beim Ziehen scrollt die Spalte am Rand mit, Manuskripte haben links eine eigene Spalte mit der geschätzten Buchseite ([12], kräftig = neue Seite beginnt hier, eingefaltet an jeder Überschrift), ⌥R Review, ⌥F Fix (an das Terminal, im Hintergrund), ⌥⏎ bzw. Knopf „⛶ Vollbild“ echtes Vollbild, ? Hilfe. Nicht beim Tippen in Feldern, nicht im Terminal.

**Ansicht.** Mausrad-Zoom, Ziehen verschiebt, „Alles zeigen“, Spuren/Epochen/Status ein-/ausblenden, Filter nach Geschichte, Hover zeigt aufgelöste Anker-Kette. **Was-wäre-wenn:** Schalter an, Ereignis ziehen (Viertelschritte), Abhängige wandern mit; nur im Browser, weg beim Neuladen; Liste zeigt die Verschiebungen als Vorlage für die Änderung in den Quellen.
