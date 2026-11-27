# Tōryō

Kurzgeschichten-Mosaik von Florian Metzger-Noel: Tōryō (fertig), Lichen (in Arbeit). Altes Material liegt in `legacy/` und wird nicht mehr gepflegt.

## Dateien und Zuständigkeit

- **`toryo.txt` und `lichen.txt` – Manuskripte, gehören Florian.** `lichen.txt` ist der Entwurf zur Fortsetzung Lichen.
- **Notizen in drei Ebenen** (Spezifikation der Markierungen: `dashboard/README.md`):
  - `notes/world.md` – Welt: Geschichte, Gesellschaft, Technik, alles Überindividuelle. Gehört Claude.
  - `notes/characters/<name>.md` – eine Datei pro Figur, wer jemand ist. Gehört Florian + Claude.
  - `notes/plot-lichen.md`, `notes/plot-toryo.md` – Plot: was die Figuren in der Welt tun. Gehören Claude.
  - `notes/decisions.md` – Claudes Protokoll von Florians Entscheidungen; jede Entscheidung aus dem Chat sofort eintragen.
- **Claude-Dateien** ohne GO frei editieren und aktuell halten, auch aus der Android-App. Neues sofort eintragen, Erledigtes nachziehen. Entscheidungen bleiben bei Florian. Vor jedem inhaltlichen Vorschlag die betroffenen Dateien lesen.
- **Besitzer-Kopf:** Jede Notizdatei beginnt mit `{Besitzer: …}`. Inhalte in Claude-Dateien sind Claudes Notizen und Lesarten, nie ungeprüft als Florians Aussage oder als Tatsache behandeln. Herkunftsmarkierungen (Flo, current idea, proposed, open, durchgestrichen) beibehalten.
- **Sprache der Notizen: Deutsch.** Zitate im Original, Fachbegriffe wie im Fach.
- **Markierungen** für das Dashboard (`make dashboard`): Ereignisse `{Name = Zeit | Figur, …}`, Epochen `{Epoche Name = Zeit..Zeit}`, Quellen `{Quelle | …}`, Figuren `{Figur: …}`. Zeit ist Tōryō-Zeit (T+0 = Lesezeit), absolut oder relativ zu anderen Ereignissen. Neue Einträge immer in dieser Form, bestehende Markierungen nie in Fließtext auflösen.

## Änderungen am Story-Material: direkt in der Datei, Florian prüft im Dashboard

- **Story-Material** = Manuskripte (`toryo.txt`, `lichen.txt`) und alle Notizen unter `notes/` (Welt, Plot, Figuren, Quellen, Entscheidungen).
- **Keine Vorschläge im Chat.** Bittet Florian um eine Änderung oder ergibt sie sich aus der Arbeit, ändert Claude die Datei direkt. Florian sieht sie im Dashboard als Diff und übernimmt (✓) oder verwirft (✗) sie pro Stück. Im Chat nur knapp sagen, was geändert wurde und wo.
- **Story-Material nie stagen oder committen.** Das Übernehmen im Dashboard ist Florians Freigabe und erzeugt den Commit.
- **Dashboard-Kontext:** Bezieht sich Florian auf „das“, „hier“ oder „die Markierung“, zuerst `curl -s localhost:8000/api/context` lesen (Spalten, sichtbare Zeilen, markierter Text) statt nachzufragen. Steuern über `POST /api/command`, siehe `dashboard/README.md`.
- **Vor dem Ändern die Datei frisch lesen** – Florian schreibt parallel.
- **`CLAUDE.md` und Code** (`dashboard/`, `build/`, `Makefile`): `CLAUDE.md` nur nach konkretem Vorschlag (exakter Originaltext plus neuer Text) und Florians „GO“. Für Code gilt, was Florian für die Sitzung festlegt.

Antworten auf Deutsch, knapp und nüchtern. Beim Gefragten bleiben. Aussagen über reale Ereignisse erst recherchieren.
