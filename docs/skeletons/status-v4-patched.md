# Skeletons-Status

Welche Skeletons-Version ist kanonisch und wie sie sich unterscheiden.

## Zwei Versionen

| Datei | Stand | Status |
|---|---|---|
| `skeletons-v4.md` | Direkt aus Plan v4, ohne Opus-Patches | Eingefroren, archivalisch |
| `skeletons-v4-patched.md` | Mit allen Opus-v4-Review-Fixes eingearbeitet | **KANONISCH für Implementation** |

## Was ist in der Patched-Version anders?

Die Patches beinhalten alle 5 Opus-v4-Blocker und die 9 Detail-Punkte aus der Opus-Patch-Liste. Konkret:

- Pfad-Konvention festgelegt (alles relativ zu VAULT)
- Reihenfolge der Operationen korrigiert (add-vor-check, push-vor-save)
- `_atomic_write_yaml_block` für Decisions hinzugefügt
- 5 Reihenfolge-Tests dokumentiert (Opus-Forderung N2/N3)
- Decisions-Datei als eigener Lock-File-aware Akteur
- Sample-Doc-String auf `git_log_since_with_prefix` zeigt native git order

## Was bei Implementation genutzt wird

Wer ein Skript implementiert, **muss** die Signaturen aus `skeletons-v4-patched.md` übernehmen. Abweichungen sind ein Review-Punkt.

## Wie weiter

1. Skeletons bleiben als `*.md` im Repo (kein `.py`-Format, weil sie nur Signaturen + Docstrings sind)
2. Bei Implementation entstehen echte `vault_*.py`-Dateien in `~/.hermes/scripts/` (nicht im Repo, siehe `scripts/README.md`)
3. Das Repo bleibt die Spezifikation, nicht die Implementation
