# Skeletons-Status

Welche Skeletons-Version ist kanonisch und wie sie sich unterscheiden.

## Versionen

| Datei | Stand | Status |
|---|---|---|
| `skeletons-v4.md` | Direkt aus Plan v4, ohne Opus-Patches | Eingefroren, archivalisch |
| `skeletons-v4-patched.md` | Mit allen Opus-v4-Review-Fixes eingearbeitet | Eingefroren, archivalisch |
| `skeletons-v5.md` | v4-patched + behobene Bugs im Skeleton-Code selbst | **KANONISCH für Implementation** |

## Was v4-patched gegenüber v4 änderte

Alle 5 Opus-v4-Blocker und die 9 Detail-Punkte aus der Opus-Patch-Liste:

- Pfad-Konvention festgelegt (alles relativ zu VAULT)
- Reihenfolge der Operationen korrigiert (add-vor-check, push-vor-save)
- `_atomic_write_yaml_block` für Decisions hinzugefügt
- 5 Reihenfolge-Tests dokumentiert (Opus-Forderung N2/N3)
- Decisions-Datei als eigener Lock-File-aware Akteur
- Docstring auf `git_log_since_with_prefix` zeigt native git order

## Was v5 gegenüber v4-patched ändert

v4-patched hatte die Architektur korrekt, aber drei Bugs im Skeleton-Code selbst:

- `vault_add_touched_helper.main()`: `body` war nie gebunden (NameError); `fm["stand"]` warf KeyError genau bei Notizen ohne Pflichtfelder, also der Zielgruppe dieses Skripts; `glob("**/*.md")` lief ohne `EXCLUDED_TOP_LEVEL` und hätte die Decisions-Datei umgeschrieben
- `vault_auto_apply.main()`: die Schleifenvariable `rel` überschattete den kanonischen `rel()`-Helper aus N1
- `get_dirty_tree()`: die Exclusion-Liste stand nur im Docstring, jetzt als `EXCLUDED_DIRTY_PREFIXES` ausgeschrieben

Dazu neu: ein Abschnitt „Noch zu spezifizieren" mit den ~22 Symbolen, die die Skript-Bodies benutzen, für die aber nirgends eine Signatur existiert. Die 300-min-Schätzung für Phase 2 deckt nur die 24 deklarierten Funktionen ab.

## Was bei Implementation genutzt wird

Wer ein Skript implementiert, **muss** die Signaturen aus `skeletons-v5.md` übernehmen. Abweichungen sind ein Review-Punkt.

## Wie weiter

1. Skeletons bleiben als `*.md` im Repo (kein `.py`-Format, weil sie nur Signaturen + Docstrings sind)
2. Bei Implementation entstehen echte `vault_*.py`-Dateien in `~/.hermes/scripts/` (nicht im Repo, siehe `scripts/README.md`)
3. Das Repo bleibt die Spezifikation, nicht die Implementation
4. Offene Design-Fragen, die die Skeletons berühren (E1, E2): `docs/reviews/offene-entscheidungen.md`
