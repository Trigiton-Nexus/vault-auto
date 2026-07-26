# Opus-Reviews in diesem Projekt

Während der Konzept- und Plan-Erstellung wurden externe Reviews von einem zweiten LLM (Claude Opus, Stand 2026-07-26) durchgeführt. Diese Reviews sind nicht öffentlich dokumentiert, aber ihre Auswirkungen sind in den Versionen sichtbar:

## Konzept-Reviews (4 Runden)

| Version | Review-Befunde (zusammengefasst) | Eingearbeitet in |
|---|---|---|
| v1 → v2 | 9 substantielle Bugs gefunden: Git-Hook-Fehler, Zeitfenster-Logik, Taxonomie-Schwelle zu schwach, mtime-Vertrauensbruch, Digest-Coupling-Fehler, fehlende Archive-Pfade | v2 |
| v2 → v3 | 13 Detail-Punkte: Class-B entfernt, Content-Hash-Signatur, Cron-Loop durch Doctor ersetzt, Dirty-Tree-Logik, Status-Taxonomie-Liste | v3 |
| v3 → v4 | 10 Punkte: Code-Listen-Drift, Geltungsbereich-Klärung, Class-A Default-Werte, Pandoc-bezogene Korrekturen | v4 (final) |

## Plan-Reviews (3 Runden)

| Version | Review-Befunde | Eingearbeitet in |
|---|---|---|
| v1 → v2 | 12 Punkte: Atomare Writes, Revert-Konflikt-Handling, Helper-API-Erweiterungen | v2 |
| v2 → v3 | 13 Punkte: Wochen-Zähler-Speicher, Git-Failure-Modes erkannt, Decision-State-Management | v3 |
| v3 → v4 | 16 Punkte (5 Blocker + 11 Details): JSON-Serialisierung, Digest-Read-Only-Bug, Self-Repair-Loop erkannt, get_dirty_tree-Bug, Datums-Arithmetik | v4 + v4-patched |
| v4-Patch-Liste | Opus forderte Patch-Liste statt Volltext, 5 echte Blocker adressiert | siehe `docs/plan/opus-patch-liste-v4-to-v5.md` |

## Stand 2026-07-26

**Konzept v4** ist Opus-stabil.
**Plan v4 + v4-patched** ist Opus-pending (Patch-Liste geschickt, warten auf Approval).

Die Original-Review-Texte sind in diesem Repo nicht enthalten. Wer ein zweites LLM auf dieses Projekt ansetzt, kann entweder:
1. Die Konzepte/Pläne direkt reviewen lassen
2. Die Korrespondenz mit dem ursprünglichen Review-LLM nachfragen (nicht öffentlich verfügbar)
