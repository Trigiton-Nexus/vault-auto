# STATUS — vault-auto

**Stand:** 2026-07-26

## Was läuft

- **Konzept v4.1** ist der Kanon: v4 (Opus-stable) plus die Entscheidungen E1–E4 und fünf Errata. v1–v4 sind eingefroren.
- **Plan v5** ist erstellt: Plan v4 mit der vollständig eingearbeiteten Opus-Patch-Liste v4→v5 und den vier Entscheidungen.
- **Code-Skeletons** in `docs/skeletons/skeletons-v5.md` zeigen die Architektur der 7 Skripte.
- **E1–E4 sind entschieden** (2026-07-26, Volker). Begründungen in `docs/reviews/offene-entscheidungen.md`.
- 4 alte Vault-Crons laufen weiter wie bisher (kein Live-Eingriff).
- GitHub-Repo ist live: https://github.com/Trigiton-Nexus/vault-auto

## Was wartet

- **Plan v5 + Konzept v4.1** sind Opus zur Review vorzulegen. Solange nicht freigegeben, wird **nicht** implementiert.
- **Vault-Notiz nachziehen:** `Themen/vault-management-final-2026-v4.md` in der Vault trägt noch den v4-Stand. Sync läuft nach `docs/integration-notes.md` (Repo zuerst, dann Vault) und passiert ausserhalb dieses Repos.
- **Vault-Init** (Schritt A–B aus `docs/plan/v5.md`) — startet nach Opus-Approval und Volkers „los".

## Was blockiert ist

| Block | Wartet auf | Geschätzter Aufwand nach Freigabe |
|---|---|---|
| Kein Git-Init der Vault | Opus-Approval + Volkers „los" | 15 min Phase 1 |
| Kein Code in `scripts/` | Opus-Approval + Volkers „los" | 300 min für Phase 2 (26 Funktionen in `vault_lib.py`) |
| Keine Crons registriert | Nach Skripten-Tests grün | 30 min Phase 4 |
| Kein Go-Live der 5 Crons | Nach 2 Wochen Validierung | Laufzeit-abhängig |

**Keine Design-Blocker mehr.** Die vier Punkte, die vorher hier standen, sind entschieden und in Konzept v4.1, Plan v5 und den Skeletons umgesetzt.

Die Zeitschätzungen stammen aus der Test-Sequenz in `docs/plan/v5.md` und gelten nur für die dort deklarierten 26 Funktionen — die Skript-Bodies benutzen weitere, noch nicht spezifizierte Symbole (siehe `skeletons-v5.md`, Abschnitt „Noch zu spezifizieren").

## Was bewusst NICHT im Repo ist

- **Volkers Vault-Inhalte** (`~/.hermes/vault/notes/`) — gehören nicht in ein öffentliches Git-Repo. Wer das Repo reviewt, sieht nur die Management-Dokumente.
- **Echte Skript-Implementation** — kommt NACH Opus-Approval und NACH Volkers explizitem Go.
- **Opus-Review-Texte im Original** — nur Zusammenfassungen in `docs/reviews/`. Originale in der privaten Telegram-Konversation.

## So geht's weiter

1. Konzept v4.1 + Plan v5 an Opus, Review-Ergebnis abwarten
2. Bei Approval → Schritt A (Backup + Binaries auslagern) gemäss `docs/plan/v5.md`
3. Phase 1: Git-Init, dabei `SNAPSHOT_COMMIT` in `vault_lib.py` eintragen (E4 braucht sie)
4. Wenn Schritt C (Phase 2 Helper, `vault_lib.py`) grün ist, dann Schritt E (Phase 3.2, `vault_auto_apply.py`)
5. Erst nach allen 7 Skripten Crons registrieren
6. 2-Wochen-Parallel-Betrieb mit den 4 alten Crons, dann alte Crons permanent pausieren
7. Vault-Notiz auf v4.1 nachziehen (gehört zum Sync-Ablauf, nicht zur Implementation)
