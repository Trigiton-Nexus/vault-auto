# Changelog

Semantische Geschichte des Repos. Git-Commits geben die Mechanik, hier steht das **Warum**.

## [2026-07-26] — Plan v5, Skeletons v5, offene Entscheidungen

**Anlass:** Die Opus-Patch-Liste v4→v5 war erstellt, aber nie in den Plan zurückgespielt. Plan v4 trug deshalb weiterhin die Fassungen, die die Liste korrigiert — und das README schickte Leser auf beide Dateien. Genau das Muster, vor dem das README selbst warnt.

- `docs/plan/v5.md` — Plan v4 mit allen neun Punkten der Patch-Liste eingearbeitet. Dazu ein Parser-Bug in `get_dirty_tree()`: das `continue` im Exclusion-Filter übersprang das `i += 2` für Rename-/Copy-Einträge und brachte die NUL-Auswertung aus dem Takt.
- `docs/skeletons/skeletons-v5.md` — v4-patched plus drei Bugs im Skeleton-Code selbst (`body` nie gebunden, `KeyError` bei fehlendem `stand`, `glob()` ohne `EXCLUDED_TOP_LEVEL`) und eine Namenskollision (`rel` überschattete den `rel()`-Helper). Neu: Abschnitt „Noch zu spezifizieren" mit ~22 benutzten, aber nirgends deklarierten Symbolen.
- `docs/reviews/offene-entscheidungen.md` — vier Punkte, die keine Patch-Fragen sind, sondern Policy: Owner des Content-Hash-Caches (E1, macht die Promotion-Regel aktuell wirkungslos), Datenvertrag Digest → Approval (E2), ein oder zwei Approval-Fenster (E3), `stand`-Backfill nach dem Snapshot-Commit (E4). Jeder Punkt mit Optionen, Empfehlung und dem Schritt, den er blockiert.
- `docs/skeletons/status-v4-patched.md` → `status.md`, weil der Dateiname bei jeder neuen Skeletons-Version wieder falsch geworden wäre.
- Zählwerte über README, STATUS, CHANGELOG und `scripts/README.md` angeglichen (7 Skripte, 24 Helper-Funktionen, 14 Test-Cases, 5 Crons, 300 min für Phase 2).
- `scripts/skeleton.py`: `_self_test()` rief `main()` zweimal auf, der `is None`-Zweig war tot.

Konzept v4 wurde **nicht** angefasst — es ist Opus-stable. Seine veralteten Stellen (`vault_doctor.py` steht noch in der Akteur-Allowlist, obwohl durch collect + classify ersetzt) liegen als Errata in `offene-entscheidungen.md` und brauchen ein freigegebenes v4.1.

## [2026-07-26] — Initial commit

- Repo `Trigiton-Nexus/vault-auto` öffentlich angelegt
- Konzept v4 finalisiert (Opus-stable, extern reviewt)
- Plan v4 + Patches-Liste erstellt (Opus-pending)
- Code-Skeletons für 7 Skripte + Helper in `vault_lib.py` dokumentiert
- Design-Prinzipien im README etabliert:
  1. Hermes = Single-Writer
  2. Klasse A (silent) vs. Klasse C (Sonntagsdigest+OK) — kein Klasse B
  3. Decisions versioniert in Vault, Caches in `.runtime/` gitignored
  4. Eine Hash-Stelle pro Item (SHA-256 über Body + semantische FM-Felder)
  5. Akteur-Allowlist statt Zeitfenster
- Lizenz: MIT

## Geplant (nach Opus-Approval von Plan v5 und Entscheidung zu E1–E4)

- `vault_lib.py` Helper-Implementation (24 Helper-Funktionen, 300 min Schätzung)
- `vault_auto_apply.py` Sonntag 03:30 — Klasse-A-Fixes + Foreign-Edit-Isolation
- `vault_doctor_collect.py` Sonntag 04:00 — deterministische Fakten-Sammlung
- `vault_doctor_classify.py` Sonntag 04:15 — LLM-Klassifizierung A-vs-C
- `vault_sunday_digest.py` Sonntag 08:00 — 1 konsolidierter TG-Push
- `vault_apply_approved.py` on-request — Approvals aus Digest anwenden
- `vault_apply_revert.py` on-request — Auto-Apply-Commits rückgängig
- Git-Init der Vault (`~/.hermes/vault` → Git-Repo, Snapshot-Commit)
- Cron-Setup (5 neue Crons, alte 3 pausieren für 2-Wochen-Migration)
