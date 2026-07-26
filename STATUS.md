# STATUS — vault-auto

**Stand:** 2026-07-26

## Was läuft

- **Konzept v4** ist Opus-stable (externer Review abgeschlossen).
- **Plan v5** ist erstellt: Plan v4 mit der vollständig eingearbeiteten Opus-Patch-Liste v4→v5. v1–v4 sind eingefroren.
- **Code-Skeletons** in `docs/skeletons/skeletons-v5.md` zeigen die Architektur der 7 Skripte.
- 4 alte Vault-Crons laufen weiter wie bisher (kein Live-Eingriff).
- GitHub-Repo ist live: https://github.com/Trigiton-Nexus/vault-auto

## Was wartet

- **Plan v5** ist Opus zur Review vorzulegen. Solange er nicht freigegeben ist, wird **nicht** implementiert.
- **Vier offene Entscheidungen** (`docs/reviews/offene-entscheidungen.md`) — E1 bis E4. Sie sind keine Patch-Fragen, sondern Policy, und jede blockiert einen konkreten Schritt der Test-Sequenz.
- **Vault-Init** (Schritt A–B aus `docs/plan/v5.md`) — startet nach Opus-Approval und nach der Entscheidung zu E4.

## Was blockiert ist

| Block | Wartet auf | Geschätzter Aufwand nach Freigabe |
|---|---|---|
| Kein Git-Init der Vault | E4 + Opus-Approval + Volkers „los" | 15 min Phase 1 |
| Kein Code in `scripts/` | Opus-Approval + Volkers „los" | 300 min für Phase 2 (24 Helper-Funktionen in `vault_lib.py`) |
| `vault_doctor_collect.py` | E1 (wer besitzt den Content-Hash-Cache) | 60 min Phase 3.3 |
| `vault_sunday_digest.py` | E3 (ein Timer oder zwei) | 75 min Phase 3.5 |
| `vault_apply_approved.py` | E2 (Datenvertrag Digest → Approval) | 60 min Phase 3.6 |
| Keine Crons registriert | Nach Skripten-Tests grün | 30 min Phase 4 |
| Kein Go-Live der 5 Crons | Nach 2 Wochen Validierung | Laufzeit-abhängig |

Die Zeitschätzungen stammen aus der Test-Sequenz in `docs/plan/v5.md` und gelten nur für die dort deklarierten 24 Funktionen — die Skript-Bodies benutzen weitere, noch nicht spezifizierte Symbole (siehe `skeletons-v5.md`, Abschnitt „Noch zu spezifizieren").

## Was bewusst NICHT im Repo ist

- **Volkers Vault-Inhalte** (`~/.hermes/vault/notes/`) — gehören nicht in ein öffentliches Git-Repo. Wer das Repo reviewt, sieht nur die Management-Dokumente.
- **Echte Skript-Implementation** — kommt NACH Opus-Approval und NACH Volkers explizitem Go.
- **Opus-Review-Texte im Original** — nur Zusammenfassungen in `docs/reviews/`. Originale in der privaten Telegram-Konversation.

## So geht's weiter

1. E1–E4 entscheiden (`docs/reviews/offene-entscheidungen.md`), E4 zuerst — es blockiert Phase 1
2. Plan v5 an Opus, Review-Ergebnis abwarten
3. Bei Approval → Schritt A (Backup + Binaries auslagern) gemäss `docs/plan/v5.md`
4. Wenn Schritt C (Phase 2 Helper, `vault_lib.py`) grün ist, dann Schritt E (Phase 3.2, `vault_auto_apply.py`)
5. Erst nach allen 7 Skripten Crons registrieren
6. 2-Wochen-Parallel-Betrieb mit den 4 alten Crons, dann alte Crons permanent pausieren
