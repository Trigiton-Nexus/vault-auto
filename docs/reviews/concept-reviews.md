# Concept-Reviews — Opus

Externe Reviews des Konzepts `vault-management-final-2026.md` durch Claude Opus (Stand 2026-07-26). Original-Review-Texte sind in der privaten Telegram-Konversation; hier sind die **konkreten Änderungen** pro Phase dokumentiert.

## v1 (Erstentwurf)

**Anlass:** Volkers Antworten auf F1–F8 (Auto-Klassen, Topic-Taxonomie, Frequenz, Pflicht-Felder, Auto-Skip).

**Inhalt:** 8 Sektionen, Tabellen mit ASCII-Border.

**Bekannte Schwächen die zu v2 führten:**
- Kein expliziter Git-Backend, nur Konvention
- Taxonomie-Schwelle zu schwach (≥3 Files)
- Promotion-Uhr basierte auf `mtime`, anfällig für Auto-Apply-Commits
- Doctor→Digest-Kopplung undefiniert
- Auto-Skip-Regel widerspricht dem Digest-Wochen-Takt
- Keine Status-Taxonomie-Liste
- Datum-Drift im Kanon-Dokument selbst
- Keine Retention-Regelung

## v2 (Opus-Runde 1)

**Was Opus fand (9 substantielle Punkte):**
1. Kein Git-Backend — Klassen A silent nicht trustable
2. Taxonomie-Schwelle zu schwach (≥3 Files reicht nicht, Tippfehler-Risiko)
3. Promotion-Uhr via mtime (falsch)
4. Doctor→Digest-Kopplung undefiniert (JSON-Artefakt?)
5. Auto-Skip ist ein No-Op (Digest-Takt = 7 Tage)
6. `quelle: kuratiert` toter Zweig
7. Status-Taxonomie-Liste fehlt
8. Datums-Drift im Kanon-Doc selbst
9. Retention für Log-Notizen fehlt komplett

**Was in v2 übernommen wurde:**
- ✅ Git-Backend-Mentalität dokumentiert
- ✅ Taxonomie-Schwelle auf "≥3 Tage + ≥5 Files" gehärtet
- ⚠ Content-Hash-Ansatz skizziert (aber falsch in v2)
- ✅ Doctor-Coupling mit Artefakt + Staleness-Alarm
- ✅ Auto-Skip 4-Wochen mit `wontfix`-State
- ✅ `quelle: kuratiert` beibehalten (Volker-Wahl, "volle v1")
- ✅ Status-Taxonomie aus `vault_lib.py:ALLOWED_STATUS` extrahiert
- ✅ Body-Stand entfernt
- ✅ Retention-Logik hinzugefügt

## v3 (Opus-Runde 2)

**Was Opus fand (13 Detail-Punkte):**
- B1: Digest darf Read-Only sein, Implementation schreibt unbemerkt in Decisions-Datei (self-repair-loop)
- B2: Class-C-Approval fehlt Akteur in Allowlist
- B3: Doctor commit fehlerhaft (committed nichts, exit 1)
- B4: `vault_apply_revert` git-revert--abort semantisch falsch
- B5: Pflichtfelder-Tabelle in v2 verloren
- B6: Cron-Window verbietet Hauptschreibpfad
- B7: Retention-Dauer-Ticker abgemildert (nicht pro File)
- B8: Status-Taxonomie fehlt
- B9: Klasse-C-Hard-Cut ohne Wochen-Counter
- B10: Datums-Drift behoben
- B11: Stages-Tool-Optionsfelder
- B12: Auto-Skip-Zweig hatte tote Aggregation
- B13: Doctor macht deterministische Arbeit im LLM

**Was in v3 übernommen wurde:**
- ✅ Self-Repair-Loop eliminiert (Decisions als YAML-Block im Body, nicht Frontmatter)
- ✅ `vault_apply_approved.py` als 6. Schreib-Akteur
- ✅ Doctor kein Commit mehr (nur Analyse → `.runtime/`)
- ✅ Revert-Docstring korrigiert (echtes `git revert --abort`)
- ✅ Pflichtfelder-Tabelle wieder rein
- ✅ Zeitfenster verboten, Akteur-Allowlist
- ✅ Monatsweise Aggregation, nicht pro File
- ✅ Status-Taxonomie mit Sub-Tabelle
- ✅ Hard-Cut mit Overflow-Logik
- ✅ Datums-Drift behoben (Stand-Datum aktuell gehalten)
- ✅ Pflicht-Felder-Tabelle komplett
- ⚠ Aggregation ohne Rollup: bleibt offen (Opus hatte Frage)
- ⚠ Doctor-LLM nur Semantik, deterministisches Python sammelt Fakten

## v4 (Opus-Runde 3, Opus-stable)

**Was Opus fand (10 Punkte):**
- B1: Self-Writer-Konzept mit Akteur-Allowlist, nicht Zeitfenster (B6-v3 verschärft)
- B2: Geltungsbereich/Systeme (Vault + Lib + Cron + Repos)
- B3: Klasse-A-Defaults sauber dokumentiert
- B4: Pflicht-Felder Tabelle mit `touched` erklärt
- B5: Pandoc-bezogene Korrekturen (Code-Listen-Literal)
- B6: Beziehung MEMORY-Konzept-Punkte
- B7: 4-Schichten-Trennung (nicht in Konzept, aber referenziert)
- B8: `vault_apply_approved` als eigenständiger Akteur
- B9: Daily-Briefing-Inhalt explizit "Vault-only"
- B10: Datums-Drift eliminiert

**Was in v4 übernommen wurde:**
- ✅ Akteur-Allowlist mit 5 Schreib-Akteuren (Hermes-Approval-Vote)
- ✅ Geltungsbereich klar dokumentiert
- ✅ Klasse-A-Defaults vollständig
- ✅ `touched`-Feld mit Update-Regel
- ✅ Code-Listen literal referenziert
- ✅ MEMORY-Konzept-Punkte explizit
- ✅ Referenz auf 4-Schichten (mit Hinweis "nicht das Vault-Konzept, aber als Pipeline-Architektur")
- ✅ `vault_apply_approved.py` ist eigner Akteur
- ✅ Vault-only explizit
- ✅ Datums-Drift dauerhaft eliminiert

**Status nach v4:** Opus-stable. Die v4 ist die kanonische Version und wird nicht weiter iteriert, ausser Volker wünscht Änderungen.

## Original-Review-Texte

Nicht im Repo. Wer die Originale braucht: bei Volker anfragen (Telegram-Konversation 26.07.26).
