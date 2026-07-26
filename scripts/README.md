# scripts/

Hier landet die echte Python-Implementation der Vault-Automation.

## Status: wartet auf Opus-Approval

Dieses Verzeichnis ist absichtlich leer, bis **Plan v5** (`docs/plan/v5.md`) freigegeben ist. Die Opus-Patch-Liste v4→v5 ist dort vollständig eingearbeitet.

Zusätzlich müssen die vier offenen Entscheidungen in `docs/reviews/offene-entscheidungen.md` getroffen sein — E1 blockiert `vault_doctor_collect.py`, E2 blockiert `vault_apply_approved.py`, E3 blockiert `vault_sunday_digest.py`, E4 blockiert schon den Git-Init. Ohne Approval und ohne diese Entscheidungen wird nichts implementiert.

## Was hier entstehen wird

| Datei | Phase | Zweck |
|---|---|---|
| `vault_lib.py` | Phase 2 | 24 Helper-Funktionen, gemeinsam genutzt von allen Skripten |
| `vault_auto_apply.py` | Phase 3.2 | So 03:30, Klasse-A-Fixes + Foreign-Edit-Isolation |
| `vault_doctor_collect.py` | Phase 3.3 | So 04:00, deterministische Fakten-Sammlung |
| `vault_doctor_classify.py` | Phase 3.4 | So 04:15, LLM-Klassifizierung |
| `vault_sunday_digest.py` | Phase 3.5 | So 08:00, konsolidierter TG-Digest |
| `vault_apply_approved.py` | Phase 3.6 | on-request, Approvals anwenden |
| `vault_apply_revert.py` | Phase 3.7 | on-request, Auto-Apply-Commits rückgängig |
| `vault_add_touched_helper.py` | Phase 3.1 | manueller Einmal-Lauf, setzt `touched` aus `stand` |
| `skeleton.py` | sofort | Stub-Skript das zeigt wie ein typisches Skript aussieht (schon da) |

Macht 7 Skripte plus die gemeinsame Lib: 4 laufen als Cron, 2 on-request, 1 einmal von Hand.

Die Skript-Bodies in `docs/skeletons/skeletons-v5.md` benutzen ausserdem rund 22 Symbole, für die es noch keine Signatur gibt (Git-Wrapper, Telegram, Frontmatter-I/O). Ein Teil davon existiert vermutlich schon in Volkers bestehender `vault_lib.py` / `telegram_table.py` — das ist vor Schritt C zu prüfen, statt es neu zu schreiben.

## Was hier bewusst NICHT landet

- **Kritische Updates** an `~/.hermes/scripts/vault_lib.py` (Volkers bestehende Lib) — die wird additiv erweitert, nicht hier dupliziert
- **Konfiguration** wie Cron-Schedules — die gehören in die `cronjob`-Verwaltung von Hermes
- **Tests gegen die Live-Vault** — Tests laufen gegen lokale Mock-Daten, nicht gegen Volkers `~/.hermes/vault/notes/`

## Ablage-Ort in der Realität

Die echte Implementation läuft nicht in diesem Repo. Sie liegt in:
- `~/.hermes/scripts/vault_lib.py` (additive Erweiterung)
- `~/.hermes/scripts/vault_*.py` (5 neue Skripte)

Dieses Repo hier dient als **Spezifikation und Diskussions-Grundlage**, nicht als Code-Quelle. Volker kann das Repo klonen und testen, aber die Skripte entstehen in seiner Hermes-Umgebung.

## Wer darf mit-editieren

Aktuell nur Trigiton-Nexus (Volker). Wenn weitere LLMs mitarbeiten, MÜSSEN sie `docs/plan/v5.md` und `docs/reviews/offene-entscheidungen.md` als Eingangstest nehmen.

## So geht's weiter

Nach Opus-Approval und Entscheidung zu E1–E4:
1. Volker sagt "los, implementiere Phase 2"
2. Skript-Schritte werden einzeln implementiert mit Tests
3. Reihenfolge: `vault_lib.py` Helpers → Touched-Helper → Auto-Apply → Doctor-Collect → Doctor-Classify → Digest → Apply-Approved → Apply-Revert
4. Jedes Skript vor dem nächsten: `_self_test()` muss grün sein
