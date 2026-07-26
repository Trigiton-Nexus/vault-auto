# STATUS — vault-auto

**Stand:** 2026-07-26

## Was läuft

- **Konzept v4** ist Opus-stable (externer Review abgeschlossen).
- **Code-Skeletons** in `docs/skeletons/skeletons-v4-patched.md` zeigen die Architektur der 5 Skripte.
- 4 alte Vault-Crons laufen weiter wie bisher (kein Live-Eingriff).
- GitHub-Repo ist live: https://github.com/Trigiton-Nexus/vault-auto

## Was wartet

- **Plan v4 + Opus-Patch-Liste v4→v5** ist extern Opus zur Review geschickt. Solange die Liste nicht freigegeben ist, wird **nicht** implementiert.
- **Vault-Init** (Schritt A–B aus `docs/plan/v4.md`) — startet NACH Opus-Approval.

## Was blockiert ist

| Block | Wartet auf | Geschätzter Aufwand nach Freigabe |
|---|---|---|
| Kein Code in `scripts/` | Opus-Approval + Volkers "los" | 45 min für Phase 2 (vault_lib.py Helper) |
| Kein Git-Init der Vault | Opus-Approval + Volkers "los" | 15 min Phase 1 |
| Keine Crons registriert | Nach Skripten-Tests grün | 30 min Phase 4 |
| Kein Go-Live der 5 Crons | Nach 2 Wochen Validierung | Laufzeit-abhängig |

## Was bewusst NICHT im Repo ist

- **Volkers Vault-Inhalte** (`~/.hermes/vault/notes/`) — gehören nicht in ein öffentliches Git-Repo. Wer das Repo reviewt, sieht nur die Management-Dokumente.
- **Echte Skript-Implementation** — kommt NACH Opus-Approval und NACH Volkers explizitem Go.
- **Opus-Review-Texte im Original** — nur Zusammenfassungen in `docs/reviews/`. Originale in der privaten Telegram-Konversation.

## So geht's weiter

1. Opus-Review-Ergebnis abwarten (Opus-Patch-Liste v4→v5)
2. Bei Approval → Schritt A (Backup + Binaries auslagern) gemäss `docs/plan/v4.md`
3. Wenn Skript C (Phase 2 Helper, vault_lib.py) grün ist, dann Schritt E (Phase 3.2, `vault_auto_apply.py`)
4. Erst nach allen 7 Skripten Crons registrieren
5. 2-Wochen-Parallel-Betrieb mit den 4 alten Crons, dann alte Crons permanent pausieren
