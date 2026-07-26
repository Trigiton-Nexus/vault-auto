# vault-auto

Self-hosted Obsidian-Markdown Vault mit automatisiertem Qualitäts-Management.

**Stand:** 2026-07-26 — Konzept v4.1 (Kanon), Plan v5 mit Patch-Liste und Entscheidungen E1–E4 (Opus-pending)

## Schnell-Start für andere LLMs

Lies in dieser Reihenfolge:
1. `STATUS.md` — was läuft, was wartet, was blockiert
2. `docs/integration-notes.md` — wie Vault ↔ Repo zusammenhängen
3. `docs/concept/v4.1.md` — die kanonische Policy (v4 ist eingefroren)
4. `docs/plan/v5.md` — die Implementations-Reihenfolge (v1–v4 sind eingefroren)
5. `docs/skeletons/skeletons-v5.md` — die Code-Architektur (kanonische Skeletons)
6. `docs/reviews/offene-entscheidungen.md` — warum E1–E4 so entschieden wurden
7. `docs/reviews/concept-reviews.md` + `plan-reviews.md` — was Opus gefunden hat

Wenn Du Code ändern willst: Implementierung kommt NACH Opus-Patch-Freigabe und NACH Volkers "los". Skripte landen in `~/.hermes/scripts/` auf Volkers VPS, nicht in diesem Repo.

## Zweck

Eine persistente Vault (`~/.hermes/vault/notes/`) ist **Wissensspeicher für alles** —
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
2. 5 Sonntags-Crons (Auto-Apply, Doctor-Collect, Doctor-Classify, Sonntagsdigest, Git-Bundle)
3. Manuelle Apply-Skripte (für Volkers Approvals via Telegram)
4. Living Taxonomy (Topic-Liste wächst mit ≥5 Files, ≥3 Tagen)

Insgesamt 7 Skripte: 4 als Cron, 2 on-request, 1 manueller Einmal-Lauf. Dazu die
gemeinsame `vault_lib.py` mit 26 Funktionen.

## Verzeichnisstruktur

```
vault-auto/
├── README.md                          (dieses File)
├── STATUS.md                          (was läuft, was wartet)
├── CHANGELOG.md                       (semantische Repo-Geschichte)
├── LICENSE                            (MIT)
├── .gitignore
├── docs/
│   ├── concept/                       (5 Konzept-Versionen, v4.1 = Kanon)
│   ├── plan/                          (5 Plan-Versionen + Patch-Liste, v5 = aktuell)
│   ├── skeletons/                     (Code-Skelette + Status-Notiz, v5 = kanonisch)
│   ├── reviews/                       (Opus-Review-Zusammenfassungen + offene Entscheidungen)
│   └── integration-notes.md           (Vault ↔ Repo SoT)
└── scripts/
    ├── README.md                      (Implementation wartet auf Approval)
    └── skeleton.py                    (Stub-Skript als Vorlage)
```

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

Siehe `docs/concept/v4.1.md` für Details, `docs/plan/v5.md` für Implementations-Reihenfolge.

## Design-Prinzipien

1. **Hermes = Single-Writer** — Volker schreibt nie direkt in die Vault, sondern über `vault-add-note.py` (per Telegram-Trigger). Manuelle Edits werden via `git status --porcelain` als Fremd-Edits erkannt.
2. **Klasse A vs. Klasse C** — Klasse A wird still gefixt (z.B. fehlende Pflichtfelder), Klasse C fragt Sonntags um Volkers Approval (z.B. semantischer Status). Keine Klasse B (Diff+Approval-Pattern absichtlich nicht vorhanden).
3. **Decisions versioniert, Caches gitignored** — Item-State (offen/wontfix/erledigt) lebt in `notes/_meta/vault-automation-decisions.md` (Git), Hash-Caches in `.runtime/` (gitignored). Rekonstruierbarkeit via `git log -p -- <file>`.
4. **Eine Hash-Stelle pro Item** — SHA-256 über Body + semantische FM-Felder, ohne `stand`/`touched`. Promotion-Check basiert auf `first_seen`.
5. **Akteur-Allowlist statt Zeitfenster** — Erlaubte Schreiber sind hart definiert: `vault-add-note.py`, `vault_auto_apply.py`, `vault_doctor_collect.py` und `vault_doctor_classify.py` (nur `.runtime/`), `vault_sunday_digest.py` (schreibt nur die Decisions-Datei), `vault_apply_approved.py`, `vault_apply_revert.py`.
6. **Vorschlag statt Rückfrage** — jedes Klasse-C-Item im Digest trägt einen konkreten Vorschlag aus einer geschlossenen Liste. `approve klasse-c 2,4,7` wendet ihn an, `4=aktiv` überschreibt ihn. Validiert wird immer deterministisch, nie vom LLM.

## Wenn Du nicht-Opus-stable LLM bist

Lies bitte:
- `docs/integration-notes.md` (welche SoT wann)
- `docs/skeletons/status.md` (welche Skeletons-Version)

Schreib keine Volltexte. Wenn Du einen echten Bug oder Lücke findest, schicke eine **Patch-Liste** mit (Datei + Bereich + alt + neu + Begründung). Sonst schleppst Du wie wir Reihenfolge-Bugs neu ein (vier-Iterations-Saga, belegt).

## Lizenz

MIT — siehe `LICENSE`.
