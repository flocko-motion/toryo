# Entscheidungen

{Besitzer: Claude}

Claudes Protokoll der Entscheidungen, die Florian im Chat getroffen hat. Geschrieben von Claude, also Claudes Lesart, nicht Florians Wortlaut. Florian prüft sie im Dashboard (Tab „Entscheidungen“) auf Missverständnisse. Wörtliche Zitate stehen in „…“ und sind übersetzt, wenn Florian Englisch diktiert hat.

Format: `{Entscheidung name | TT.MM.JJJJ | Thema, Thema}` am Anfang eines Bullets, dahinter die Entscheidung. Wird eine Entscheidung ersetzt: neues Bullet mit `| ersetzt: alter-name`; das alte bleibt stehen.

## 27.11.2026: Dashboard und Werkzeuge

- {Entscheidung dashboard | 27.11.2026 | Dashboard} Es gibt ein Dashboard für den Überblick über das wachsende Mosaik (Tōryō + Lichen), gespeist aus teilweise maschinenlesbaren Notizen.
- {Entscheidung dashboard-lokal | 27.11.2026 | Dashboard} Das Dashboard läuft nur lokal, nicht unter `site/`, nicht öffentlich.
- {Entscheidung dashboard-statisch | 27.11.2026 | Dashboard, Technik} Eine statische HTML-Seite parst die Dateien im Browser; Neuladen statt Kompilieren. Ein kleiner lokaler Server (`make dashboard`) ist nötig, weil der Browser unter `file://` keine lokalen Dateien laden darf.
- {Entscheidung dashboard-lesend | 27.11.2026 | Dashboard} Das Dashboard schreibt nichts zurück. Korrekturen macht Florian in den Quelldateien, selbst oder mit Claude.
- {Entscheidung markdown-basis | 27.11.2026 | Dashboard, Konventionen} Markdown mit wenigen strikten Zeilenmarkierungen ist die Basis: Textdokument und maschinenlesbar zugleich, keine separaten Datendateien.
- {Entscheidung toryo-zeit | 27.11.2026 | Zeit, Konventionen} Tōryō-Zeit: T+0 ist der Moment, in dem der Leser liest (ungefähr jetzt bis in zwei Jahren). Alle Zeitangaben sind relativ dazu, es gibt keine Jahreszahlen.
- {Entscheidung timeline-figuren | 27.11.2026 | Timeline} Die Timeline hat eine Spur pro Figur. Bänder nach Kontinent oder Ort sind verworfen, zumindest vorerst.
- {Entscheidung ereignis-namen | 27.11.2026 | Timeline, Konventionen} Jedes Ereignis hat einen Namen. Seine Zeit ist entweder Tōryō-Zeit oder relativ zu jedem anderen Ereignis. Zirkelbezüge müssen verhindert werden. Florian: „Das ist genau die Idee.“
- {Entscheidung epochen | 27.11.2026 | Timeline, Konventionen} Epochen sind durch zwei Zeitpunkte definiert und erscheinen in der Timeline als farbige Zone, damit sichtbar ist, welche Ereignisse hineinfallen.
- {Entscheidung was-waere-wenn | 27.11.2026 | Dashboard} Was-wäre-wenn-Funktion: Ereignisse im Browser probeweise verschieben, ohne Zurückschreiben. Florian: „nicht sehr wichtig, aber ein nettes Spielzeug“.
- {Entscheidung tabs | 27.11.2026 | Dashboard} Das Dashboard hat Tabs: Timeline, Skript (Florians aktueller Entwurf), Quellen, Entscheidungen und je einen Tab pro Figur, weil Figuren so wichtig sind.
- {Entscheidung querverlinkung | 27.11.2026 | Dashboard} Automatische Querverlinkung: Jede Erwähnung einer Figur mit bekanntem Namen wird zum Link auf ihr Figurenblatt.
- {Entscheidung quellen-tab | 27.11.2026 | Dashboard, Quellen} Das Dashboard enthält die Quellenliste.
- {Entscheidung entscheidungs-protokoll | 27.11.2026 | Dashboard, Konventionen} Claude führt dieses maschinenlesbare Entscheidungsprotokoll. Es bekommt einen eigenen Tab, damit Florian Missverständnisse erkennt.

## 27.11.2026: Dateien und Zuständigkeit

- {Entscheidung lichen-txt | 27.11.2026 | Dateien} Florians Lichen-Entwurf liegt in `lichen.txt` im Wurzelverzeichnis. Nur Florian schreibt darin; Claude fasst ihn nicht an. Die Bibel ist dagegen ein KI-gestütztes Notizbuch aus Florians Gesprächen mit Claude.
- {Entscheidung personen-mosaik | 27.11.2026 | Dateien, Figuren} `notes/personen.txt` wird zur Figurenkartei für das ganze Mosaik und um die Lichen-Figuren erweitert, weil Lichen eine Fortsetzung von Tōryō ist und Figuren teilen.
- {Entscheidung personen-gemischt | 27.11.2026 | Dateien, Figuren} Die Figurenblätter in `personen.txt` sind gemischt, von Florian und Claude bearbeitet.
- {Entscheidung bibel-claude | 27.11.2026 | Dateien} `notes/lichen-story-bible.md` gehört Claude und wird im Repo weitergepflegt, auch von Claude Code in der Android-App am GitHub-Repo.
- {Entscheidung bibel-rohsammlung | 27.11.2026 | Dateien} Die Bibel ist eine allererste Ideensammlung mit vielen Problemen. Diese zu lösen ist vorerst nicht dran.
- {Entscheidung besitzer-kopf | 27.11.2026 | Dateien, Konventionen} Jede Notizdatei trägt einen Kopf, der sagt, wem sie gehört. Grund: Claude schreibt eine Notiz, und eine spätere Sitzung hält Claudes Interpretation für Florians Aussage und behandelt sie als Tatsache.
- {Entscheidung dashboard-oeffentlich | 27.11.2026 | Dashboard, Dateien | ersetzt: dashboard-lokal} Das Dashboard liegt in `/dashboard` im Repo-Wurzelverzeichnis und darf öffentlich sein: Der Schreibprozess ist transparent, das Dashboard mit den Figurenblättern ist ein Artefakt für Interessierte. Wie es veröffentlicht wird, ist offen.
- {Entscheidung notizen-aufteilen | 27.11.2026 | Dateien} `notes/notes.md` wird in Notizen zu Tōryō umbenannt (die Geschichte ist fertig, das ist jetzt Hintergrundmaterial), und für Lichen beginnt eine neue Notizdatei. Ausführung offen.
- {Entscheidung personen-markdown | 27.11.2026 | Dateien, Figuren} `notes/personen.txt` wird auf Markdown umgestellt. Ausführung offen.
- {Entscheidung background-legacy | 27.11.2026 | Dateien} `notes/background-conversation.md` (Archiv eines grossen Android-Chats) wird nicht mehr gebraucht, weil GitHub jetzt das Zentrum ist. Florian verschiebt es nach `legacy`.
- {Entscheidung bibel-besitzer | 27.11.2026 | Dateien} Die Bibel gehört Claude.
- {Entscheidung drei-ebenen | 27.11.2026 | Dateien, Konventionen} Das Material hat drei Ebenen. **Welt**: Gesellschaft, Geschichte, Technik, wie Kriege entstehen, also alles Überindividuelle. **Figuren**: die Individuen. **Plot**: die Brücke dazwischen, was die Figuren in der Welt tun. Die Bibel wird entsprechend aufgeteilt; der Name „Bibel“ war Claudes Einfall und fällt weg.
- {Entscheidung sprache-deutsch | 27.11.2026 | Konventionen} Alle Notizen werden auf Deutsch geführt, weil das Buch deutsch ist. Zitate bleiben im Original, Fachbegriffe wie im Fach. Die Bibel wird beim Aufteilen übersetzt; Florian: Übersetzungsfehler in Notizen sind kein grosser Schaden, über den Text entscheidet er allein.
- {Entscheidung umbau-dateien | 27.11.2026 | Dateien} GO 4/5/6: `personen.txt` → `notes/characters/`; `notes.md` → `notes/plot-toryo.md`; Bibel aufgeteilt in `notes/world.md` und `notes/plot-lichen.md`, Figuren nach `characters/`, alte Bibel nach `legacy/`.
- {Entscheidung tab-reihenfolge | 27.11.2026 | Dashboard} Tabs nach Besitz geordnet: zuerst Dokumente, die Florian gehören oder mitgehören; dann die Figurenblätter (gemeinsam); dann Claudes Dokumente, markiert mit einem kleinen Roboter-Symbol statt eines „AI“-Präfixes.
- {Entscheidung figuren-einzeln | 27.11.2026 | Dateien, Figuren | ersetzt: personen-markdown} Eine Datei pro Figur unter `notes/characters/<name>.md`, weil die Figurenblätter stark wachsen werden. Keine gemeinsame `personen.md`.
- {Entscheidung skript-tabs | 27.11.2026 | Dashboard} Die Manuskripte bekommen je einen eigenen Tab (Lichen, Tōryō), weil der Text zentral ist und nicht in zweiter Ebene versteckt sein soll.
- {Entscheidung figuren-symbole | 27.11.2026 | Dashboard, Figuren} Figuren-Tabs tragen ein kleines Personen-Symbol, möglichst unterschiedlich (Geschlecht, Alter, Hautton). Das Dashboard bekommt ein Roboter-Favicon.
- {Entscheidung quellen-beschreibung | 27.11.2026 | Quellen, Dashboard} Jede Quelle soll eine vollständige kurze Beschreibung haben (was man dort findet), immer ganz angezeigt, damit Leser entscheiden können, ob sie die Quelle öffnen. Die Beschreibung soll auch im Buch bei der Fussnote erscheinen.
- {Entscheidung hogarth-dynamisch | 27.11.2026 | Figuren} „Hogarth ist die einzige dynamische Figur“ gilt nur für Tōryō; Hogarth tritt in Lichen wieder auf.
- {Entscheidung bearbeiten-wunsch | 27.11.2026 | Dashboard} Wunsch: Texte im Dashboard direkt bearbeiten (Klick wählt aus, Doppelklick bearbeitet, Löschsymbol pro Zeile), der lokale Server schreibt zurück und committet jede Änderung automatisch; ebenso schreibt Verschieben auf der Timeline die Zeitmarken in die Notizen zurück. Ausführung offen, Entwurf folgt.
- {Entscheidung tab-symbole | 27.11.2026 | Dashboard} Manuskript-Tabs (Lichen, Tōryō) tragen ein Buch-Symbol, der Ensemble-Tab Theatermasken.
- {Entscheidung welt-si-symbole | 27.11.2026 | Dashboard, Figuren} Welt-Tab mit Globus; die SI bekommt ein Atom-Symbol (⚛️) als Abstraktion eines Geistes. Claudes Dokumente tragen den Roboter hinter dem Namen.
- {Entscheidung alle-symbole | 27.11.2026 | Dashboard} Alle Tabs bekommen Symbole: Timeline Stoppuhr, Quellen Bücher, Prüfung Lupe. Von Claude ergänzt: Plot Faden, Entscheidungen Waage.
- {Entscheidung kein-roboter-tab | 27.11.2026 | Dashboard | ersetzt: tab-reihenfolge} Tabs nach Besitz geordnet wie bisher, aber ohne Roboter-Symbol bei Claudes Dokumenten; der Besitzer steht im Dateikopf. Das Favicon bleibt der Roboter.
- {Entscheidung bearbeiten | 27.11.2026 | Dashboard | ersetzt: dashboard-lesend} GO 8: Bearbeitbar als Text sind nur der Lichen-Text und die Figurenblätter (Klick wählt einen Absatz, Doppelklick bearbeitet, Enter oder Wegklicken speichert, Esc bricht ab, Löschsymbol bei Auswahl). Die Timeline ist der visuelle Editor und schreibt Zeitmarken in die Notizen zurück. Jede Änderung wird automatisch committet, isoliert. Für grössere Änderungen nimmt Florian vi.
- {Entscheidung tab-zeilen | 27.11.2026 | Dashboard} Tabs in drei Zeilen: (1) Lichen, Tōryō, Timeline, Quellen, Prüfung; (2) Ensemble und Figuren; (3) Claudes Dokumente.
- {Entscheidung tab-reihenfolge-manuskripte | 27.11.2026 | Dashboard} Bei den Manuskript-Tabs zuerst Tōryō, dann Lichen.
- {Entscheidung lebensdaten | 27.11.2026 | Figuren, Timeline} Jede Figur bekommt grobe Geburts- und Todesdaten, damit sichtbar ist, wann sie alt sind. Platzhalter: alle sterben mit 80. Die Geburtsjahre sind Claudes Schätzungen aus den Figurenblättern.
- {Entscheidung welt-spur | 27.11.2026 | Timeline, Welt} Die Welt bekommt eigene Ereignisse und eine eigene Spur in der Timeline, weil z. B. ein Krieg an keine Figur gebunden ist.
- {Entscheidung quellen-datei | 27.11.2026 | Quellen, Dateien} Quellen stehen in einer eigenen Datei `notes/sources.md`, für die ganze Serie (nicht Tōryō- oder Lichen-spezifisch). Markdown statt JSON: ein Abschnitt pro Quelle mit Überschrift, Markierung `{Quelle | URL | Status}` und Beschreibung. Besitz Florian + Claude, weil die Beschreibungen ins Buch sollen.
- {Entscheidung zwei-spalten | 27.11.2026 | Dashboard | ersetzt: skript-tabs} Das Dashboard hat immer zwei Spalten mit verschiebbarem Trenner. Tabs werden in eine Spalte gezogen (oder angeklickt: öffnen in der aktiven Spalte); jede Spalte zeigt ihren Inhalt, Figuren mit Unterseiten. So lassen sich beliebige Inhalte vergleichen (z. B. Timeline und Blatt derselben Figur, zwei Figuren, Plot und Figur). Jede Spalte hat einen Knopf für volle Breite (z. B. für die Timeline). Platz für Inhalt, keine grossen Ränder.
- {Entscheidung spalten-historie | 27.11.2026 | Dashboard} Jede Spalte verhält sich wie ein Browser: eigene Historie mit Zurück- und Vor-Knopf. Links öffnen in derselben Spalte, Shift-Klick öffnet in der anderen.
- {Entscheidung unterseiten-sticky | 27.11.2026 | Dashboard} Hat eine Spalte Unterseiten (Figuren), bleiben deren Auswahlknöpfe oben stehen, auch beim Scrollen.
- {Entscheidung rueckgaengig-verlauf | 27.11.2026 | Dashboard} Ein Rückgängig-Knopf nimmt die letzte Bearbeitung zurück, nach einem Dialog, der zeigt, was zurückgenommen wird. Ein Verlauf-Tab listet die Commits zu Manuskripten und Notizen (je eine kleine Änderung) und erlaubt, einzelne zurückzurollen.
- {Entscheidung anker-links | 27.11.2026 | Dashboard, Timeline} Erkannte Zeitanker (Ereignis- und Epochennamen) sind überall verlinkt, auch innerhalb der Markierungen; ein Klick öffnet die Timeline auf dieses Ereignis zentriert. In der Timeline selbst führt ein Klick auf ein Ereignis zur Fundstelle.
- {Entscheidung timeline-links | 27.11.2026 | Dashboard} Zeitanker-Links verhalten sich wie alle Links: öffnen in derselben Spalte, mit Shift in der anderen. Die Timeline darf dafür in beiden Spalten gleichzeitig offen sein.
- {Entscheidung spaltenfarben | 27.11.2026 | Dashboard} Jede Spalte hat eine dezente Farbe (links blasses Violett, rechts blasses Grün) in ihrer Kopfzeile; der Tab, den sie zeigt, trägt dieselbe Farbe. Zeigen beide Spalten denselben Tab, bekommt er einen Verlauf zwischen beiden Farben.
- {Entscheidung bereichsauswahl | 27.11.2026 | Dashboard} Klick wählt einen Absatz, Shift-Klick auf einen weiteren wählt den ganzen Bereich dazwischen.
- {Entscheidung fussnote-quellen | 27.11.2026 | Dashboard, Quellen} Ein Klick auf eine Fussnotenziffer im Text springt zur Quelle im Quellen-Tab (gleiche Spalte, Shift: andere), nicht direkt zur URL.
- {Entscheidung szenen-ueberschriften | 27.11.2026 | Dateien, Dashboard} Lichen bleibt eine Datei (`lichen.txt`), keine Fragment-Ordner. Szenen werden durch Überschriften gegliedert (`#` Teil, `##` Szene); in der Kopfzeile einer Prosa-Spalte springt ein Auswahlfeld zwischen den Szenen.
- {Entscheidung diff-review | 27.11.2026 | Dashboard} Unkommittierte Änderungen (z. B. von Claude) erscheinen im Editor als Diff: entfernt rot und durchgestrichen, hinzugefügt grün, bei geänderten Absätzen klar erkennbar. Jede Änderung lässt sich direkt im Editor übernehmen (✓, Commit) oder verwerfen (✗).
- {Entscheidung claude-api | 27.11.2026 | Dashboard} Das Dashboard meldet seinen vollen Zustand an den Server (offene Tabs, aktive Spalte, Scrollpositionen bzw. sichtbare Zeilen, markierter Block); Claude fragt ihn über die API ab und kann das Dashboard steuern (Tab öffnen, an eine Stelle springen). Datei oder Server ist gleichwertig; die Gegenrichtung braucht die API.
- {Entscheidung eine-instanz | 27.11.2026 | Dashboard} Nur eine Instanz des Dashboards ist gleichzeitig offen; ein zweiter Tab meldet das und kann übernehmen, damit es genau einen Kontext gibt.
