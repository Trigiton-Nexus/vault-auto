# Patch-Liste für Opus v4 → v5

Sir, Opus will keine Volltext-Version, sondern eine Patch-Liste. Hier ist sie, mit Diff-Zusammenfassung pro Stelle, plus die zwei Dateien wo sie reingehört.

**Zwei Dateien aktualisiert:**
1. `/tmp/implementierungsplan-vault-automation-v4.md`
2. `/tmp/code-skeletons.md` (KANONISCH, Opus-Vorgabe)

**Vier neue Test-Cases** in der Test-Tabelle.

---

## Pfad-Konvention (N1, Opus-Bedingung)

**Vorbedingungen im Plan ergänzt:**

```
VAULT = ~/.hermes/vault  (= Git-Repo-Root = Parent von notes/)
EXCLUDED_TOP_LEVEL = {"notes/_meta", "notes/_archive", "notes/.ruff_cache"}
DECISIONS_FILE = "notes/_meta/vault-automation-decisions.md"

Hilfsfunktion in vault_lib.py:
  def rel(p: Path | str) -> str: return str(p).removeprefix(str(VAULT)+"/")
```

**Skeleton-Header** hat oben einen `KANONISCHE PUNKTE`-Block mit allen Opus-Fixes.

**`get_dirty_tree()`:** Filter ist jetzt gegen `notes/_meta/...` (mit Präfix), `.runtime/`, `notes/_archive/`, `notes/.ruff_cache/`. `set("MADRCU")` (U für Merge-Konflikt). Filter NACH i_advance-Berechnung.

---

## N2 — `git_commit_decisions_file` Reihenfolge

**Plan (Skript 5):** komplett umgeschrieben mit `← KANONISCH (Opus N2 Fix)` Marker.

```python
def git_commit_decisions_file() -> None:
    rel_path = "notes/_meta/vault-automation-decisions.md"
    subprocess.run(["git", "add", rel_path], check=True, cwd=VAULT)
    result = subprocess.run(["git", "diff", "--cached", "--quiet"],
                           cwd=VAULT, capture_output=True)
    if result.returncode == 0:
        subprocess.run(["git", "reset", "HEAD", rel_path], cwd=VAULT)
        return
    subprocess.run(["git", "commit", "-m", f"digest {now_dt():%Y-%m-%d} (decisions update)"],
                   check=True, cwd=VAULT)
```

Reihenfolge: `add` → `diff --cached --quiet` → `commit`/`reset+return`. Doppel-quiet-Typo ist weg.

---

## N3 — Digest-Wochen-Zähler nach Push

**Plan (Skript 5):** Komplett umgeschrieben. Reihenfolge:

```python
decisions = load_item_decisions()
for item in items_for_render:
    if decisions[item["id"]].get("state") == "erledigt":
        continue
    increment_pushed_weeks(decisions, item["id"])  # in-memory only

msg = render_7_section_digest(...)
sent_ok = telegram_send(msg)

if not sent_ok:
    return 2  # KEIN save, KEIN commit, KEIN rendering-cache

save_item_decisions(decisions)
git_commit_decisions_file()
save_digest_rendering(items_for_render)
return 0
```

Bei Push-Fail: return 2, **nichts persistiert**. Nächster Sonntag liest alte Decisions, Items werden neu gepusht, Counter hochzählen beginnt von vorn.

---

## N4 — Revert-Sortierung

**Plan (Skript 7):** Kein `sorted()` mehr am Aufrufer. `git_log_since_with_prefix` returnt NEWEST FIRST (git log native Order). Doc-String dokumentiert das.

```python
commits = git_log_since_with_prefix("auto-apply", args.days)
# Doc: "git log liefert Commits in umgekehrter chronologischer Reihenfolge, also
# neueste zuerst. Diese Reihenfolge wird hier erwartet — neuerste zuerst
# revertieren, weil spätere Reverts unabhängig sind."
```

---

## N5 — Staleness-Alarm pusht

**Plan (Skript 5):** 

```python
is_stale = hours_since(parse_iso(data["doctor_run_at"])) > 6.0
if is_stale:
    sent = telegram_send(render_alarm(data))
    return 0 if sent else 2
```

`main()` gibt **immer int** (0 oder 2) zurück, kein str.

---

## 5 weitere Kleinere Punkte

| Punkt | Wo geändert | Was |
|---|---|---|
| `just_fixed` Zuweisung | Skript 2, Plan+Skeleton | `just_fixed = apply_fixes(fixes)` ← war vergessen |
| `get_dirty_tree` Filter-Reihenfolge | Plan+Skeleton | Filter NACH `i_advance`-Berechnung |
| Merge-Konflikte (UU/AA/DU) | Plan+Skeleton | `set("MADRCU")` |
| `auto-remove mark_erledigt` | Skript 6, Skeleton | `remove_id = make_item_id(...) ; mark_erledigt(...)` |
| `git_commit_changes` f-string | Skript 6, Skeleton | `f"applied {now_dt():%Y-%m-%d}"` |
| `parse_iso` Naive-Fallback | Plan+Skeleton | `if dt.tzinfo is None: dt = dt.replace(tzinfo=...)` |
| `LOCK_PATH.parent.mkdir` | Plan+Skeleton | In `_acquire_vault_lock` |
| Test-Tabelle 12 → 13 | Plan | Header korrigiert, plus `_atomic_write_yaml_block`-Test |
| 11 → 12 Helper | Plan | `_atomic_write_yaml_block` ist 12. Helper |

---

## 5 Reihenfolge-Tests (Opus-Forderung)

**Plan (Test-Tabelle):** neue Sektion "Reihenfolge-Tests" mit 5 Cases:

```python
def test_digest_push_failure_does_not_persist_counter():
    """Mock telegram_send → False. decisions pushed_weeks unverändert,
    save_item_decisions NICHT aufgerufen, git_commit_decisions_file NICHT aufgerufen."""

def test_digest_commit_only_after_add():
    """Mock git_diff_cached_quiet: vor add = quiet=True (early-return);
    nach add = quiet=False (commit läuft). Reihenfolge add-vor-check."""

def test_revert_newest_first_native_order():
    """git_log_since_with_prefix returnt NEWEST FIRST, kein sort()."""

def test_apply_approved_marks_aggregation_erledigt():
    """Aggregation-Zweig ruft mark_erledigt mit korrekter Item-ID."""

def test_apply_approved_marks_auto_remove_erledigt():
    """Auto-remove-Zweig ruft mark_erledigt mit korrekter Item-ID."""
```

**Wichtig (Opus):** Die ersten zwei Tests fangen die Reihenfolge-Klasse-Fehler, die ich dreimal eingebaut habe.

---

## Was NICHT geändert wurde

- Konzept v4 nicht angefasst (war schon Opus-approval-stabil)
- 7 Skripte-Architektur (7 Skripte, davon 4 als Cron) bleibt
- Lockfile-Übersicht im Plan (eine Zeile zu Skript 1 erklärend)
- Cron-Schedule und Migrations-Strategie (Phase 4) bleibt

---

## Verifikation BEVOR an Opus

- `grep` für `notes/_meta/vault-automation-decisions.md` → nur noch in Filter und commit
- `grep` für `decisions = load_item_decisions()` → nur in Skript 5 + 6
- `grep` für `sort.*reverse=True` → nur in den Test-Sims, nicht mehr in den Code-Stellen
- `grep` für `if not sent_ok:` → gefolgt von `return 2` in Digest, nicht von save/commit

---

**Wenn Opus OK gibt → Implementation mit Schritt A (Vorbedingungen).**
