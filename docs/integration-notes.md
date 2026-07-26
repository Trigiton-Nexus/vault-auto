# Integration: Vault ↔ Repo

Volkers Obsidian-Markdown-Vault lebt in **`~/.hermes/vault/notes/`** auf seiner VPS. Dieses GitHub-Repo enthält die **Management-Dokumentation** für die Vault-Automation, aber **nicht** die Vault-Inhalte selbst.

## Wer ist was

| Komponente | Wo | Source-of-Truth für |
|---|---|---|
| Vault-Inhalte (Notizen) | `~/.hermes/vault/notes/` (VPS, lokal) | Volkers Wissen, Projekte, Recherche |
| Vault-Management-Notiz | `~/.hermes/vault/notes/Themen/vault-management-final-2026-v4.md` | Policy-Stand im Vault |
| Vault-Automation-Repo | `Trigiton-Nexus/vault-auto` (dieses Repo) | Code-Skeletons, Pläne, Konzepte, Reviews |

## Wie die beiden SoTs zusammenpassen

```
         +---------------------------------+
         |  Vault auf VPS                   |
         |  ~/.hermes/vault/notes/         |
         |                                  |
         |  Themen/vault-management-       |
         |  final-2026-v4.md  ←──┐         |
         |                       │         |
         +-----------------------|---------+
                                 │ synchronisiert
         +-----------------------|---------+
         |                       │         |
         |  GitHub-Repo          ↓         |
         |  Trigiton-Nexus/                 |
         |  vault-auto                       |
         |                                  |
         |  docs/concept/v4.md  ──→  KANON |
         |  docs/plan/v5.md                 |
         |  docs/skeletons/                 |
         +---------------------------------+
```

## Welches SoT wann konsultieren

| Frage | Quelle |
|---|---|
| "Welche Status-Werte sind erlaubt?" | `docs/concept/v4.md` §6 (Repo, versioniert) |
| "Wie sieht die actuelle Topic-Liste aus?" | `vault_lib.py:ALLOWED_TOPIC` (Code, lebendig) — das Konzept dokumentiert die Policy, der Code hat die aktuelle Liste |
| "Was sagt das Vault-Management-Doc von gestern?" | Vault-Notiz (Single-Source für Volker im Vault) |
| "Wie sieht die Implementations-Reihenfolge aus?" | `docs/plan/v5.md` (Repo) — die Patch-Liste ist dort eingearbeitet |
| "Was ist noch nicht entschieden?" | `docs/reviews/offene-entscheidungen.md` (Repo) |
| "Welche Regeln hat die Vault?" | Beide konsultieren, Repo ist versioniert und reviewt, Vault-Notiz ist lokal eingebettet |

## Update-Sync zwischen den SoTs

Wenn ein neuer Konzept-Status (z.B. neue Topic-Aufnahme) beschlossen wird:

1. Opus-Review / Volker-Approval
2. **Zuerst Repo-Update** (PR mit neuem File-Version oder Direkt-Commit auf `main`)
3. Dann Vault-Notiz synchronisieren (Stand-Datum in Frontmatter bumpen, Body anpassen)
4. Commit in Vault (`vault-auto`-Änderungen am Vault-Konzept-Doc werden dort als Git-Commits im Vault-Git-Repo sichtbar)

## Wenn die beiden SoTs divergieren

Falls Vault-Notiz und Repo-Doku unterschiedliche Policies haben:

1. **Repo gewinnt** (Opus-stable, versioniert, reviewt)
2. Volker kriegt einen Hinweis im nächsten Sonntagsdigest ("📋 Policy-Drift in Vault-Notiz")
3. Vault-Notiz wird vom Auto-Apply in `Themen/` mit der Repo-Version synchronisiert (Klasse-A-Fix)

## Wichtige Einschränkungen

- **Vault ist nicht public.** Niemals `cp -a ~/.hermes/vault/*` in ein Git-Repo.
- **Vault-Binaries** (Bilder, grosse JSONs) sind in `~/.hermes/vault-attic/` ausgelagert. Im Vault verbleiben nur Verweise via `attachment: vault-attic/...` Frontmatter-Feld.
- **Vault-Inhalte sind nicht versioniert im Sinne von "Branch-Switch macht revert".** Vault-Git-Init wird im Plan v4 Phase 1 angelegt — Auto-Apply-Commits mit Sub-Sekunden-Granularität.

## So geht's weiter

Bei Implementation läuft die Vault-Automation **als Git-Cron** im Vault-Repo, nicht in diesem Repo. Dieses Repo bleibt als **Spezifikation und Diskussions-Basis** für alle LLMs, die mit der Vault-Automation zu tun haben.
