# Entscheidungen E1–E4 — erledigt

> **Status: alle vier entschieden am 2026-07-26 durch Volker.** Durchgehend die empfohlene Option. Umgesetzt in `docs/concept/v4.1.md`, `docs/plan/v5.md` und `docs/skeletons/skeletons-v5.md`. Es gibt keine offenen Blocker mehr — es fehlt nur noch das Opus-Approval von Plan v5.
>
> Dieses Dokument bleibt als **Begründungs-Spur** stehen: warum die Frage überhaupt aufkam, welche Optionen es gab und warum die gewählte gewonnen hat. Wer später fragt „warum schreibt eigentlich nur Doctor den Hash-Cache?", findet die Antwort hier und nicht im Commit-Log.

**Adressat:** Volker (Policy) und Opus (Review)
**Anlass:** Beim Einarbeiten der Opus-Patch-Liste v4→v5 sind vier Punkte aufgefallen, die keine Patch-Fragen sind, sondern **Entscheidungen**. Sie liessen sich nicht mechanisch lösen, weil jeweils mehrere Optionen vertretbar waren und die Wahl Policy ist.

Format wie von Opus verlangt: Stelle · Ist-Zustand · Optionen · Empfehlung · Begründung.

---

## E1 — Der Content-Hash-Cache hat keinen Owner

**Entschieden:** Option A — Doctor wird Owner. Umgesetzt in Konzept v4.1 §6, Plan v5 Skript 2+3, `refresh_content_hashes()`.
**War:** funktionale Lücke — ein Kern-Feature feuerte nie

### Stelle

- `docs/concept/v4.md` §6, Abschnitt „Hash-Speicher": *„Owner: Doctor schreibt diesen Cache einmal pro Sonntagslauf"*
- `docs/plan/v5.md` Skript 2 Schritt 5 und `docs/skeletons/skeletons-v5.md`: `save_content_hashes()` wird **ausschliesslich** von `vault_auto_apply.py` aufgerufen, und dort nur über `just_fixed`
- `vault_doctor_collect.main()` ruft `save_content_hashes()` nie auf

### Ist-Zustand

Eine Notiz, die Auto-Apply nie anfasst — also jede saubere Notiz mit vollständigem Frontmatter — bekommt nie einen Eintrag in `content_hashes`. Damit hat sie kein `first_seen`, und `find_promotion_candidates()` („entwurf UND `first_seen` > 14 Tage") kann sie nicht finden.

Konsequenz: **Sektion 4 des Sonntagsdigests (Promotion-Vorschläge) bleibt dauerhaft leer.** Genau für die Notizen, um die es geht — saubere `entwurf`-Notizen, die reif für `konzept` oder `aktiv` sind — greift die Regel nie. Auffallen würde das erst nach Wochen, weil ein leerer Abschnitt wie „nichts zu tun" aussieht.

Zweiter, kleinerer Widerspruch an derselben Stelle: Konzept §6 spezifiziert `.runtime/content_hashes.jsonl` als **JSON Lines**, eine Zeile pro Note. `save_content_hashes()` schreibt über `_atomic_write_json` ein einzelnes JSON-Objekt. Dateiendung und Format passen nicht zusammen.

### Optionen

**A — Doctor wird Owner (Konzept-konform).**
`vault_doctor_collect.main()` berechnet die Hashes über alle Notizen und ruft `save_content_hashes()` auf. Auto-Apply schreibt den Cache gar nicht mehr.
*Kosten:* ein voller Hash-Lauf über die Vault pro Sonntag. Bei 1000 Notizen à ~4 KB sind das ~4 MB lesen und 1000 SHA-256 — unter einer Sekunde. Der Cache ist damit immer vollständig.
*Risiko:* Zwischen Auto-Apply (03:30) und Doctor (04:00) liegen die Hashes eine halbe Stunde daneben. Da nur Doctor sie liest, ist das folgenlos.

**B — Auto-Apply bleibt Owner, Konzept §6 wird korrigiert.**
Zusätzlich muss Auto-Apply die Hashes aller Notizen schreiben, nicht nur der gefixten — sonst bleibt die Lücke bestehen. Damit macht Auto-Apply Doctor-Arbeit.

**C — Beide schreiben.**
Ausdrücklich nicht empfohlen: zwei Schreiber auf einen atomar geschriebenen Voll-Rewrite heisst Last-Writer-Wins, und die Reset-on-change-Logik in `save_content_hashes()` würde je nach Reihenfolge unterschiedliche `first_seen`-Werte produzieren.

### Empfehlung → gewählt

**Option A.** Sie ist konzept-konform, hält den Rollenschnitt sauber (Auto-Apply repariert, Doctor beobachtet) und kostet praktisch nichts. Auto-Apply verliert Schritt 5 komplett.

Zum Format: `.jsonl` in `.json` umbenennen und beim Objekt bleiben. Echtes JSONL hätte nur bei append-only-Zugriff einen Vorteil, den es hier nicht gibt — die Datei wird ohnehin komplett neu geschrieben.

### Was dann noch zu prüfen ist

Wenn Doctor Owner ist, muss der Erstlauf einen leeren Cache füllen, ohne dass alle Notizen ein `first_seen` von heute bekommen — sonst gibt es 14 Tage lang keine Promotion-Vorschläge, und danach alle auf einmal. Konzept §6 hat dafür den Git-Fallback (`git log -p` rekonstruiert historische Hashes). Beim Erstlauf ist der aber wertlos, weil die Vault erst in Phase 1 initialisiert wurde und jede Notiz genau einen Commit hat — dasselbe Problem wie E4.

---

## E2 — Der Digest→Approval-Datenvertrag ist nicht definiert

**Entschieden:** Option C — Vorschlag aus geschlossener Liste plus optionaler Override. Umgesetzt in Konzept v4.1 §4+§7, Plan v5 Skript 4+6, Schema für `last_digest_items.json`.
**War:** grösste konzeptionelle Lücke — ein ganzer Pfad war nur als Ablauf, nicht als Datenstruktur beschrieben

### Stelle

- `docs/skeletons/skeletons-v5.md`, `vault_apply_approved.main()`: `apply_item_change(rendered[num])`
- `save_digest_rendering()` / `load_digest_rendering()` und die Datei `last_digest_items.json`
- `docs/concept/v4.md` §4: *„Vorlage-Diff im Digest"* und §10 (Audit-Loop)

### Ist-Zustand

Drei Dinge fehlen:

1. **`apply_item_change()` hat keine Spezifikation.** Der Name steht im kanonischen Skeleton, sonst nichts. Was die Funktion tut, hängt vollständig davon ab, was in `rendered[num]` steht.
2. **`last_digest_items.json` hat kein Schema** und taucht in keiner Runtime-Datei-Liste des Konzepts auf — anders als `vault_digest_facts.json`, `vault_digest_classified.json`, `vault_digest_input.json`, `content_hashes`, `vault_stats_snapshot.json`.
3. **Der Approval-Befehl trägt keine Antwort.** `approve klasse-c 2,4,7` transportiert Indizes. Klasse C ist aber per Definition *„Probleme, die Volker selbst entscheiden muss"* — Konzept §3 nennt als Beispiel: `status: "plan v1.2 — Architektur-Korrektur"` → *„Welcher echte Token?"*. Die Antwort auf diese Frage ist `plan`, und sie steckt in keinem der drei Elemente.

Implizit muss also gelten: **der Digest enthält pro Klasse-C-Item bereits einen konkreten Vorschlag**, und `approve` heisst „wende den Vorschlag an". Konzept §4 deutet das mit „Vorlage-Diff" an. Dann ist aber offen, wer den Vorschlag erzeugt — im Facts-Schema von `vault_doctor_collect` gibt es kein Feld dafür, und `vault_doctor_classify` ist laut Konzept §7 auf *„LLM klassifiziert nur, generiert nicht"* festgelegt. Einen Status-Token vorzuschlagen ist Generierung.

### Optionen

**A — Classify erzeugt den Vorschlag, `approve` wendet ihn an.**
Das Facts-Schema bekommt pro Item ein `proposal`-Feld (Zielfeld, alter Wert, neuer Wert). Der Digest rendert es als Diff. `apply_item_change()` ist dann eine generische Funktion: setze `item["field"]` in `item["path"]` auf `item["proposal"]["new"]`.
*Kosten:* Das Prinzip „LLM klassifiziert nur" wird aufgeweicht. Dafür ist der Vorschlag auf ein Feld aus `ALLOWED_STATUS` / `ALLOWED_TOPIC` beschränkt — also eine Auswahl aus einer geschlossenen Liste, keine Freitext-Generierung. Das lässt sich beim Anwenden deterministisch validieren.

**B — Approval-Befehle tragen die Antwort mit.**
`approve klasse-c 2=plan 4=aktiv`. Kein LLM-Vorschlag nötig, Volker entscheidet explizit.
*Kosten:* Deutlich mehr Tipparbeit am Sonntagmorgen auf dem Handy, und Volker muss den Kontext jedes Items im Kopf haben. Bei 20 Items unbrauchbar.

**C — Hybrid.** Classify schlägt vor (A), Volker kann überschreiben (B): `approve klasse-c 2, 4=aktiv`.

### Empfehlung → gewählt

**Option C**, implementiert als A plus optionalem Override. Der Normalfall bleibt `approve klasse-c 2,4,7`, und dort wo der Vorschlag danebenliegt, korrigiert Volker gezielt. Die Validierung gegen `ALLOWED_STATUS`/`ALLOWED_TOPIC` läuft in beiden Fällen deterministisch in `vault_apply_approved.py`, nicht im LLM.

Dazu gehört ein festes Schema für `last_digest_items.json`, ungefähr:

```json
{
  "digest_date": "2026-07-26",
  "doctor_run_at": "2026-07-26T04:00:00+02:00",
  "items": [
    {
      "num": 2,
      "id": "a1b2c3d4e5f6",
      "problem_type": "invalid-status",
      "path": "notes/Projekte/foo.md",
      "field": "status",
      "current": "plan v1.2 — Architektur-Korrektur",
      "proposal": "plan",
      "proposal_source": "llm-classify"
    }
  ]
}
```

`num` ist die im Digest gerenderte Nummer und nur bis zum nächsten Digest gültig — deshalb muss `vault_apply_approved.py` prüfen, dass `digest_date` zum aktuellen Digest passt, bevor es Indizes auflöst. Sonst wendet ein spät abgeschickter Approve-Befehl die Nummern der Vorwoche auf die Items dieser Woche an.

### Was dann noch zu prüfen ist

Konzept §7 (*„LLM klassifiziert nur, generiert nicht"*) müsste in einem v4.1 präzisiert werden zu: „LLM klassifiziert und wählt aus geschlossenen Listen; freie Textgenerierung findet nicht statt."

---

## E3 — Zwei konkurrierende Approval-Fenster

**Entschieden:** (a) Option A — ein Timer, 4 Wochen. (b) Option A — `build_numbered_items()` kürzt selbst. Umgesetzt in Konzept v4.1 §8+§9, Plan v5 Skript 5.
**War:** Widerspruch innerhalb des Konzepts

### Stelle

- `docs/concept/v4.md` §4, Überschrift: *„Ein einziger Skip-Timer (Opus-v3 Punkt 7)"* — 4 Wochen, dann `wontfix`
- `docs/concept/v4.md` §8, Retention-Tabelle: Aggregation und Auto-Löschung mit **14-Tage-Approval-Window**
- `docs/concept/v4.md` §9: *„Overflow-Items zählen NICHT im Wochen-Zähler"*
- `docs/skeletons/skeletons-v5.md`, `vault_sunday_digest.main()`: inkrementiert über alle `items_for_render`

### Ist-Zustand

Zwei Punkte, beide in derselben Mechanik:

**(a) Zwei Timer.** §4 stellt ausdrücklich als Design-Ziel auf, dass es genau *einen* Skip-Timer gibt — begründet mit „einfacher zu erklären, einfacher zu implementieren, leicht zu verfolgen". §8 führt für Aggregations- und Auto-Lösch-Items ein zweites Fenster von 14 Tagen ein. Beide Item-Arten laufen durch dieselbe `decisions`-Datei und dieselbe `increment_pushed_weeks()`-Funktion, die bei 4 auf `wontfix` schaltet. Bei wöchentlichem Digest sind 14 Tage = 2 Pushes, 4 Wochen = 4 Pushes. Welcher gilt?

**(b) Overflow.** §9 sagt, Items ab Rang 21 zählen nicht mit, weil Volker sie nie gesehen hat. Der Digest inkrementiert aber über `items_for_render`. Ob `build_numbered_items()` bereits gekürzt liefert oder die volle Liste und erst `render_7_section_digest()` kürzt, ist nirgends festgelegt. Liefert es die volle Liste, altern unsichtbare Items Richtung `wontfix` — genau das, was §9 verhindern soll.

### Optionen

**(a) Timer**

**A — Ein Timer, 4 Wochen, für alles.** §8 wird auf 4 Wochen angeglichen. Aggregation und Auto-Löschung sind ohnehin nicht eilig — die Files sind schon 365 bzw. 730 Tage alt.
**B — Zwei Timer bleiben,** §4 wird umformuliert: ein Timer für Klasse C, ein zweites Fenster für Retention. `increment_pushed_weeks()` braucht dann eine Schwelle pro Item-Typ.

**(b) Overflow**

**A — `build_numbered_items()` liefert bereits gekürzt** (Top 10 Klasse A, Top 20 Klasse C), Overflow separat und ohne IDs.
**B — Volle Liste, Kürzung beim Rendern,** und die Zähler-Schleife überspringt alles ab Rang 21.

### Empfehlung → gewählt

**(a) Option A** — ein Timer, 4 Wochen. Das war die ausdrückliche Absicht von §4; §8 hat sie vermutlich nur überlebt, weil die Retention-Sektion älter ist. Die zwei zusätzlichen Wochen kosten bei einem 365 Tage alten File nichts.

**(b) Option A** — `build_numbered_items()` kürzt. Dann kann die Zähler-Schleife naiv über alles laufen, was sie bekommt, und der Invariant „nur gerenderte Items zählen" ist strukturell erzwungen statt durch eine Bedingung, die man beim nächsten Refactor vergisst.

---

## E4 — `stand`-Backfill liefert nach dem Snapshot-Commit systematisch „heute"

**Entschieden:** Option A+B — vierstufige Kette. Umgesetzt in Konzept v4.1 §6.1, Plan v5 Phase 1 (`SNAPSHOT_COMMIT`) und Phase 2 (`resolve_stand_backfill()`).
**War:** Logikfehler — die Regel erzeugte genau das Ergebnis, das sie verhindern sollte

### Stelle

- `docs/concept/v4.md` §6.1: *„**NICHT** ‚jetzt' verwenden (würde falsches Datum suggerieren). **Stattdessen** das Datum des **ersten Git-Commits** dieser Datei: `git log --diff-filter=A -1 --format=%aI -- <file>`"*
- `docs/plan/v5.md` Phase 1: `git add . && git commit -m "snapshot: vault state pre-v4-automation"`

### Ist-Zustand

Phase 1 legt **einen** Commit über die gesamte bestehende Vault an. Damit ist der „erste Commit" jeder Altnotiz derselbe: der Init-Tag. `--diff-filter=A -1` liefert für eine Notiz von 2024 also 2026-07-26.

Die Fallback-Kette greift nicht: `git log -1` liefert denselben Commit, und `stat -c %y` wird laut §6.1 nur erreicht, *„wenn Git den File nicht kennt"* — Git kennt ihn ja.

Ergebnis: Alle Altnotizen ohne `stand` bekommen als Backfill „heute". Das ist wörtlich das, was §6.1 im ersten Satz ausschliesst. Und es ist nicht folgenlos: `stand` ist laut §6 „letzte inhaltliche Änderung", und der Sonntagsdigest zeigt Vault-Wachstum. Eine Notiz von 2024 mit `stand: 2026-07-26` sieht für immer neu aus.

### Optionen

**A — Fallback-Reihenfolge umdrehen für Pre-Init-Files.**
Ist das erste Commit-Datum einer Datei identisch mit dem Snapshot-Commit, ist Git für diese Datei keine Quelle. Dann `stat -c %y` (mtime) verwenden, das bei einer nie kopierten Vault die letzte echte Bearbeitung ist.
*Risiko:* `cp -a` in den Vorbedingungen erhält mtimes — gut. Ein späterer Restore aus einem Backup ohne `-a` würde sie verlieren.

**B — Backfill aus dem Dateinamen, wo möglich.**
Daily-Notes heissen `YYYY-MM-DD.md`; für die ist das Datum exakt. Für alle anderen A oder D.

**C — Reicherer Init statt eines Snapshot-Commits.**
Die Vault in Tranchen nach mtime committen, ältestes zuerst, mit `--date`. Dann stimmt `--diff-filter=A` tatsächlich.
*Kosten:* deutlich aufwendigerer Phase-1-Schritt, und die Commit-Historie suggeriert eine Genauigkeit, die sie nicht hat.

**D — `stand: unbekannt` für alle Pre-Init-Files.**
§6.1 sieht das als letzten Fallback vor („als Flag, Doctor pusht das nächste Digest").
*Kosten:* bei vielen Altnotizen ein sehr langer Klasse-C-Block im ersten Digest.

### Empfehlung → gewählt

**A, kombiniert mit B.** Konkret als Kette:

1. Dateiname matcht `YYYY-MM-DD` → dieses Datum (exakt für Daily-Notes)
2. sonst: erstes Commit-Datum, **sofern es nicht der Snapshot-Commit ist**
3. sonst: `stat -c %y` (mtime)
4. sonst: `stand: unbekannt`

Schritt 2 braucht die Snapshot-Commit-SHA als bekannte Konstante — die entsteht in Phase 1 und sollte dort in `vault_lib.py` als `SNAPSHOT_COMMIT` festgehalten werden. Das ist ein zusätzlicher Helper, der in der 300-min-Schätzung noch nicht enthalten ist.

D bleibt als Endglied erhalten, wird durch 1–3 aber selten erreicht.

---

## Konzept-Errata → in v4.1 eingearbeitet

`docs/concept/v4.md` ist als Opus-stable eingefroren und wurde **nicht** angefasst. Die folgenden Stellen waren schlicht veraltet — sie ändern keine Policy, sie beschrieben nur einen Zustand, den das Dokument an anderer Stelle selbst schon überholt hatte. Sie sind zusammen mit E1–E4 in `docs/concept/v4.1.md` korrigiert.

| Stelle | Ist | Soll |
|---|---|---|
| §2, Punkt 2 der Akteur-Allowlist | `vault_doctor.py` (So 04:00) | `vault_doctor_collect.py` (04:00) + `vault_doctor_classify.py` (04:15) |
| §7, Cron-Inventar-Tabelle | eine Zeile `vault_doctor.py`, Modus „Python+LLM" | zwei Zeilen, entsprechend §7 „Doctor-Architektur" darunter |
| §7, Akteur-Allowlist-Block | `vault_doctor.py → Sonntag 04:00` | wie oben |
| §7, Staleness-Alarm-Beispiel | `Manual: python3 ~/.hermes/scripts/vault_doctor.py` | beide Skripte, in Reihenfolge |
| §11, Verwandte Notizen | „`git` (geplant)" | Git ist ab Phase 1 nicht mehr geplant, sondern gesetzt |

Der Split in collect + classify ist in §7 unter „Doctor-Architektur (Opus-v3 Punkt 9)" bereits beschlossen und beschrieben — die Allowlist und die Tabelle darüber wurden nur nicht nachgezogen.

---

## Zusammenfassung

| # | Punkt | Entschieden | Umgesetzt in |
|---|---|---|---|
| E1 | Content-Hash-Cache ohne Owner | Doctor wird Owner, `.jsonl` → `.json` | Konzept v4.1 §6 · Plan v5 Skript 2+3 · `refresh_content_hashes()` |
| E2 | Digest→Approval-Datenvertrag | Vorschlag aus geschlossener Liste + optionaler Override, festes Schema | Konzept v4.1 §4+§7 · Plan v5 Skript 4+6 · `apply_item_change()`, `parse_approve_args()` |
| E3 | Zwei Approval-Fenster | ein Timer (4 Wochen); `build_numbered_items()` kürzt selbst | Konzept v4.1 §8+§9 · Plan v5 Skript 5 |
| E4 | `stand`-Backfill nach Snapshot | Kette Dateiname → Commit (nicht Snapshot) → mtime → unbekannt | Konzept v4.1 §6.1 · Plan v5 Phase 1+2 · `resolve_stand_backfill()`, `SNAPSHOT_COMMIT` |
| — | Konzept-Errata | in v4.1 eingearbeitet | `docs/concept/v4.1.md` |

**Neue Funktionen durch diese Entscheidungen:** `refresh_content_hashes()`, `resolve_stand_backfill()`, `apply_item_change()`, `parse_approve_args()`, `build_numbered_items()`, dazu die Konstante `SNAPSHOT_COMMIT`. Der Phase-2-Block umfasst damit 26 statt 24 deklarierte Funktionen; die Test-Tabelle hat 16 statt 14 Cases und einen sechsten Reihenfolge-Test.

**Was danach noch offen ist:** nur das Opus-Approval von Plan v5 und Volkers „los". Keine Design-Frage mehr.
