# scripts/

Hier entsteht die Python-Implementation der Vault-Automation.

## Status: Phase 2 angefangen

`vault_lib.py` ist begonnen — erste Scheibe, 13 Tests grün. Volker hat am 2026-07-26 „fang an" gesagt; das **Opus-Approval für Konzept v4.1 und Plan v5 steht weiter aus**. Gebaut wird deshalb bewusst nur die Lib: Sie fasst die Vault nicht an, und ein Review-Befund ist hier am billigsten zu korrigieren.

Die vier Design-Entscheidungen E1–E4 sind getroffen und in Konzept v4.1, Plan v5 und den Skeletons umgesetzt — Begründungen in `docs/reviews/offene-entscheidungen.md`.

## Stand pro Datei

| Datei | Phase | Zweck | Stand |
|---|---|---|---|
| `vault_lib.py` | Phase 2 | 26 Funktionen, gemeinsam genutzt | **angefangen** (Fundament, s.u.) |
| `vault_add_touched_helper.py` | Phase 3.1 | manueller Einmal-Lauf, setzt `touched` aus `stand` | offen |
| `vault_auto_apply.py` | Phase 3.2 | So 03:30, Klasse-A-Fixes + Foreign-Edit-Isolation | offen |
| `vault_doctor_collect.py` | Phase 3.3 | So 04:00, deterministische Fakten-Sammlung | offen |
| `vault_doctor_classify.py` | Phase 3.4 | So 04:15, LLM-Klassifizierung | offen |
| `vault_sunday_digest.py` | Phase 3.5 | So 08:00, konsolidierter TG-Digest | offen |
| `vault_apply_approved.py` | Phase 3.6 | on-request, Approvals anwenden | offen |
| `vault_apply_revert.py` | Phase 3.7 | on-request, Auto-Apply-Commits rückgängig | offen |
| `skeleton.py` | — | Stub, zeigt die Form eines typischen Skripts | da |

### `vault_lib.py` — was fertig ist

Konstanten (§5/§6-Listen, Pfade, Exclusions) · Zeit-Primitive `now_dt`/`now_iso`/`parse_iso`/`hours_since` · `rel()` und `is_excluded()` · atomare Writes `_atomic_write_text`/`_atomic_write_json`/`write_file_safe` plus `load_json` · Frontmatter-I/O `split_frontmatter`/`parse_frontmatter`/`set_frontmatter_field` · `compute_content_hash` mit `extract_wikilinks`.

### `vault_lib.py` — was noch fehlt

`_acquire_vault_lock`/`with_vault_lock` · `get_dirty_tree` · `refresh_content_hashes`/`load_content_hashes`/`save_content_hashes` · `resolve_stand_backfill` · `make_item_id`/`load_item_decisions`/`save_item_decisions`/`increment_pushed_weeks`/`mark_erledigt` · `_atomic_write_yaml_block` · `audit`/`stats_diff`/`save_stats_snapshot`/`check_policy_drift` · die drei `find_*_candidates`.

Nächste Scheibe: Lockfile + `get_dirty_tree`, weil beides ohne Vault-Inhalte testbar ist und Auto-Apply darauf aufsetzt.

## Tests

```bash
python3 scripts/vault_lib.py test
```

Läuft alle `_test_*` und gibt Exit 0 zurück, wenn alles grün ist. Kein `pytest` nötig — das ist die in Plan v5 festgelegte Konvention. Die Tests legen sich eine Fixture-Vault im Temp-Verzeichnis an und räumen sie wieder ab; die echte Vault wird nie angefasst.

## Abweichungen von der Spezifikation

Nach der Repo-Regel („Patches am Konzept, bevor sich das Skript ändert") stehen sie hier, statt still im Code zu landen. Beide gehören in ein Plan v5.1, falls Opus sie mitträgt.

**1. `VAULT` ist über `VAULT_AUTO_ROOT` überschreibbar.**
Plan v5 verdrahtet `Path.home()/".hermes"/"vault"`. Damit ist keine einzige Funktion testbar, ohne auf die echte Vault zu zeigen. Der Default bleibt exakt der dokumentierte Pfad; gesetzt wird die Variable nur von den Tests.

**2. Frontmatter wird chirurgisch geändert, nicht neu serialisiert.**
Ein Round-Trip über `yaml.safe_load` + `yaml.dump` formatiert das komplette Frontmatter um — Quoting, Listen-Stil, Umbrüche. Der erste Auto-Apply-Lauf würde damit *jede* Notiz anfassen statt nur der kaputten: ein Diff über die ganze Vault, während Klasse A laut Konzept §3 „still" sein soll. `set_frontmatter_field()` ersetzt deshalb nur die betroffene Zeile; alle anderen bleiben byte-identisch. Ein Test sichert das ab.

Als Nebenwirkung entfällt das in den Skeletons vorgesehene `render_fm()` — es wird nicht gebraucht, wenn nie das ganze Frontmatter neu geschrieben wird. `vault_add_touched_helper` benutzt statt `render_fm(fm) + body` dann `set_frontmatter_field(path, "touched", …)`.

## Befund für das Opus-Review

**Der Testfall „Wikilinks umsortieren → gleicher Hash" aus Plan v5 ist nicht erfüllbar.**

Konzept §6 nennt als Hash-Eingang sowohl den *kompletten Body* als auch die *sortierten Wikilink-Targets*. Wenn der Body verbatim eingeht, ist das Umsortieren von Links im Fliesstext eine Body-Änderung — der Hash ändert sich zwangsläufig. Die sortierte Link-Liste macht nur ihre eigene Komponente reihenfolgeunabhängig und trägt damit nichts bei, was der Body nicht schon abdeckt.

Nachgemessen: zwei Notizen, die sich nur in der Reihenfolge zweier Wikilinks unterscheiden, ergeben verschiedene Hashes.

Die Implementation folgt der Spezifikation (Body verbatim **und** sortierte Links). Der Testfall ist entsprechend als `_test_extract_wikilinks` plus `_test_content_hash_tags_reihenfolge_egal` umgesetzt — Tags sind reihenfolgeunabhängig, weil sie aus dem Frontmatter kommen und normalisiert werden. Für Wikilinks wäre Reihenfolgeunabhängigkeit nur zu haben, wenn der Body normalisiert statt verbatim gehasht würde. Das ist eine Konzept-Entscheidung, keine Implementierungsfrage.

## Ablage-Ort in der Realität

Entwickelt und getestet wird **hier**; ausgeführt wird auf Volkers VPS:

- `~/.hermes/scripts/vault_lib.py`
- `~/.hermes/scripts/vault_*.py`

Das Repo ist damit die Quelle, `~/.hermes/scripts/` das Laufzeit-Ziel — Kopieren übernimmt Volker. Bis v4.1 stand hier, das Verzeichnis bleibe leer und der Code entstehe ausschliesslich in der Hermes-Umgebung; das galt, solange nichts implementiert war.

**MERGE-Hinweis:** Volkers bestehende `vault_lib.py` lag beim Schreiben nicht vor. `scripts/vault_lib.py` ist deshalb eigenständig. Jede Stelle, die beim Zusammenführen abzugleichen ist — allen voran `ALLOWED_STATUS` und `ALLOWED_TOPIC` —, trägt im Code einen `# MERGE:`-Kommentar.

## Was hier bewusst NICHT landet

- **Konfiguration** wie Cron-Schedules — die gehören in die `cronjob`-Verwaltung von Hermes
- **Tests gegen die Live-Vault** — Tests laufen gegen Mock-Daten im Temp-Verzeichnis, nie gegen `~/.hermes/vault/notes/`
- **Vault-Inhalte** — gehören nicht in ein öffentliches Repo

## Wer darf mit-editieren

Aktuell nur Trigiton-Nexus (Volker). Wenn weitere LLMs mitarbeiten, MÜSSEN sie `docs/plan/v5.md` und `docs/reviews/offene-entscheidungen.md` als Eingangstest nehmen.

## So geht's weiter

1. Restliche `vault_lib.py`-Scheiben, jede mit eigenem grünen Testlauf
2. Dann die Skripte in dieser Reihenfolge: Touched-Helper → Auto-Apply → Doctor-Collect → Doctor-Classify → Digest → Apply-Approved → Apply-Revert
3. Jedes Skript vor dem nächsten: Tests grün (Iron Law aus Plan v5)
4. Erst danach Phase 1 (Git-Init der Vault) und Phase 4 (Crons) — beides passiert auf der VPS, nicht hier
