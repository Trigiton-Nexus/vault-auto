# Opus-Reviews in diesem Projekt

Während der Konzept- und Plan-Erstellung wurden externe Reviews von einem zweiten LLM (Claude Opus, Stand 2026-07-26) durchgeführt. Diese Reviews sind nicht öffentlich dokumentiert, aber ihre Auswirkungen sind in den Versionen sichtbar:

## Konzept-Reviews (4 Runden)

| Version | Review-Befunde (zusammengefasst) | Eingearbeitet in |
|---|---|---|
| v1 → v2 | 9 substantielle Bugs gefunden: Git-Hook-Fehler, Zeitfenster-Logik, Taxonomie-Schwelle zu schwach, mtime-Vertrauensbruch, Digest-Coupling-Fehler, fehlende Archive-Pfade | v2 |
| v2 → v3 | 13 Detail-Punkte: Class-B entfernt, Content-Hash-Signatur, Cron-Loop durch Doctor ersetzt, Dirty-Tree-Logik, Status-Taxonomie-Liste | v3 |
| v3 → v4 | 10 Punkte: Code-Listen-Drift, Geltungsbereich-Klärung, Class-A Default-Werte, Pandoc-bezogene Korrekturen | v4 (Opus-stable) |
| v4 → v4.1 | Kein Opus-Review, sondern Volkers Entscheidungen E1–E4 plus fünf Errata, die v4 an anderer Stelle selbst schon überholt hatte | v4.1 (Kanon) |

## Plan-Reviews (3 Runden)

| Version | Review-Befunde | Eingearbeitet in |
|---|---|---|
| v1 → v2 | 12 Punkte: Atomare Writes, Revert-Konflikt-Handling, Helper-API-Erweiterungen | v2 |
| v2 → v3 | 13 Punkte: Wochen-Zähler-Speicher, Git-Failure-Modes erkannt, Decision-State-Management | v3 |
| v3 → v4 | 16 Punkte (5 Blocker + 11 Details): JSON-Serialisierung, Digest-Read-Only-Bug, Self-Repair-Loop erkannt, get_dirty_tree-Bug, Datums-Arithmetik | v4 + v4-patched |
| v4-Patch-Liste | Opus forderte Patch-Liste statt Volltext, 5 echte Blocker adressiert | `docs/plan/opus-patch-liste-v4-to-v5.md` |
| v4 → v5 | Patch-Liste in den Plan zurückgespielt, Parser-Desync in `get_dirty_tree()` behoben, Zählwerte vereinheitlicht | `docs/plan/v5.md` |

## Dateien hier

| Datei | Inhalt |
|---|---|
| `concept-reviews.md` | Befunde pro Konzept-Runde, mit ✅/⚠ was übernommen wurde |
| `plan-reviews.md` | dasselbe für die Pläne, inklusive v5 |
| `offene-entscheidungen.md` | E1 bis E4 — Policy statt Patches, entschieden am 2026-07-26. Bleibt als Begründungs-Spur stehen |

## Stand 2026-07-26

**Konzept v4.1** ist Kanon (v4 bleibt Opus-stable und eingefroren).
**Plan v5** ist Opus-pending — Patch-Liste und Entscheidungen sind eingearbeitet, das Approval steht aus.
**E1–E4** sind entschieden. Keine Design-Blocker mehr.

Die Original-Review-Texte sind in diesem Repo nicht enthalten. Wer ein zweites LLM auf dieses Projekt ansetzt, kann entweder:
1. Die Konzepte/Pläne direkt reviewen lassen
2. Die Korrespondenz mit dem ursprünglichen Review-LLM nachfragen (nicht öffentlich verfügbar)
