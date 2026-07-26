# vault-auto

Self-hosted Obsidian-Markdown Vault mit automatisiertem Qualitäts-Management.

**Stand:** 2026-07-26 — Konzept v4 final, Plan v4 mit Patches (Opus-pending)

## Zweck

Eine peristente Vault (~/.hermes/vault/notes/) ist **Wissensspeicher für alles** —
Gespräche, Projekte, Geräte, Personen, Themen, Recherchen. Sie darf 1000+ Files enthalten.

Ohne aktives Management entstehen Probleme:
- Fehlende Pflichtfelder (`stand`, `touched`, `quelle`, `status`, `topic`)
- Freitext-Status statt erlaubter Token
- Gebrochene Wikilinks
- Orphans (Notizen ohne eingehenden Wikilink)
- Wissens-Notizen die nie zu `konzept` oder `aktiv` promoted werden
- Ephemere Notizen die sich über Jahre aufstauen

Vault-Auto löst das durch:
1. Git-Backend (Versionskontrolle + Revertierbarkeit)
2. 5 Sonntags-Crons (Auto-Apply, Doctor-Collect, Doctor-Classify, Sonntagsdigest)
3. Manuelle Apply-Skripte (für Volkers Approvals via Telegram)
4. Living Taxonomy (Topic-Liste wächst mit ≥5 Files, ≥3 Tagen)

## Was ist in diesem Repo

| Ordner | Inhalt |
|---|---|
| `docs/concept/` | 4 Versionen des Konzepts, v1 → v4 (v4 final) |
| `docs/plan/` | 4 Versionen des Implementierungsplans + Opus-Patch-Liste v4→v5 |
| `docs/skeletons/` | Code-Skelette für die 5 Skripte + 12 Helper in vault_lib.py |
| `docs/reviews/` | Zusammenfassung der externen Opus-Reviews |
| `docs/telegram-correspondence/` | (geplant) Roh-Chat-Verlauf mit Volker zu den jeweiligen Themen |
| `scripts/` | (geplant) Echte Implementation, noch leer |
| `LICENSE` | MIT |
| `.gitignore` | Vault-Eigenheiten |

## Aktuelle Architektur (Kurzfassung)

```
Sonntag 03:30  → vault_auto_apply.py        (Klasse-A-Fixes, Foreign-Edit-Isolation)
Sonntag 04:00  → vault_doctor_collect.py    (Fakten sammeln, deterministisch)
Sonntag 04:15  → vault_doctor_classify.py   (LLM: A-vs-C, Promotion)
Sonntag 08:00  → vault_sunday_digest.py     (1 konsolidierter TG-Push)
Sonntag 08:30  → git bundle backup          (30-Tage-Rotation)

on-request   → vault_apply_approved.py    (Items aus Digest anwenden)
on-request   → vault_apply_revert.py      (Auto-Apply-Commits rückgängig)
```

**Hintergrund:** [docs/concept/v4.md](docs/concept/v4.md) (kanonisch, Opus-stable)
**Implementation:** [docs/plan/v4.md](docs/plan/v4.md) + [docs/plan/opus-patch-liste-v4-to-v5.md](docs/plan/opus-patch-liste-v4-to-v5.md)

## Design-Prinzipien

1. **Hermes = Single-Writer** — Volker schreibt nie direkt in die Vault, sondern über `vault-add-note.py` (per Telegram-Trigger). Manu-Edits werden via `git status --porcelain` als Fremd-Edits erkannt.
2. **Klasse A vs. Klasse C** — Klasse A wird still gefixt (z.B. fehlende Pflichtfelder), Klasse C fragt Sonntags um Volkers Approval (z.B. semantischer Status). Keine Klasse B (Diff+Approval-Pattern absichtlich nicht vorhanden).
3. **Decisions versioniert, Caches gitignored** — Item-State (offen/wontfix/erledigt) lebt in `notes/_meta/vault-automation-decisions.md` (Git), Hash-Caches in `.runtime/` (gitignored). Rekonstruierbarkeit via `git log -p -- <file>`.
4. **Eine Hash-Stelle pro Item** — SHA-256 über Body + semantische FM-Felder, ohne `stand`/`touched`. Promotion-Check basiert auf `first_seen`.
5. **Akteur-Allowlist statt Zeitfenster** — Erlaubte Schreiber sind hart definiert: `vault-add-note.py`, `vault_auto_apply.py`, `vault_doctor.py` (nur `.runtime/`), `vault_sunday_digest.py` (read-only), `vault_apply_approved.py`, `vault_apply_revert.py`.

## Was andere LLMs wissen sollten

Wenn Du (LLM) dieses Repo reviewst:

1. **Konzept v4 ist Opus-stable.** Konzepte v1–v3 sind archiviert, nur v4 wird weiterentwickelt.
2. **Plan v4 ist Opus-pending.** Die Patch-Liste in `docs/plan/opus-patch-liste-v4-to-v5.md` adressiert die letzten 5 Blocker. Bei Implementation Schritt A–K aus v4 + die Patches.
3. **Skeletons sind kanonisch**, der Plan referenziert sie.
4. **Vault-Layout:** siehe `docs/concept/v4.md` §1 für die 12 Direktories und Topic-Taxonomie.

## Lizenz

MIT — siehe `LICENSE`.
