# Changelog

Semantische Geschichte des Repos. Git-Commits geben die Mechanik, hier steht das **Warum**.

## [2026-07-26] — Initial commit

- Repo `Trigiton-Nexus/vault-auto` öffentlich angelegt
- Konzept v4 finalisiert (Opus-stable, extern reviewt)
- Plan v4 + Patches-Liste erstellt (Opus-pending)
- Code-Skeletons für 5 Skripte + 12 Helper in `vault_lib.py` dokumentiert
- Design-Prinzipien im README etabliert:
  1. Hermes = Single-Writer
  2. Klasse A (silent) vs. Klasse C (Sonntagsdigest+OK) — kein Klasse B
  3. Decisions versioniert in Vault, Caches in `.runtime/` gitignored
  4. Eine Hash-Stelle pro Item (SHA-256 über Body + semantische FM-Felder)
  5. Akteur-Allowlist statt Zeitfenster
- Lizenz: MIT

## Geplant (nach Opus-Patch-Approval)

- `vault_lib.py` Helper-Implementation (12 Helper, 300 min Schätzung)
- `vault_auto_apply.py` Sonntag 03:30 — Klasse-A-Fixes + Foreign-Edit-Isolation
- `vault_doctor_collect.py` Sonntag 04:00 — deterministische Fakten-Sammlung
- `vault_doctor_classify.py` Sonntag 04:15 — LLM-Klassifizierung A-vs-C
- `vault_sunday_digest.py` Sonntag 08:00 — 1 konsolidierter TG-Push
- `vault_apply_approved.py` on-request — Approvals aus Digest anwenden
- `vault_apply_revert.py` on-request — Auto-Apply-Commits rückgängig
- Git-Init der Vault (`~/.hermes/vault` → Git-Repo, Snapshot-Commit)
- Cron-Setup (5 neue Crons, alte 3 pausieren für 2-Wochen-Migration)
