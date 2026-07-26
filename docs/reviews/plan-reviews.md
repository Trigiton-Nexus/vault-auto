# Plan-Reviews — Opus

Externe Reviews des Implementierungsplans durch Claude Opus (Stand 2026-07-26). Original-Review-Texte in der privaten Telegram-Konversation; hier sind die **konkreten Findings pro Runde** dokumentiert.

Die Pläne v1–v4 sind eingefroren im `plan/`-Verzeichnis; **v5 ist der aktuelle Stand** und pending-Opus-Approval.

## v1 (Erstentwurf)

**Anlass:** Volker gab grünes Licht für Konzept v4 → Implementation-Plan nötig.

**Inhalt:** 5 Phasen (Git-Init, vault_lib.py Helper, 7 Skripte, Cron-Setup, Validierung).

**Was blieb für Opus offen:**
- Plan war vage bei "Klasse-A genau was"
- Keine Reihenfolge-Tests für Atomic Operations
- Keine Datenfluss-Dokumentation

## v2 (Opus-Runde 1)

**Was Opus fand (12 Punkte):**
1. `vault_apply_revert.py` fehlte Revert-Konflikt-Behandlung
2. Atomare Writes fehlten (temp + fsync + dir-fsync)
3. Lockfile-Konzept fehlte komplett
4. Pflicht-Felder-Defaults-Tabelle in v1 verloren
5. `vault_auto_apply.py` Aufgabenstellung unklar (Audit vs. Doctor)
6. Doctor-LLM-Trennung in deterministisch + LLM
7. Helper-API-Erweiterungen fehlten (Hash, Drift-Detection, etc.)
8. `vault_apply_revert.py` Cron-Race
9. `vault_apply_approved.py` als Akteur fehlte
10. Ohne vault-lib-Erweiterung kein Plan
11. Test-Fall `find_aggregation_candidates` rechnerisch falsch
12. Test-Fall `find_auto_remove_candidates` rechnerisch falsch

**Was in v2 übernommen wurde:**
- ✅ Atomare Writes mit fsync
- ⚠ Lockfile-Konzept skizziert, aber Implementation unklar
- ⚠ Pflicht-Felder-Tabelle rückübersetzt aber noch verbesserungsfähig
- ⚠ Doctor-Trennung geplant
- ⚠ Helper-API dokumentiert
- ✅ Test-Fälle rechnerisch korrekt (2024-05-15 für >730 Tage)

## v3 (Opus-Runde 2)

**Was Opus fand (13 Punkte):**
- B1: Wochen-Zähler für Klasse-C hat keinen Speicher (Wiederholung!)
- B2: Content-Hash-Signatur reicht nicht — `{hash, first_seen}` nötig
- B3: `git commit --abort` existiert nicht (Name falsch)
- B4: Helper-API-Diskrepanz `audit/stats_diff` (kein Schreiber)
- ⚠ Risiko 4 falsch dimensioniert (Snapshot-Grösse nicht 50MB bei Vault-Grösse 1.6 MB)
- ⚠ Revert-Sequenz Sortierung ohne Fix
- ⚠ Vault-Init-Stolperstein Git-Identität
- ⚠ `[[Hinweis]]` ist Wikilink-Müll → Frontmatter-Attachment
- ⚠ Cron-Bundle einmalig widerspricht Setup
- ⚠ `get_dirty_tree` ohne untracked Files
- ⚠ Atomare Writes ohne fsync
- ⚠ Wochen-Zähler vor Versand erhöht
- ⚠ Zeitsschätzung Phase 2 unrealistisch

**Was in v3 übernommen wurde:**
- ✅ Item-IDs + Wochen-Zähler-Speicher (Decisions-Datei)
- ✅ Content-Hash-Signatur mit first_seen
- ✅ Reale Git-Failure-Modes dokumentiert
- ✅ Stats-Snapshot-Schreiber in collect()
- ✅ Snapshot-Grösse-Erwartung korrigiert (1.6 MB, nicht 50 MB)
- ✅ Doc-String für Revert-Reihenfolge
- ✅ `git config` in Phase 1 ohne --global
- ✅ Frontmatter-`attachment:` statt Wikilink
- ✅ Cron-Bundle wöchentlich im Anschluss an Sonntagsdigest
- ✅ `get_dirty_tree` mit untracked-File-Erkennung
- ✅ Atomare Writes mit flush + fsync
- ⚠ Wochen-Zähler — noch vage beschrieben

## v4 (Opus-Runde 3 — diese Version)

**Was Opus fand (16 Punkte, davon 5 Blocker und 11 Details):**

**5 echte Blocker:**
- B1: `collect()` crasht bei Path-Objekten in JSON
- B3: Decisions-Datei mit dynamischen Keys im Frontmatter → Self-Repair-Loop
- B5: Datums-Arithmetik auf Strings → Staleness-Check fällt aus

**2 Detail-Blocker:**
- B2: Decisions-Datei wird vom Digest unbemerkt geschrieben → Dirty-Tree-Alarm
- B4: get_dirty_tree matcht nie (Pfad-Vergleich inkonsistent)

**11 Detail-Punkte:**
6–16: Signatur-Inkonsistenz (mark_erledigt vs increment_pushed_weeks), Decisions-Datei als Datenbank vs Log, LLM-Failure-Pfad hebelt Staleness-Alarm aus, Auto-Apply→Doctor Abhängigkeit falsch, Daily-Briefing-Inhalt nicht Vault-only, Atomic-Write-Spec, `make_item_id` ohne Separator (kollidiert bei ähnlichen Inputs), Revert-Reihenfolge, kein Lockfile, Class-C-Hard-Cut ohne Wochen-Zähler, Markdown-Parsing statt fenced-YAML.

**Was in v4 übernommen wurde:**
- ✅ Pfad-Konvention festgelegt (alles relativ zu VAULT = Repo-Root)
- ✅ `rel()` Helper hinzugefügt
- ✅ Content-Hash als primitive (kein Path-Objekt)
- ✅ `_atomic_write_yaml_block` für Decisions (FM bleibt statisch, Body-YAML-Block austauschbar)
- ✅ `parse_iso` mit Naive-Fallback
- ✅ `days_since`/Staleness via `doctor_run_at` (nicht mtime)
- ✅ `get_dirty_tree` mit Set-Match `MADRCU` und Filter-Reihenfolge
- ✅ `now_dt()/now_iso()/hours_since()` als Stale-Primitive
- ✅ Decisions-Datei mit `git_commit_decisions_file()` durch Digest selbst committed
- ✅ Konsistente Signaturen (alle mutations-in-place, einmal speichern)
- ⚠ LLM-Failure → degraded-Passthrough mit `degraded: True`, Digest rendert Hinweis
- ⚠ Auto-Apply macht Audit selbst auf, nicht über Doctor
- ⚠ Daily-Briefing pausieren (nicht remove), `notes/_meta` ist neu aus Vault_LIB
- ✅ Lockfile-Spec
- ✅ Hard-Cut triggert Wochen-Zähler nicht

**Status nach v4:** Opus pending auf Patch-Liste. Code-Skeletons gepatched entsprechend.

## v4 → v5 Patch-Liste (Opus-pending)

Diese Liste wurde an Opus geschickt (siehe `plan/opus-patch-liste-v4-to-v5.md`). Opus forderte statt eines v5-Volltext-Patches eine Patch-Liste.

**Inhalts-Schema:** pro Patch (Datei + Bereich + alte Zeile + neue Zeile + Begründung).

**Was die Patch-Liste adressiert:**

| # | Patch | Vorher | Nachher |
|---|---|---|---|
| 1 | Pfad-Konvention in Vorbedingungen-Block | implizit | explizit, mit `rel()` Helper |
| 2 | `git_commit_decisions_file` Reihenfolge | add vor check (still bug) | add VOR check (korrekt) |
| 3 | Digest-Wochen-Zähler nach Push | save vor push | push vor save |
| 4 | Revert-Sortierung | `sorted(reverse=True)` | git-log native order |
| 5 | Staleness-Alarm pusht nichts | `return render_alarm()` | `telegram_send(render_alarm())` |
| 6 | `parse_iso` Naive-Fallback | `fromisoformat` ohne tzinfo | `replace(tzinfo=...)` |
| 7 | `get_dirty_tree` Pfad-Vergleich | `"_meta/..."` | `"notes/_meta/..."` |
| 8 | 4 weitere Kleinere Punkte | teils fehlend | vollständig |
| 9 | 5 Reihenfolge-Tests | dokumentiert | als Test-Suite eingebaut |

## v5 (Patch-Liste eingearbeitet)

Die Patch-Liste war erstellt, aber nie in den Plan zurückgespielt — v4 trug weiterhin die Fassungen, die sie korrigiert. `docs/plan/v5.md` ist v4 mit allen neun Punkten eingearbeitet.

Zusätzlich in v5 behoben, was beim Einarbeiten auffiel:

- **Parser-Desync in `get_dirty_tree()`:** das `continue` im Exclusion-Filter übersprang das `i += 2` für Rename-/Copy-Einträge. Ein Rename unterhalb eines gefilterten Pfads liess die NUL-Auswertung den nachfolgenden Quellpfad als Status-Eintrag lesen. Die Patch-Liste nennt das unter „Filter NACH i_advance-Berechnung", ohne den Effekt zu beschreiben.
- **Helper- und Test-Zahlen:** 11/12/13 Helper und „12 Test-Cases" über einer 13-zeiligen Tabelle sind auf 13/13 vereinheitlicht.
- **Aufwandsschätzung eingegrenzt:** die 300 min für Phase 2 gelten nur für die deklarierten Helper. Die Skript-Bodies benutzen rund 22 weitere, nirgends spezifizierte Symbole — jetzt in `skeletons-v5.md` gelistet.

**Was v5 NICHT löst:** vier Punkte, die Policy sind und keine Patches. Sie stehen in `offene-entscheidungen.md` (E1–E4) und blockieren je einen Schritt der Test-Sequenz. E1 ist funktional relevant — der Content-Hash-Cache hat keinen Owner, womit die Promotion-Regel nie feuert.

## Was bewusst nicht im Plan steht

- Konkrete Implementation-Implementation der 5 Skripte (Schritt 3)
- Cron-Wrapper-Script für `vault-git-bundle.sh` (kommt in Phase 4)
- Performance-Tuning (Sub-Sekunden Git-Commits)
- Multi-User-Unterstützung (nicht relevant)

## Original-Review-Texte

Nicht im Repo. Wer die Originale braucht: bei Volker anfragen (Telegram-Konversation 26.07.26).
