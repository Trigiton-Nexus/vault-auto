# scripts/

Hier landet die echte Python-Implementation der Vault-Automation.

## Status: wartet auf Opus-Approval

Dieses Verzeichnis ist absichtlich leer, bis die **Opus-Patch-Liste v4→v5** (`docs/plan/opus-patch-liste-v4-to-v5.md`) freigegeben ist. Ohne Approval wird nichts implementiert.

## Was hier entstehen wird

| Datei | Phase | Zweck |
|---|---|---|
| `vault_lib.py` | Phase 2 | 12 Helper-Funktionen, gemeinsam genutzt von allen Skripten |
| `vault_auto_apply.py` | Phase 3.2 | So 03:30, Klasse-A-Fixes + Foreign-Edit-Isolation |
| `vault_doctor_collect.py` | Phase 3.3 | So 04:00, deterministische Fakten-Sammlung |
| `vault_doctor_classify.py` | Phase 3.4 | So 04:15, LLM-Klassifizierung |
| `vault_sunday_digest.py` | Phase 3.5 | So 08:00, konsolidierter TG-Digest |
| `vault_apply_approved.py` | Phase 3.6 | on-request, Approvals anwenden |
| `vault_apply_revert.py` | Phase 3.7 | on-request, Auto-Apply-Commits rückgängig |
| `skeleton.py` | sofort | Stub-Skript das zeigt wie ein typisches Skript aussieht |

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

Aktuell nur Trigiton-Nexus (Volker). Wenn weitere LLMs mitarbeiten, MÜSSEN sie die Opus-Patch-Liste als Eingangstest nehmen.

## So geht's weiter

Nach Opus-Approval:
1. Volker sagt "los, implementiere Phase 2"
2. Skript-Schritte werden einzeln implementiert mit Tests
3. Reihenfolge: `vault_lib.py` Helpers → Auto-Apply → Doctor-Collect → Doctor-Classify → Digest → Apply-Approved → Apply-Revert
4. Jeder Skript vor dem nächsten: `_self_test()` muss grün sein
